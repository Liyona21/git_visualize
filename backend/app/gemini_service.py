"""
Gemini AI Service - Generate AI insights and recommendations
Stores responses in MongoDB with FIFO (max 10 per user)
Sends email notifications when insights are generated
"""

import logging
from datetime import datetime, timezone
from typing import Dict, Any, Optional, List
import google.generativeai as genai
from app.database import db
from app.config import settings
from app.email_service import EmailService

logger = logging.getLogger(__name__)


class GeminiService:
    """
    Service for generating AI insights using Google Gemini
    - Generates insights for dashboard, commits, PRs, and analytics
    - Stores responses in separate MongoDB collections
    - FIFO policy: max 10 records per user per collection
    - Sends email notifications with insights
    """
    
    def __init__(self):
        self.max_records_per_user = 10  # FIFO limit
        self.email_service = EmailService()
        
        # Collection names
        self.GEMINI_DASHBOARD_COLLECTION = "gemini_dashboard"
        self.GEMINI_COMMITS_COLLECTION = "gemini_commits"
        self.GEMINI_PRS_COLLECTION = "gemini_pull_requests"
        self.GEMINI_ANALYTICS_COLLECTION = "gemini_analytics"
        
        # Configure Gemini API
        if settings.gemini_api_key:
            genai.configure(api_key=settings.gemini_api_key)
            self.model = genai.GenerativeModel('gemini-2.5-flash')
            logger.info("✅ Gemini API configured")
        else:
            self.model = None
            logger.warning("⚠️ Gemini API key not configured")
    
    async def _enforce_fifo_limit(self, collection_name: str, username: str):
        """
        Enforce FIFO limit: Keep only the latest 10 records per user
        Delete oldest records if limit exceeded
        """
        collection = db.db[collection_name]
        
        # Count records for this user
        count = await collection.count_documents({"username": username})
        
        # If exceeded limit, delete oldest records
        if count >= self.max_records_per_user:
            records_to_delete = count - self.max_records_per_user + 1
            
            oldest_records = await collection.find(
                {"username": username}
            ).sort("created_at", 1).limit(records_to_delete).to_list(length=records_to_delete)
            
            if oldest_records:
                ids_to_delete = [record["_id"] for record in oldest_records]
                result = await collection.delete_many({"_id": {"$in": ids_to_delete}})
                logger.info(f"🗑️ Deleted {result.deleted_count} old Gemini records from {collection_name}")
    
    async def _generate_gemini_response(self, prompt: str) -> str:
        """Generate response from Gemini AI"""
        if not self.model:
            return "Gemini API not configured. Please add GEMINI_API_KEY to .env file."
        
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logger.error(f"❌ Gemini API error: {e}")
            return f"Error generating AI response: {str(e)}"
    
    def _markdown_to_html(self, text: str) -> str:
        """Convert markdown-style text to HTML with proper formatting"""
        import re
        
        # First, handle bold and italic BEFORE escaping HTML
        # Convert bold (**text** or __text__)
        text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
        text = re.sub(r'__(.+?)__', r'<strong>\1</strong>', text)
        
        # Convert italic (*text* or _text_) - but not if it's part of **
        text = re.sub(r'(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)', r'<em>\1</em>', text)
        
        # Now escape remaining HTML special characters
        text = text.replace('&', '&amp;')
        text = text.replace('<', '&lt;').replace('>', '&gt;')
        # Restore our intentional HTML tags
        text = text.replace('&lt;strong&gt;', '<strong>').replace('&lt;/strong&gt;', '</strong>')
        text = text.replace('&lt;em&gt;', '<em>').replace('&lt;/em&gt;', '</em>')
        
        # Process line by line for structure
        lines = text.split('\n')
        in_ul_list = False
        in_ol_list = False
        formatted_lines = []
        
        for i, line in enumerate(lines):
            stripped = line.strip()
            
            # Check for headers
            if stripped.startswith('###'):
                if in_ul_list:
                    formatted_lines.append('</ul>')
                    in_ul_list = False
                if in_ol_list:
                    formatted_lines.append('</ol>')
                    in_ol_list = False
                content = stripped[3:].strip()
                formatted_lines.append(f'<h3 style="color: #22c55e; margin-top: 20px; margin-bottom: 10px; font-size: 18px;">{content}</h3>')
            elif stripped.startswith('##'):
                if in_ul_list:
                    formatted_lines.append('</ul>')
                    in_ul_list = False
                if in_ol_list:
                    formatted_lines.append('</ol>')
                    in_ol_list = False
                content = stripped[2:].strip()
                formatted_lines.append(f'<h2 style="color: #22c55e; margin-top: 20px; margin-bottom: 10px; font-size: 20px;">{content}</h2>')
            elif stripped.startswith('#'):
                if in_ul_list:
                    formatted_lines.append('</ul>')
                    in_ul_list = False
                if in_ol_list:
                    formatted_lines.append('</ol>')
                    in_ol_list = False
                content = stripped[1:].strip()
                formatted_lines.append(f'<h1 style="color: #22c55e; margin-top: 20px; margin-bottom: 10px; font-size: 22px;">{content}</h1>')
            
            # Check for numbered lists (1. 2. 3.)
            elif re.match(r'^\d+\.\s', stripped):
                if in_ul_list:
                    formatted_lines.append('</ul>')
                    in_ul_list = False
                if not in_ol_list:
                    formatted_lines.append('<ol style="margin: 10px 0; padding-left: 25px;">')
                    in_ol_list = True
                content = re.sub(r'^\d+\.\s', '', stripped)
                formatted_lines.append(f'<li style="margin: 5px 0;">{content}</li>')
            
            # Check for bullet points (• or - or *)
            elif stripped.startswith('•') or stripped.startswith('- ') or (stripped.startswith('* ') and not stripped.startswith('**')):
                if in_ol_list:
                    formatted_lines.append('</ol>')
                    in_ol_list = False
                if not in_ul_list:
                    formatted_lines.append('<ul style="margin: 10px 0; padding-left: 25px;">')
                    in_ul_list = True
                # Remove the bullet and add list item
                if stripped.startswith('•'):
                    content = stripped[1:].strip()
                else:
                    content = stripped[2:].strip()
                formatted_lines.append(f'<li style="margin: 5px 0;">{content}</li>')
            
            # Regular text or empty line
            else:
                if in_ul_list:
                    formatted_lines.append('</ul>')
                    in_ul_list = False
                if in_ol_list:
                    formatted_lines.append('</ol>')
                    in_ol_list = False
                
                if stripped:
                    formatted_lines.append(f'<p style="margin: 10px 0; line-height: 1.6;">{stripped}</p>')
                else:
                    formatted_lines.append('<div style="margin: 5px 0;"></div>')
        
        # Close any open lists
        if in_ul_list:
            formatted_lines.append('</ul>')
        if in_ol_list:
            formatted_lines.append('</ol>')
        
        return '\n'.join(formatted_lines)
    
    async def _send_email_notification(
        self,
        user_email: str,
        username: str,
        insight_type: str,
        ai_response: str
    ):
        """Send email notification with AI insights"""
        try:
            subject = f"🤖 Commityze AI Insights for Your {insight_type.title()}"
            
            # Convert markdown to HTML
            formatted_response = self._markdown_to_html(ai_response)
            
            # Create HTML email body
            html_body = f"""
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ background: linear-gradient(135deg, #22c55e 0%, #10b981 100%); 
                              color: white; padding: 30px; text-align: center; border-radius: 10px; }}
                    .content {{ background: #f8f9fa; padding: 30px; border-radius: 10px; margin-top: 20px; }}
                    .insight-box {{ background: white; padding: 20px; border-left: 4px solid #22c55e; 
                                   margin: 20px 0; border-radius: 5px; }}
                    .footer {{ text-align: center; color: #666; margin-top: 30px; font-size: 12px; }}
                    h1 {{ margin: 0; font-size: 24px; }}
                    h2 {{ color: #22c55e; margin-top: 0; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>🤖 Commityze AI</h1>
                        <p>Your personalized GitHub insights are ready!</p>
                    </div>
                    
                    <div class="content">
                        <h2>Hello {username}! 👋</h2>
                        <p><strong>Commityze AI</strong> has analyzed your <strong>{insight_type}</strong> and generated personalized insights just for you.</p>
                        
                        <div class="insight-box">
                            <h3 style="color: #22c55e; margin-top: 0;">💡 Commityze AI Insights</h3>
                            <div style="line-height: 1.8;">
                                {formatted_response}
                            </div>
                        </div>
                        
                        <p style="margin-top: 30px;">
                            <a href="http://localhost:5173/insights" 
                               style="background: #22c55e; color: white; padding: 12px 30px; 
                                      text-decoration: none; border-radius: 5px; display: inline-block;">
                                View All Insights
                            </a>
                        </p>
                    </div>
                    
                    <div class="footer">
                        <p>This is an automated message from Commityze</p>
                        <p>© 2025 Commityze. All rights reserved.</p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            await self.email_service.send_email(
                to_email=user_email,
                subject=subject,
                html_content=html_body
            )
            
            logger.info(f"📧 Email notification sent to {user_email} for {insight_type}")
            
        except Exception as e:
            logger.error(f"❌ Error sending email notification: {e}")
    
    # ============================================
    # DASHBOARD INSIGHTS
    # ============================================
    
    async def generate_dashboard_insights(
        self,
        username: str,
        dashboard_data: Dict[str, Any],
        user_email: Optional[str] = None
    ) -> Dict[str, Any]:
        """Generate AI insights for dashboard data"""
        try:
            # Enforce FIFO limit
            await self._enforce_fifo_limit(self.GEMINI_DASHBOARD_COLLECTION, username)
            
            # Create prompt for Gemini
            prompt = f"""
            Analyze this GitHub dashboard data and provide actionable insights and recommendations:
            
            User: {username}
            Total Commits: {dashboard_data.get('commit_stats', {}).get('total_commits', 0)}
            Total PRs: {dashboard_data.get('pr_stats', {}).get('total_prs', 0)}
            Merged PRs: {dashboard_data.get('pr_stats', {}).get('merged_prs', 0)}
            Open PRs: {dashboard_data.get('pr_stats', {}).get('open_prs', 0)}
            Total Repositories: {len(dashboard_data.get('repositories', []))}
            
            Provide:
            1. Overall performance summary (2-3 sentences)
            2. Key strengths (2-3 points)
            3. Areas for improvement (2-3 actionable suggestions)
            4. Motivational message
            
            Keep it concise, friendly, and actionable. Use emojis where appropriate.
            """
            
            # Generate AI response
            ai_response = await self._generate_gemini_response(prompt)
            
            # Save to MongoDB
            gemini_doc = {
                "username": username,
                "insight_type": "dashboard",
                "input_data": dashboard_data,
                "ai_response": ai_response,
                "created_at": datetime.now(timezone.utc),
                "email_sent": False
            }
            
            collection = db.db[self.GEMINI_DASHBOARD_COLLECTION]
            result = await collection.insert_one(gemini_doc)
            
            logger.info(f"💾 Dashboard insights saved for {username}")
            
            # Send email notification
            if user_email:
                await self._send_email_notification(
                    user_email,
                    username,
                    "dashboard",
                    ai_response
                )
                # Update email_sent flag
                await collection.update_one(
                    {"_id": result.inserted_id},
                    {"$set": {"email_sent": True}}
                )
            
            return {
                "id": str(result.inserted_id),
                "username": username,
                "insight_type": "dashboard",
                "ai_response": ai_response,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "email_sent": user_email is not None
            }
            
        except Exception as e:
            logger.error(f"❌ Error generating dashboard insights: {e}", exc_info=True)
            raise
    
    # ============================================
    # COMMITS INSIGHTS
    # ============================================
    
    async def generate_commits_insights(
        self,
        username: str,
        commits_data: List[Dict[str, Any]],
        user_email: Optional[str] = None
    ) -> Dict[str, Any]:
        """Generate AI insights for commits data"""
        try:
            await self._enforce_fifo_limit(self.GEMINI_COMMITS_COLLECTION, username)
            
            # Analyze commit patterns
            total_commits = len(commits_data)
            repos = set(c.get('repo_name', 'Unknown') for c in commits_data)
            recent_messages = [c.get('message', '')[:100] for c in commits_data[:5]]
            
            prompt = f"""
            Analyze this developer's commit activity and provide insights:
            
            User: {username}
            Total Commits: {total_commits}
            Repositories: {', '.join(list(repos)[:5])}
            
            Recent commit messages:
            {chr(10).join([f"- {msg}" for msg in recent_messages])}
            
            Provide:
            1. Commit frequency analysis (good/bad/average)
            2. Commit message quality assessment
            3. Recommendations for better commit practices
            4. Encouragement or suggestions
            
            Keep it brief, actionable, and encouraging.
            """
            
            ai_response = await self._generate_gemini_response(prompt)
            
            # Save to MongoDB
            gemini_doc = {
                "username": username,
                "insight_type": "commits",
                "input_data": {
                    "total_commits": total_commits,
                    "repositories": list(repos),
                    "sample_commits": commits_data[:10]  # Save sample only
                },
                "ai_response": ai_response,
                "created_at": datetime.now(timezone.utc),
                "email_sent": False
            }
            
            collection = db.db[self.GEMINI_COMMITS_COLLECTION]
            result = await collection.insert_one(gemini_doc)
            
            logger.info(f"💾 Commits insights saved for {username}")
            
            # Send email notification
            if user_email:
                await self._send_email_notification(
                    user_email,
                    username,
                    "commits",
                    ai_response
                )
                await collection.update_one(
                    {"_id": result.inserted_id},
                    {"$set": {"email_sent": True}}
                )
            
            return {
                "id": str(result.inserted_id),
                "username": username,
                "insight_type": "commits",
                "ai_response": ai_response,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "email_sent": user_email is not None
            }
            
        except Exception as e:
            logger.error(f"❌ Error generating commits insights: {e}", exc_info=True)
            raise
    
    # ============================================
    # PULL REQUESTS INSIGHTS
    # ============================================
    
    async def generate_prs_insights(
        self,
        username: str,
        prs_data: List[Dict[str, Any]],
        user_email: Optional[str] = None
    ) -> Dict[str, Any]:
        """Generate AI insights for pull requests data"""
        try:
            await self._enforce_fifo_limit(self.GEMINI_PRS_COLLECTION, username)
            
            # Analyze PR patterns
            total_prs = len(prs_data)
            merged_prs = sum(1 for pr in prs_data if pr.get('state') == 'MERGED')
            open_prs = sum(1 for pr in prs_data if pr.get('state') == 'OPEN')
            avg_additions = sum(pr.get('additions', 0) for pr in prs_data) / max(total_prs, 1)
            
            prompt = f"""
            Analyze this developer's pull request activity:
            
            User: {username}
            Total PRs: {total_prs}
            Merged: {merged_prs}
            Open: {open_prs}
            Average Lines Changed: {int(avg_additions)}
            
            Recent PR titles:
            {chr(10).join([f"- {pr.get('title', 'No title')[:80]}" for pr in prs_data[:5]])}
            
            Provide:
            1. PR quality assessment
            2. Collaboration effectiveness
            3. Suggestions for better PR practices
            4. Motivational feedback
            
            Keep it concise and actionable.
            """
            
            ai_response = await self._generate_gemini_response(prompt)
            
            # Save to MongoDB
            gemini_doc = {
                "username": username,
                "insight_type": "pull_requests",
                "input_data": {
                    "total_prs": total_prs,
                    "merged_prs": merged_prs,
                    "open_prs": open_prs,
                    "sample_prs": prs_data[:10]
                },
                "ai_response": ai_response,
                "created_at": datetime.now(timezone.utc),
                "email_sent": False
            }
            
            collection = db.db[self.GEMINI_PRS_COLLECTION]
            result = await collection.insert_one(gemini_doc)
            
            logger.info(f"💾 PRs insights saved for {username}")
            
            # Send email notification
            if user_email:
                await self._send_email_notification(
                    user_email,
                    username,
                    "pull requests",
                    ai_response
                )
                await collection.update_one(
                    {"_id": result.inserted_id},
                    {"$set": {"email_sent": True}}
                )
            
            return {
                "id": str(result.inserted_id),
                "username": username,
                "insight_type": "pull_requests",
                "ai_response": ai_response,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "email_sent": user_email is not None
            }
            
        except Exception as e:
            logger.error(f"❌ Error generating PRs insights: {e}", exc_info=True)
            raise
    
    # ============================================
    # ANALYTICS INSIGHTS
    # ============================================
    
    async def generate_analytics_insights(
        self,
        username: str,
        analytics_data: Dict[str, Any],
        user_email: Optional[str] = None
    ) -> Dict[str, Any]:
        """Generate AI insights for analytics data"""
        try:
            await self._enforce_fifo_limit(self.GEMINI_ANALYTICS_COLLECTION, username)
            
            # Extract key metrics
            time_metrics = analytics_data.get('time_based_metrics', {})
            code_quality = analytics_data.get('code_quality_metrics', {})
            collaboration = analytics_data.get('collaboration_metrics', {})
            
            prompt = f"""
            Analyze this comprehensive GitHub analytics data:
            
            User: {username}
            
            Time Metrics:
            - Total Commits: {time_metrics.get('total_commits_analyzed', 0)}
            - Total PRs: {time_metrics.get('total_prs_analyzed', 0)}
            
            Code Quality:
            - Lines Added: {code_quality.get('total_lines_added', 0)}
            - Lines Deleted: {code_quality.get('total_lines_deleted', 0)}
            - Churn Rate: {code_quality.get('average_churn_rate', 0):.1%}
            
            Collaboration:
            - Total Reviewers: {collaboration.get('total_reviewers', 0)}
            - Total Reviews: {collaboration.get('total_reviews', 0)}
            
            Provide:
            1. Overall performance analysis
            2. Top 3 strengths
            3. Top 3 areas for improvement
            4. Specific actionable recommendations
            5. Motivational summary
            
            Be comprehensive but concise. Use emojis for engagement.
            """
            
            ai_response = await self._generate_gemini_response(prompt)
            
            # Save to MongoDB
            gemini_doc = {
                "username": username,
                "insight_type": "analytics",
                "input_data": analytics_data,
                "ai_response": ai_response,
                "created_at": datetime.now(timezone.utc),
                "email_sent": False
            }
            
            collection = db.db[self.GEMINI_ANALYTICS_COLLECTION]
            result = await collection.insert_one(gemini_doc)
            
            logger.info(f"💾 Analytics insights saved for {username}")
            
            # Send email notification
            if user_email:
                await self._send_email_notification(
                    user_email,
                    username,
                    "analytics",
                    ai_response
                )
                await collection.update_one(
                    {"_id": result.inserted_id},
                    {"$set": {"email_sent": True}}
                )
            
            return {
                "id": str(result.inserted_id),
                "username": username,
                "insight_type": "analytics",
                "ai_response": ai_response,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "email_sent": user_email is not None
            }
            
        except Exception as e:
            logger.error(f"❌ Error generating analytics insights: {e}", exc_info=True)
            raise
    
    # ============================================
    # RETRIEVAL METHODS
    # ============================================
    
    async def get_dashboard_insights(self, username: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get dashboard insights history"""
        try:
            collection = db.db[self.GEMINI_DASHBOARD_COLLECTION]
            cursor = collection.find(
                {"username": username}
            ).sort("created_at", -1).limit(limit)
            
            insights = await cursor.to_list(length=limit)
            
            return [
                {
                    "id": str(doc["_id"]),
                    "username": doc["username"],
                    "insight_type": doc["insight_type"],
                    "ai_response": doc["ai_response"],
                    "created_at": doc["created_at"].isoformat(),
                    "email_sent": doc.get("email_sent", False)
                }
                for doc in insights
            ]
        except Exception as e:
            logger.error(f"❌ Error fetching dashboard insights: {e}")
            return []
    
    async def get_commits_insights(self, username: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get commits insights history"""
        try:
            collection = db.db[self.GEMINI_COMMITS_COLLECTION]
            cursor = collection.find(
                {"username": username}
            ).sort("created_at", -1).limit(limit)
            
            insights = await cursor.to_list(length=limit)
            
            return [
                {
                    "id": str(doc["_id"]),
                    "username": doc["username"],
                    "insight_type": doc["insight_type"],
                    "ai_response": doc["ai_response"],
                    "created_at": doc["created_at"].isoformat(),
                    "email_sent": doc.get("email_sent", False)
                }
                for doc in insights
            ]
        except Exception as e:
            logger.error(f"❌ Error fetching commits insights: {e}")
            return []
    
    async def get_prs_insights(self, username: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get PRs insights history"""
        try:
            collection = db.db[self.GEMINI_PRS_COLLECTION]
            cursor = collection.find(
                {"username": username}
            ).sort("created_at", -1).limit(limit)
            
            insights = await cursor.to_list(length=limit)
            
            return [
                {
                    "id": str(doc["_id"]),
                    "username": doc["username"],
                    "insight_type": doc["insight_type"],
                    "ai_response": doc["ai_response"],
                    "created_at": doc["created_at"].isoformat(),
                    "email_sent": doc.get("email_sent", False)
                }
                for doc in insights
            ]
        except Exception as e:
            logger.error(f"❌ Error fetching PRs insights: {e}")
            return []
    
    async def get_analytics_insights(self, username: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get analytics insights history"""
        try:
            collection = db.db[self.GEMINI_ANALYTICS_COLLECTION]
            cursor = collection.find(
                {"username": username}
            ).sort("created_at", -1).limit(limit)
            
            insights = await cursor.to_list(length=limit)
            
            return [
                {
                    "id": str(doc["_id"]),
                    "username": doc["username"],
                    "insight_type": doc["insight_type"],
                    "ai_response": doc["ai_response"],
                    "created_at": doc["created_at"].isoformat(),
                    "email_sent": doc.get("email_sent", False)
                }
                for doc in insights
            ]
        except Exception as e:
            logger.error(f"❌ Error fetching analytics insights: {e}")
            return []
    
    async def get_all_insights_overview(self, username: str) -> Dict[str, Any]:
        """Get overview of all insights for a user"""
        try:
            dashboard = await self.get_dashboard_insights(username, limit=1)
            commits = await self.get_commits_insights(username, limit=1)
            prs = await self.get_prs_insights(username, limit=1)
            analytics = await self.get_analytics_insights(username, limit=1)
            
            return {
                "username": username,
                "dashboard_insights": dashboard[0] if dashboard else None,
                "commits_insights": commits[0] if commits else None,
                "prs_insights": prs[0] if prs else None,
                "analytics_insights": analytics[0] if analytics else None,
                "total_insights": len(dashboard) + len(commits) + len(prs) + len(analytics)
            }
        except Exception as e:
            logger.error(f"❌ Error fetching insights overview: {e}")
            return {}


# Global instance
gemini_service = GeminiService()
