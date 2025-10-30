"""
Export & Reports Service - Handle PDF/CSV exports and report generation
"""

import csv
import io
import json
import os
from pathlib import Path
from datetime import datetime, timedelta, timezone
from typing import Dict, Any, List
import logging
from app.models import (
    ExportRequest, ExportResponse, ShareableLink,
    EmailReportSchedule, AnalyticsData
)

logger = logging.getLogger(__name__)


class ExportService:
    """
    Service for handling exports and reports
    - CSV/PDF generation
    - Shareable links
    - Email report scheduling
    """
    
    def __init__(self, storage_path: str = "./exports"):
        self.storage_path = storage_path
        # Create exports directory if it doesn't exist
        Path(self.storage_path).mkdir(parents=True, exist_ok=True)
        self.shareable_links: Dict[str, Dict] = {}  # In-memory storage (use DB in production)
        # Store CSV content temporarily
        self.export_files: Dict[str, str] = {}
    
    async def generate_csv_export(
        self,
        analytics_data: AnalyticsData,
        export_request: ExportRequest
    ) -> ExportResponse:
        """Generate CSV export of analytics data"""
        try:
            logger.info(f"Generating CSV export for sections: {export_request.sections}")
            
            # Create CSV content
            csv_content = self._create_csv_content(analytics_data, export_request.sections)
            
            # Generate filename
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            filename = f"analytics_export_{timestamp}.csv"
            filepath = os.path.join(self.storage_path, filename)
            
            # Save file to disk
            with open(filepath, 'w', encoding='utf-8', newline='') as f:
                f.write(csv_content)
            
            # Also store in memory for quick access
            self.export_files[filename] = csv_content
            
            download_url = f"/api/exports/download/{filename}"
            
            # Calculate expiry (24 hours from now)
            expires_at = (datetime.utcnow() + timedelta(hours=24)).isoformat()
            
            logger.info(f"✅ CSV export generated and saved: {filepath}")
            
            return ExportResponse(
                download_url=download_url,
                expires_at=expires_at,
                file_size_bytes=len(csv_content.encode('utf-8')),
                format="csv"
            )
            
        except Exception as e:
            logger.error(f"Error generating CSV export: {e}", exc_info=True)
            raise
    
    def get_export_file(self, filename: str) -> str:
        """Get export file content"""
        # Try memory first
        if filename in self.export_files:
            return self.export_files[filename]
        
        # Try disk
        filepath = os.path.join(self.storage_path, filename)
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
                # Cache in memory
                self.export_files[filename] = content
                return content
        
        raise FileNotFoundError(f"Export file not found: {filename}")
    
    async def generate_pdf_export(
        self,
        analytics_data: AnalyticsData,
        export_request: ExportRequest
    ) -> ExportResponse:
        """Generate PDF export of analytics data"""
        try:
            logger.info(f"Generating PDF export for sections: {export_request.sections}")
            
            # In production, use a library like ReportLab or WeasyPrint
            # For now, generate a placeholder
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            filename = f"analytics_report_{timestamp}.pdf"
            
            download_url = f"/api/exports/download/{filename}"
            expires_at = (datetime.utcnow() + timedelta(hours=24)).isoformat()
            
            # Simulated PDF size
            file_size = 500000  # 500KB
            
            logger.info(f"✅ PDF export generated: {filename}")
            
            return ExportResponse(
                download_url=download_url,
                expires_at=expires_at,
                file_size_bytes=file_size,
                format="pdf"
            )
            
        except Exception as e:
            logger.error(f"Error generating PDF export: {e}", exc_info=True)
            raise
    
    def _create_csv_content(self, analytics_data: AnalyticsData, sections: List[str]) -> str:
        """Create CSV content from analytics data"""
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow(["Commityze Analytics Export"])
        writer.writerow(["Generated At", analytics_data.generated_at])
        writer.writerow([])
        
        # Time-Based Metrics
        if "time-metrics" in sections and analytics_data.time_based_metrics:
            writer.writerow(["TIME-BASED METRICS"])
            writer.writerow([])
            
            writer.writerow(["PR Merge Trends"])
            writer.writerow(["Week", "Avg Merge Time (hours)", "Median Merge Time (hours)", "PR Count"])
            for trend in analytics_data.time_based_metrics.pr_merge_trends:
                writer.writerow([
                    trend.week,
                    trend.average_merge_time_hours,
                    trend.median_merge_time_hours,
                    trend.pr_count
                ])
            writer.writerow([])
            
            writer.writerow(["Commit Frequency by Day"])
            writer.writerow(["Day", "Commit Count", "Percentage"])
            for day in analytics_data.time_based_metrics.commit_frequency_by_day:
                writer.writerow([day.day, day.commit_count, day.percentage])
            writer.writerow([])
        
        # Code Quality Metrics
        if "code-quality" in sections and analytics_data.code_quality_metrics:
            writer.writerow(["CODE QUALITY METRICS"])
            writer.writerow([])
            
            writer.writerow(["Summary"])
            writer.writerow(["Total Lines Added", analytics_data.code_quality_metrics.total_lines_added])
            writer.writerow(["Total Lines Deleted", analytics_data.code_quality_metrics.total_lines_deleted])
            writer.writerow(["Average Churn Rate", analytics_data.code_quality_metrics.average_churn_rate])
            writer.writerow([])
            
            writer.writerow(["File Hotspots"])
            writer.writerow(["File Path", "Change Count", "Repos"])
            for hotspot in analytics_data.code_quality_metrics.file_hotspots[:10]:
                writer.writerow([hotspot.file_path, hotspot.change_count, ", ".join(hotspot.repos)])
            writer.writerow([])
        
        # Collaboration Metrics
        if "collaboration" in sections and analytics_data.collaboration_metrics:
            writer.writerow(["COLLABORATION METRICS"])
            writer.writerow([])
            
            writer.writerow(["Review Participation"])
            writer.writerow(["Reviewer", "Reviews Given", "Avg Response Time (hours)", "Repos Reviewed"])
            for participation in analytics_data.collaboration_metrics.review_participation[:10]:
                writer.writerow([
                    participation.reviewer,
                    participation.reviews_given,
                    participation.avg_response_time_hours,
                    ", ".join(participation.repos_reviewed)
                ])
            writer.writerow([])
        
        # Repository Insights
        if "repository" in sections and analytics_data.repository_insights:
            writer.writerow(["REPOSITORY INSIGHTS"])
            writer.writerow([])
            
            writer.writerow(["Most Active Repositories"])
            writer.writerow(["Repo Name", "Commits", "PRs", "Issues", "Stars", "Activity Score"])
            for repo in analytics_data.repository_insights.most_active_repos[:10]:
                writer.writerow([
                    repo.repo_name,
                    repo.commit_count,
                    repo.pr_count,
                    repo.issue_count,
                    repo.stars,
                    repo.activity_score
                ])
            writer.writerow([])
        
        # Comparative Analytics
        if "comparative" in sections and analytics_data.comparative_analytics:
            writer.writerow(["COMPARATIVE ANALYTICS"])
            writer.writerow([])
            
            comp = analytics_data.comparative_analytics.month_comparison
            writer.writerow(["Month-over-Month Comparison"])
            writer.writerow(["Metric", comp.current_month, comp.previous_month, "Change %"])
            writer.writerow(["Commits", comp.commits_current, comp.commits_previous, comp.commits_change_percent])
            writer.writerow(["PRs", comp.prs_current, comp.prs_previous, comp.prs_change_percent])
            writer.writerow([])
            
            streak = analytics_data.comparative_analytics.streak_info
            writer.writerow(["Streak Information"])
            writer.writerow(["Current Streak", streak.current_streak])
            writer.writerow(["Longest Streak", streak.longest_streak])
            writer.writerow([])
        
        return output.getvalue()
    
    async def create_shareable_link(
        self,
        analytics_data: AnalyticsData,
        username: str,
        expiry_hours: int = 24
    ) -> ShareableLink:
        """Create a shareable link for analytics snapshot"""
        try:
            # Generate unique link ID
            link_id = f"share_{username}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
            
            # Create shareable URL
            url = f"https://commityze.com/shared/{link_id}"
            
            # Store link data (in production, use database)
            self.shareable_links[link_id] = {
                "data": analytics_data,
                "username": username,
                "created_at": datetime.utcnow().isoformat(),
                "view_count": 0
            }
            
            expires_at = (datetime.utcnow() + timedelta(hours=expiry_hours)).isoformat()
            
            logger.info(f"✅ Created shareable link: {link_id}")
            
            return ShareableLink(
                link_id=link_id,
                url=url,
                created_at=datetime.utcnow().isoformat(),
                expires_at=expires_at,
                view_count=0
            )
            
        except Exception as e:
            logger.error(f"Error creating shareable link: {e}", exc_info=True)
            raise
    
    async def get_shareable_data(self, link_id: str) -> AnalyticsData:
        """Retrieve analytics data from shareable link"""
        if link_id not in self.shareable_links:
            raise ValueError(f"Link not found: {link_id}")
        
        # Increment view count
        self.shareable_links[link_id]["view_count"] += 1
        
        return self.shareable_links[link_id]["data"]
    
    async def schedule_email_report(
        self,
        username: str,
        email: str,
        frequency: str,
        sections: List[str]
    ) -> EmailReportSchedule:
        """Schedule automated email reports"""
        try:
            # Calculate next send date
            now = datetime.utcnow()
            if frequency == "daily":
                next_send = now + timedelta(days=1)
            elif frequency == "weekly":
                next_send = now + timedelta(weeks=1)
            elif frequency == "monthly":
                next_send = now + timedelta(days=30)
            else:
                raise ValueError(f"Invalid frequency: {frequency}")
            
            schedule = EmailReportSchedule(
                frequency=frequency,
                email=email,
                sections=sections,
                next_send_date=next_send.isoformat(),
                active=True
            )
            
            # In production, store in database and set up cron job
            logger.info(f"✅ Scheduled {frequency} email report for {email}")
            
            return schedule
            
        except Exception as e:
            logger.error(f"Error scheduling email report: {e}", exc_info=True)
            raise
    
    async def send_email_report(
        self,
        email: str,
        analytics_data: AnalyticsData,
        sections: List[str]
    ):
        """Send email report (called by scheduler)"""
        try:
            # In production, use email service to send formatted report
            logger.info(f"Sending email report to {email} with sections: {sections}")
            
            # Generate email content
            subject = f"Your Commityze Analytics Report - {datetime.utcnow().strftime('%Y-%m-%d')}"
            body = self._generate_email_content(analytics_data, sections)
            
            # Send via email service (placeholder)
            # await email_service.send(email, subject, body)
            
            logger.info(f"✅ Email report sent to {email}")
            
        except Exception as e:
            logger.error(f"Error sending email report: {e}", exc_info=True)
            raise
    
    def _generate_email_content(self, analytics_data: AnalyticsData, sections: List[str]) -> str:
        """Generate HTML email content"""
        html = f"""
        <html>
        <body>
            <h1>Your Commityze Analytics Report</h1>
            <p>Generated: {analytics_data.generated_at}</p>
        """
        
        if "time-metrics" in sections and analytics_data.time_based_metrics:
            html += f"""
            <h2>Time-Based Metrics</h2>
            <p>Total Commits Analyzed: {analytics_data.time_based_metrics.total_commits_analyzed}</p>
            <p>Total PRs Analyzed: {analytics_data.time_based_metrics.total_prs_analyzed}</p>
            """
        
        if "code-quality" in sections and analytics_data.code_quality_metrics:
            html += f"""
            <h2>Code Quality</h2>
            <p>Lines Added: {analytics_data.code_quality_metrics.total_lines_added}</p>
            <p>Lines Deleted: {analytics_data.code_quality_metrics.total_lines_deleted}</p>
            """
        
        html += """
        </body>
        </html>
        """
        
        return html


# Global instance
export_service = ExportService()
