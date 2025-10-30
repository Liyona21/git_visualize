import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from jinja2 import Template
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class EmailService:
    """Service for sending emails using SMTP"""
    
    @staticmethod
    async def send_email(to_email: str, subject: str, html_content: str, text_content: str = None):
        """Send email via SMTP"""
        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["From"] = f"{settings.smtp_from_name} <{settings.smtp_from_email}>"
            message["To"] = to_email
            message["Subject"] = subject
            
            # Add text and HTML parts
            if text_content:
                text_part = MIMEText(text_content, "plain")
                message.attach(text_part)
            
            html_part = MIMEText(html_content, "html")
            message.attach(html_part)
            
            # Send email
            await aiosmtplib.send(
                message,
                hostname=settings.smtp_host,
                port=settings.smtp_port,
                username=settings.smtp_username,
                password=settings.smtp_password,
                start_tls=True
            )
            
            logger.info(f"Email sent successfully to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {e}")
            return False
    
    @staticmethod
    async def send_confirmation_email(to_email: str, username: str, confirmation_token: str):
        """Send email confirmation"""
        confirmation_url = f"{settings.frontend_url}/confirm-email?token={confirmation_token}"
        
        subject = "Confirm your email - Commityze"
        
        html_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
                .container { max-width: 600px; margin: 0 auto; padding: 20px; }
                .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }
                .content { background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }
                .button { display: inline-block; padding: 12px 30px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; text-decoration: none; border-radius: 5px; margin: 20px 0; }
                .footer { text-align: center; margin-top: 20px; color: #666; font-size: 12px; }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🎉 Welcome to Commityze!</h1>
                </div>
                <div class="content">
                    <h2>Hi {{ username }}! 👋</h2>
                    <p>Thanks for joining Commityze! We're excited to help you track and analyze your GitHub activity.</p>
                    <p>Please confirm your email address by clicking the button below:</p>
                    <center>
                        <a href="{{ confirmation_url }}" class="button">Confirm Email Address</a>
                    </center>
                    <p>Or copy and paste this link into your browser:</p>
                    <p style="word-break: break-all; color: #667eea;">{{ confirmation_url }}</p>
                    <p><strong>Note:</strong> This link will expire in 24 hours.</p>
                    <p>Once confirmed, you'll be able to receive:</p>
                    <ul>
                        <li>📊 Weekly activity summaries</li>
                        <li>🤖 AI-powered insights</li>
                        <li>🔔 Pull request updates</li>
                        <li>🎯 Commit milestone notifications</li>
                    </ul>
                </div>
                <div class="footer">
                    <p>If you didn't create an account, you can safely ignore this email.</p>
                    <p>&copy; 2025 Commityze. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        template = Template(html_template)
        html_content = template.render(username=username, confirmation_url=confirmation_url)
        
        text_content = f"""
        Hi {username}!
        
        Thanks for joining Commityze! Please confirm your email address by visiting this link:
        {confirmation_url}
        
        This link will expire in 24 hours.
        
        If you didn't create an account, you can safely ignore this email.
        """
        
        await EmailService.send_email(to_email, subject, html_content, text_content)
    
    @staticmethod
    async def send_weekly_summary(to_email: str, username: str, summary_data: dict):
        """Send weekly summary email"""
        subject = f"Your Weekly GitHub Summary - {summary_data.get('week', 'This Week')}"
        
        html_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
                .container { max-width: 600px; margin: 0 auto; padding: 20px; }
                .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }
                .content { background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }
                .stat-box { background: white; padding: 15px; margin: 10px 0; border-left: 4px solid #667eea; border-radius: 5px; }
                .stat-number { font-size: 32px; font-weight: bold; color: #667eea; }
                .footer { text-align: center; margin-top: 20px; color: #666; font-size: 12px; }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>📊 Weekly Summary</h1>
                </div>
                <div class="content">
                    <h2>Hi {{ username }}! 👋</h2>
                    <p>Here's your GitHub activity for this week:</p>
                    
                    <div class="stat-box">
                        <div class="stat-number">{{ commits }}</div>
                        <div>Commits</div>
                    </div>
                    
                    <div class="stat-box">
                        <div class="stat-number">{{ prs }}</div>
                        <div>Pull Requests</div>
                    </div>
                    
                    <div class="stat-box">
                        <div class="stat-number">{{ lines_added }}</div>
                        <div>Lines Added</div>
                    </div>
                    
                    <p style="margin-top: 30px;">Keep up the great work! 🚀</p>
                    <p><a href="{{ frontend_url }}/dashboard" style="color: #667eea;">View Full Dashboard →</a></p>
                </div>
                <div class="footer">
                    <p>You can manage your notification preferences in your <a href="{{ frontend_url }}/settings">settings</a>.</p>
                    <p>&copy; 2025 Commityze. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        template = Template(html_template)
        html_content = template.render(
            username=username,
            commits=summary_data.get("commits", 0),
            prs=summary_data.get("prs", 0),
            lines_added=summary_data.get("lines_added", 0),
            frontend_url=settings.frontend_url
        )
        
        await EmailService.send_email(to_email, subject, html_content)
    
    @staticmethod
    async def send_notification_email(to_email: str, username: str, notification_type: str, data: dict):
        """Send generic notification email"""
        subjects = {
            "ai_insights": "🤖 New AI Insight for Your Code",
            "pr_updates": "🔔 Pull Request Update",
            "commit_milestones": "🎯 Commit Milestone Achieved!"
        }
        
        subject = subjects.get(notification_type, "Notification from Commityze")
        
        html_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
                .container { max-width: 600px; margin: 0 auto; padding: 20px; }
                .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }
                .content { background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }
                .footer { text-align: center; margin-top: 20px; color: #666; font-size: 12px; }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>{{ title }}</h1>
                </div>
                <div class="content">
                    <h2>Hi {{ username }}! 👋</h2>
                    <p>{{ message }}</p>
                    <p><a href="{{ frontend_url }}/dashboard" style="color: #667eea;">View in Dashboard →</a></p>
                </div>
                <div class="footer">
                    <p>You can manage your notification preferences in your <a href="{{ frontend_url }}/settings">settings</a>.</p>
                    <p>&copy; 2025 Commityze. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        template = Template(html_template)
        html_content = template.render(
            username=username,
            title=data.get("title", "Notification"),
            message=data.get("message", "You have a new notification."),
            frontend_url=settings.frontend_url
        )
        
        await EmailService.send_email(to_email, subject, html_content)
