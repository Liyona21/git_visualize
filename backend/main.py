from fastapi import FastAPI, HTTPException, Depends, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from contextlib import asynccontextmanager
from app.config import settings
from app.database import connect_to_mongo, close_mongo_connection
from app.auth import (
    create_access_token, 
    get_current_user, 
    exchange_code_for_token,
    get_github_user
)
from app.github_service import GitHubService
from app.github_graphql_service import GitHubGraphQLService
from app.analytics_service import GitHubAnalyticsService
from app.export_service import export_service
from app.user_service import UserService
from app.email_service import EmailService
from app.cache_service import cache_service
from app.gemini_service import gemini_service
from app.models import (
    TokenResponse, User, DashboardData, NotificationPreferences,
    # Analytics models
    AnalyticsData, TimeBasedMetrics, CodeQualityMetrics,
    CollaborationMetrics, RepositoryInsights, ComparativeAnalytics,
    AdvancedVisualizations, ExportRequest, ExportResponse, ShareableLink
)
from pydantic import BaseModel, EmailStr
from typing import Optional, List
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    await connect_to_mongo()
    await cache_service.connect()  # Connect cache service
    yield
    # Shutdown
    await cache_service.disconnect()  # Disconnect cache service
    await close_mongo_connection()


app = FastAPI(
    title="Commityze API",
    description="GitHub Analytics Platform API with MongoDB and Email notifications",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Commityze API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.post("/auth/github/callback", response_model=TokenResponse)
async def github_callback(code: str):
    """
    Handle GitHub OAuth callback
    Exchange authorization code for access token
    """
    # Exchange code for GitHub access token
    github_token = await exchange_code_for_token(code)
    
    # Get user information from GitHub
    github_user = await get_github_user(github_token)
    
    # Create or update user in MongoDB
    user_in_db = await UserService.create_or_update_user(github_user)
    
    # Create our JWT token with github_id
    access_token = create_access_token(
        data={
            "sub": github_user["login"],
            "github_id": str(github_user["id"]),
            "github_token": github_token
        }
    )
    
    # Create user object for response
    user = User(
        id=str(github_user["id"]),
        username=user_in_db.username,
        avatar_url=user_in_db.avatar_url,
        email=user_in_db.email,
        bio=user_in_db.bio,
        location=user_in_db.location,
        joined_date=user_in_db.joined_date,
        email_verified=user_in_db.email_verified,
        notifications=user_in_db.notifications
    )
    
    return TokenResponse(
        access_token=access_token,
        user=user
    )


@app.get("/auth/me", response_model=User)
async def get_me(current_user: dict = Depends(get_current_user)):
    """Get current authenticated user from database"""
    user_in_db = await UserService.get_user_by_github_id(current_user["github_id"])
    
    if not user_in_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    return User(
        id=user_in_db.github_id,
        username=user_in_db.username,
        avatar_url=user_in_db.avatar_url,
        email=user_in_db.email,
        bio=user_in_db.bio,
        location=user_in_db.location,
        joined_date=user_in_db.joined_date,
        email_verified=user_in_db.email_verified,
        notifications=user_in_db.notifications
    )


@app.get("/api/dashboard", response_model=DashboardData)
async def get_dashboard(current_user: dict = Depends(get_current_user)):
    """
    Get complete dashboard data using OPTIMIZED GraphQL API (Single Request)
    
    Now with MongoDB caching:
    - Caches dashboard data after fetching
    - Implements FIFO policy (max 10 records per user)
    - Automatically deletes oldest record when limit reached
    
    Returns:
    - User information
    - Accurate commit statistics (from GraphQL)
    - Accurate PR statistics (from GraphQL)
    - All repositories (including forks and org repos)
    - Activity charts data
    - Recent commits and PRs
    """
    try:
        # Use GraphQL service for optimized data fetching
        github_service = GitHubGraphQLService(current_user["github_token"])
        dashboard_data = await github_service.get_dashboard_data(current_user["username"])
        
        logger.info(f"✅ Dashboard data fetched via GraphQL for {current_user['username']}: "
                   f"{dashboard_data.commit_stats.total_commits} commits, "
                   f"{dashboard_data.pr_stats.total_prs} PRs, "
                   f"{len(dashboard_data.repositories)} repos")
        
        # Cache the dashboard data in MongoDB (FIFO enforced)
        await cache_service.save_dashboard_data(
            current_user["username"],
            dashboard_data.model_dump()
        )
        
        return dashboard_data
    except Exception as e:
        logger.error(f"❌ Error in get_dashboard: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to fetch dashboard data: {str(e)}")


@app.get("/api/commits")
async def get_commits(current_user: dict = Depends(get_current_user)):
    """
    Get user's commits using OPTIMIZED GraphQL API
    
    Now with MongoDB caching:
    - Caches commits data after fetching
    - Implements FIFO policy (max 10 records per user)
    
    Returns all commits from the last 30 days across all repositories
    """
    try:
        github_service = GitHubGraphQLService(current_user["github_token"])
        commits = await github_service.get_all_commits(current_user["username"], days=30)
        
        logger.info(f"✅ Fetched {len(commits)} commits via GraphQL for {current_user['username']}")
        
        # Cache the commits data in MongoDB (FIFO enforced)
        await cache_service.save_commits_data(current_user["username"], commits)
        
        return {"commits": commits}
    except Exception as e:
        logger.error(f"❌ Error in get_commits: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to fetch commits: {str(e)}")


@app.get("/api/pull-requests")
async def get_pull_requests(current_user: dict = Depends(get_current_user)):
    """
    Get user's pull requests using OPTIMIZED GraphQL API
    
    Now with MongoDB caching:
    - Caches PRs data after fetching
    - Implements FIFO policy (max 10 records per user)
    
    Returns all PRs with full details (state, reviews, additions, deletions, etc.)
    """
    try:
        github_service = GitHubGraphQLService(current_user["github_token"])
        prs = await github_service.get_all_pull_requests(current_user["username"])
        
        logger.info(f"✅ Fetched {len(prs)} pull requests via GraphQL for {current_user['username']}")
        
        # Cache the PRs data in MongoDB (FIFO enforced)
        await cache_service.save_prs_data(current_user["username"], prs)
        
        return {"pull_requests": prs}
    except Exception as e:
        logger.error(f"❌ Error in get_pull_requests: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to fetch pull requests: {str(e)}")


@app.get("/api/repositories")
async def get_repositories(current_user: dict = Depends(get_current_user)):
    """
    Get user's repositories using OPTIMIZED GraphQL API
    
    OLD: REST API with pagination = multiple requests
    NEW: Single GraphQL query = fast
    
    Returns all repositories (owned, collaborated, organization) with full details
    """
    try:
        github_service = GitHubGraphQLService(current_user["github_token"])
        repos = await github_service.get_all_repositories(current_user["username"])
        
        logger.info(f"✅ Fetched {len(repos)} repositories via GraphQL for {current_user['username']}")
        return {"repositories": repos}
    except Exception as e:
        logger.error(f"❌ Error in get_repositories: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to fetch repositories: {str(e)}")


@app.get("/api/stats/commits")
async def get_commit_stats(current_user: dict = Depends(get_current_user)):
    """Get commit statistics"""
    github_service = GitHubService(current_user["github_token"])
    commits = await github_service.get_user_commits(current_user["username"])
    stats = await github_service.calculate_commit_stats(commits)
    return stats


@app.get("/api/stats/pull-requests")
async def get_pr_stats(current_user: dict = Depends(get_current_user)):
    """Get pull request statistics"""
    github_service = GitHubService(current_user["github_token"])
    prs = await github_service.get_user_pull_requests(current_user["username"])
    stats = await github_service.calculate_pr_stats(prs)
    return stats


# User Profile & Settings Endpoints

class UpdateProfileRequest(BaseModel):
    """Request model for updating user profile"""
    username: str | None = None
    email: EmailStr | None = None


class UpdateNotificationsRequest(BaseModel):
    """Request model for updating notification preferences"""
    weekly_summaries: bool
    ai_insights: bool
    pr_updates: bool
    commit_milestones: bool


@app.put("/api/user/profile", response_model=User)
async def update_user_profile(
    profile_data: UpdateProfileRequest = Body(...),
    current_user: dict = Depends(get_current_user)
):
    """Update user profile (username and/or email)"""
    user_in_db = await UserService.update_user_profile(
        github_id=current_user["github_id"],
        username=profile_data.username,
        email=profile_data.email
    )
    
    if not user_in_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    # If email was updated, send confirmation email
    if profile_data.email and profile_data.email != user_in_db.email:
        confirmation_token = await UserService.create_email_confirmation_token(current_user["github_id"])
        await EmailService.send_confirmation_email(
            to_email=profile_data.email,
            username=user_in_db.username,
            confirmation_token=confirmation_token
        )
    
    return User(
        id=user_in_db.github_id,
        username=user_in_db.username,
        avatar_url=user_in_db.avatar_url,
        email=user_in_db.email,
        bio=user_in_db.bio,
        location=user_in_db.location,
        joined_date=user_in_db.joined_date,
        email_verified=user_in_db.email_verified,
        notifications=user_in_db.notifications
    )


@app.put("/api/user/notifications", response_model=User)
async def update_notification_preferences(
    notifications: UpdateNotificationsRequest = Body(...),
    current_user: dict = Depends(get_current_user)
):
    """Update user notification preferences"""
    prefs = NotificationPreferences(
        weekly_summaries=notifications.weekly_summaries,
        ai_insights=notifications.ai_insights,
        pr_updates=notifications.pr_updates,
        commit_milestones=notifications.commit_milestones
    )
    
    user_in_db = await UserService.update_notification_preferences(
        github_id=current_user["github_id"],
        preferences=prefs
    )
    
    if not user_in_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    return User(
        id=user_in_db.github_id,
        username=user_in_db.username,
        avatar_url=user_in_db.avatar_url,
        email=user_in_db.email,
        bio=user_in_db.bio,
        location=user_in_db.location,
        joined_date=user_in_db.joined_date,
        email_verified=user_in_db.email_verified,
        notifications=user_in_db.notifications
    )


@app.post("/api/user/send-confirmation")
async def send_confirmation_email_endpoint(current_user: dict = Depends(get_current_user)):
    """Send or resend email confirmation"""
    user_in_db = await UserService.get_user_by_github_id(current_user["github_id"])
    
    if not user_in_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    if not user_in_db.email:
        raise HTTPException(status_code=400, detail="No email address set")
    
    if user_in_db.email_verified:
        return {"message": "Email already verified"}
    
    # Create confirmation token
    confirmation_token = await UserService.create_email_confirmation_token(current_user["github_id"])
    
    # Send email
    await EmailService.send_confirmation_email(
        to_email=user_in_db.email,
        username=user_in_db.username,
        confirmation_token=confirmation_token
    )
    
    return {"message": "Confirmation email sent successfully"}


@app.get("/api/user/confirm-email")
async def confirm_email(token: str):
    """Confirm user email with token"""
    github_id = await UserService.verify_email_token(token)
    
    if not github_id:
        raise HTTPException(status_code=400, detail="Invalid or expired token")
    
    # Mark email as verified
    user_in_db = await UserService.verify_user_email(github_id)
    
    if not user_in_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "message": "Email confirmed successfully",
        "email_verified": True
    }


# Email Testing & Notification Endpoints

@app.post("/api/notifications/test-weekly-summary")
async def test_weekly_summary(current_user: dict = Depends(get_current_user)):
    """Test weekly summary email (for development)"""
    user_in_db = await UserService.get_user_by_github_id(current_user["github_id"])
    
    if not user_in_db or not user_in_db.email:
        raise HTTPException(status_code=400, detail="No email address set")
    
    # Mock summary data
    summary_data = {
        "week": "Oct 20 - Oct 26, 2025",
        "commits": 42,
        "prs": 5,
        "lines_added": 1250
    }
    
    await EmailService.send_weekly_summary(
        to_email=user_in_db.email,
        username=user_in_db.username,
        summary_data=summary_data
    )
    
    return {"message": "Test email sent successfully"}


@app.post("/api/notifications/test-custom")
async def test_custom_notification(
    notification_type: str = Body(..., embed=True),
    current_user: dict = Depends(get_current_user)
):
    """Test custom notification email"""
    user_in_db = await UserService.get_user_by_github_id(current_user["github_id"])
    
    if not user_in_db or not user_in_db.email:
        raise HTTPException(status_code=400, detail="No email address set")
    
    # Mock notification data
    notification_data = {
        "ai_insights": {
            "title": "🤖 New AI Insight",
            "message": "Your code quality has improved by 15% this week! Great refactoring on the authentication module."
        },
        "pr_updates": {
            "title": "🔔 PR Merged!",
            "message": "Your pull request 'Add user authentication' has been merged into main branch."
        },
        "commit_milestones": {
            "title": "🎯 Milestone Achieved!",
            "message": "Congratulations! You've reached 100 commits this month. Keep up the great work!"
        }
    }
    
    data = notification_data.get(notification_type, {
        "title": "Test Notification",
        "message": "This is a test notification."
    })
    
    await EmailService.send_notification_email(
        to_email=user_in_db.email,
        username=user_in_db.username,
        notification_type=notification_type,
        data=data
    )
    
    return {"message": f"Test {notification_type} email sent successfully"}


# ============ ANALYTICS ENDPOINTS ============

@app.get("/api/analytics/all", response_model=AnalyticsData)
async def get_all_analytics(
    days: int = 90,
    current_user: dict = Depends(get_current_user)
):
    """
    Get comprehensive analytics data (all categories combined)
    
    Now with MongoDB caching:
    - Caches analytics data after generation
    - Implements FIFO policy (max 10 records per user)
    - Separate cache entry for each 'days' parameter
    
    Query Parameters:
    - days: Number of days to analyze (default: 90)
    
    Returns all 8 analytics categories:
    1. Time-Based Metrics
    2. Code Quality Metrics
    3. Collaboration Metrics
    4. Repository Insights
    5. Comparative Analytics
    6. Advanced Visualizations
    """
    try:
        analytics_service = GitHubAnalyticsService(current_user["github_token"])
        
        # Fetch all analytics categories
        time_metrics = await analytics_service.get_time_based_metrics(current_user["username"], days)
        code_quality = await analytics_service.get_code_quality_metrics(current_user["username"], days)
        collaboration = await analytics_service.get_collaboration_metrics(current_user["username"], days)
        repo_insights = await analytics_service.get_repository_insights(current_user["username"], days)
        comparative = await analytics_service.get_comparative_analytics(current_user["username"])
        visualizations = await analytics_service.get_advanced_visualizations(current_user["username"], days)
        
        analytics_data = AnalyticsData(
            time_based_metrics=time_metrics,
            code_quality_metrics=code_quality,
            collaboration_metrics=collaboration,
            repository_insights=repo_insights,
            comparative_analytics=comparative,
            advanced_visualizations=visualizations
        )
        
        logger.info(f"✅ Complete analytics generated for {current_user['username']}")
        
        # Cache the analytics data in MongoDB (FIFO enforced)
        await cache_service.save_analytics_data(
            current_user["username"],
            analytics_data.model_dump(),
            days
        )
        
        return analytics_data
        
    except Exception as e:
        logger.error(f"❌ Error in get_all_analytics: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to generate analytics: {str(e)}")


@app.get("/api/analytics/time-metrics", response_model=TimeBasedMetrics)
async def get_time_metrics(
    days: int = 90,
    current_user: dict = Depends(get_current_user)
):
    """
    Get time-based analytics metrics (GraphQL)
    
    Includes:
    - PR merge time trends
    - Review response times
    - Commit frequency by day of week
    - Peak productivity hours
    """
    try:
        analytics_service = GitHubAnalyticsService(current_user["github_token"])
        metrics = await analytics_service.get_time_based_metrics(current_user["username"], days)
        
        logger.info(f"✅ Time-based metrics generated for {current_user['username']}")
        return metrics
        
    except Exception as e:
        logger.error(f"❌ Error in get_time_metrics: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to fetch time metrics: {str(e)}")


@app.get("/api/analytics/code-quality", response_model=CodeQualityMetrics)
async def get_code_quality(
    days: int = 90,
    current_user: dict = Depends(get_current_user)
):
    """
    Get code quality metrics (GraphQL)
    
    Includes:
    - Code changes trend over time
    - Code churn analysis
    - File change frequency (hotspots)
    - PR size trends
    """
    try:
        analytics_service = GitHubAnalyticsService(current_user["github_token"])
        metrics = await analytics_service.get_code_quality_metrics(current_user["username"], days)
        
        logger.info(f"✅ Code quality metrics generated for {current_user['username']}")
        return metrics
        
    except Exception as e:
        logger.error(f"❌ Error in get_code_quality: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to fetch code quality metrics: {str(e)}")


@app.get("/api/analytics/collaboration", response_model=CollaborationMetrics)
async def get_collaboration_metrics(
    days: int = 90,
    current_user: dict = Depends(get_current_user)
):
    """
    Get collaboration metrics (GraphQL)
    
    Includes:
    - Review participation rates
    - Most reviewed repositories
    - Reviewer turnaround times
    - Collaboration network
    """
    try:
        analytics_service = GitHubAnalyticsService(current_user["github_token"])
        metrics = await analytics_service.get_collaboration_metrics(current_user["username"], days)
        
        logger.info(f"✅ Collaboration metrics generated for {current_user['username']}")
        return metrics
        
    except Exception as e:
        logger.error(f"❌ Error in get_collaboration_metrics: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to fetch collaboration metrics: {str(e)}")


@app.get("/api/analytics/repository-insights", response_model=RepositoryInsights)
async def get_repo_insights(
    days: int = 90,
    current_user: dict = Depends(get_current_user)
):
    """
    Get repository insights (GraphQL + REST)
    
    Includes:
    - Most active repositories
    - Contribution distribution
    - Language usage breakdown
    - Repository health scores
    """
    try:
        analytics_service = GitHubAnalyticsService(current_user["github_token"])
        insights = await analytics_service.get_repository_insights(current_user["username"], days)
        
        logger.info(f"✅ Repository insights generated for {current_user['username']}")
        return insights
        
    except Exception as e:
        logger.error(f"❌ Error in get_repo_insights: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to fetch repository insights: {str(e)}")


@app.get("/api/analytics/comparative", response_model=ComparativeAnalytics)
async def get_comparative_analytics(
    current_user: dict = Depends(get_current_user)
):
    """
    Get comparative analytics (Custom REST)
    
    Includes:
    - Month-over-month comparison
    - Year-over-year growth
    - Contribution streaks
    - Activity trends
    """
    try:
        analytics_service = GitHubAnalyticsService(current_user["github_token"])
        analytics = await analytics_service.get_comparative_analytics(current_user["username"])
        
        logger.info(f"✅ Comparative analytics generated for {current_user['username']}")
        return analytics
        
    except Exception as e:
        logger.error(f"❌ Error in get_comparative_analytics: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to fetch comparative analytics: {str(e)}")


@app.get("/api/analytics/visualizations", response_model=AdvancedVisualizations)
async def get_visualizations(
    days: int = 90,
    current_user: dict = Depends(get_current_user)
):
    """
    Get advanced visualization data (Hybrid)
    
    Includes:
    - Sunburst chart data (repository hierarchy)
    - Sankey diagram data (code flow)
    - Radar chart data (skill assessment)
    - Timeline events (major contributions)
    """
    try:
        analytics_service = GitHubAnalyticsService(current_user["github_token"])
        viz_data = await analytics_service.get_advanced_visualizations(current_user["username"], days)
        
        logger.info(f"✅ Visualization data generated for {current_user['username']}")
        return viz_data
        
    except Exception as e:
        logger.error(f"❌ Error in get_visualizations: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to fetch visualization data: {str(e)}")


# ============ EXPORT & REPORTS ENDPOINTS ============

@app.post("/api/exports/generate", response_model=ExportResponse)
async def generate_export(
    export_request: ExportRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Generate CSV or PDF export of analytics data
    
    Request Body:
    - format: "pdf" or "csv"
    - date_range_start: ISO date string
    - date_range_end: ISO date string
    - include_charts: boolean
    - sections: list of section names to include
    """
    try:
        # Fetch analytics data
        analytics_service = GitHubAnalyticsService(current_user["github_token"])
        
        # Calculate days from date range
        from datetime import datetime
        start_date = datetime.fromisoformat(export_request.date_range_start.replace("Z", "+00:00"))
        end_date = datetime.fromisoformat(export_request.date_range_end.replace("Z", "+00:00"))
        days = (end_date - start_date).days
        
        # Generate analytics data
        time_metrics = await analytics_service.get_time_based_metrics(current_user["username"], days)
        code_quality = await analytics_service.get_code_quality_metrics(current_user["username"], days)
        collaboration = await analytics_service.get_collaboration_metrics(current_user["username"], days)
        repo_insights = await analytics_service.get_repository_insights(current_user["username"], days)
        comparative = await analytics_service.get_comparative_analytics(current_user["username"])
        
        analytics_data = AnalyticsData(
            time_based_metrics=time_metrics,
            code_quality_metrics=code_quality,
            collaboration_metrics=collaboration,
            repository_insights=repo_insights,
            comparative_analytics=comparative
        )
        
        # Generate export
        if export_request.format == "csv":
            response = await export_service.generate_csv_export(analytics_data, export_request)
        else:  # pdf
            response = await export_service.generate_pdf_export(analytics_data, export_request)
        
        logger.info(f"✅ {export_request.format.upper()} export generated for {current_user['username']}")
        return response
        
    except Exception as e:
        logger.error(f"❌ Error generating export: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to generate export: {str(e)}")


@app.post("/api/exports/share", response_model=ShareableLink)
async def create_shareable_link(
    days: int = 90,
    expiry_hours: int = 24,
    current_user: dict = Depends(get_current_user)
):
    """
    Create a shareable link for analytics snapshot
    
    Query Parameters:
    - days: Number of days to include in snapshot (default: 90)
    - expiry_hours: Hours until link expires (default: 24)
    """
    try:
        # Generate analytics snapshot
        analytics_service = GitHubAnalyticsService(current_user["github_token"])
        
        time_metrics = await analytics_service.get_time_based_metrics(current_user["username"], days)
        code_quality = await analytics_service.get_code_quality_metrics(current_user["username"], days)
        collaboration = await analytics_service.get_collaboration_metrics(current_user["username"], days)
        repo_insights = await analytics_service.get_repository_insights(current_user["username"], days)
        
        analytics_data = AnalyticsData(
            time_based_metrics=time_metrics,
            code_quality_metrics=code_quality,
            collaboration_metrics=collaboration,
            repository_insights=repo_insights
        )
        
        # Create shareable link
        link = await export_service.create_shareable_link(
            analytics_data,
            current_user["username"],
            expiry_hours
        )
        
        logger.info(f"✅ Shareable link created for {current_user['username']}: {link.link_id}")
        return link
        
    except Exception as e:
        logger.error(f"❌ Error creating shareable link: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to create shareable link: {str(e)}")


@app.get("/api/exports/shared/{link_id}", response_model=AnalyticsData)
async def get_shared_analytics(link_id: str):
    """
    Retrieve analytics data from a shareable link (no authentication required)
    """
    try:
        analytics_data = await export_service.get_shareable_data(link_id)
        logger.info(f"✅ Shared analytics accessed: {link_id}")
        return analytics_data
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error retrieving shared analytics: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to retrieve shared analytics: {str(e)}")


@app.get("/api/exports/download/{filename}")
async def download_export(filename: str):
    """
    Download an exported CSV file
    
    Path Parameters:
    - filename: The name of the export file (e.g., analytics_export_20240127_193930.csv)
    
    Returns:
    - CSV file download
    """
    try:
        # Get the file content
        csv_content = export_service.get_export_file(filename)
        
        logger.info(f"✅ Export file downloaded: {filename}")
        
        # Return as downloadable file
        return Response(
            content=csv_content,
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
        
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error downloading export: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to download export: {str(e)}")


class EmailReportRequest(BaseModel):
    """Request model for scheduling email reports"""
    frequency: str  # "daily", "weekly", "monthly"
    sections: List[str]


@app.post("/api/reports/schedule")
async def schedule_email_report(
    request: EmailReportRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Schedule automated email reports
    
    Request Body:
    - frequency: "daily", "weekly", or "monthly"
    - sections: list of analytics sections to include
    """
    try:
        user_in_db = await UserService.get_user_by_github_id(current_user["github_id"])
        
        if not user_in_db or not user_in_db.email:
            raise HTTPException(status_code=400, detail="No email address set. Please update your profile.")
        
        schedule = await export_service.schedule_email_report(
            current_user["username"],
            user_in_db.email,
            request.frequency,
            request.sections
        )
        
        logger.info(f"✅ Email report scheduled for {user_in_db.email}: {request.frequency}")
        return schedule
        
    except Exception as e:
        logger.error(f"❌ Error scheduling email report: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to schedule email report: {str(e)}")


# ============================================
# CACHE MANAGEMENT ENDPOINTS
# ============================================

@app.get("/api/cache/stats")
async def get_cache_stats(current_user: dict = Depends(get_current_user)):
    """
    Get cache statistics for current user
    
    Returns:
    - Number of cached records per collection
    - Total cached records
    """
    try:
        stats = await cache_service.get_cache_stats(current_user["username"])
        logger.info(f"✅ Cache stats retrieved for {current_user['username']}")
        return stats
    except Exception as e:
        logger.error(f"❌ Error getting cache stats: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to get cache stats: {str(e)}")


@app.delete("/api/cache/clear")
async def clear_user_cache(current_user: dict = Depends(get_current_user)):
    """
    Clear all cached data for current user
    Useful for forcing fresh data fetch
    """
    try:
        deleted_count = await cache_service.clear_user_cache(current_user["username"])
        logger.info(f"✅ Cleared {deleted_count} cached records for {current_user['username']}")
        return {
            "message": "Cache cleared successfully",
            "deleted_count": deleted_count
        }
    except Exception as e:
        logger.error(f"❌ Error clearing cache: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to clear cache: {str(e)}")


@app.get("/api/cache/dashboard/history")
async def get_dashboard_history(
    limit: int = 10,
    current_user: dict = Depends(get_current_user)
):
    """
    Get dashboard data history (last N cached records)
    Useful for seeing data changes over time
    """
    try:
        history = await cache_service.get_dashboard_history(current_user["username"], limit)
        logger.info(f"✅ Retrieved {len(history)} dashboard history records for {current_user['username']}")
        return {"history": history}
    except Exception as e:
        logger.error(f"❌ Error getting dashboard history: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to get dashboard history: {str(e)}")


# ============================================
# GEMINI AI INSIGHTS ENDPOINTS
# ============================================

@app.post("/api/gemini/dashboard/generate")
async def generate_dashboard_ai_insights(
    send_email: bool = True,
    current_user: dict = Depends(get_current_user)
):
    """
    Generate AI insights for dashboard data using Gemini
    Automatically sends email notification if send_email=true
    """
    try:
        # Get latest dashboard data from cache
        dashboard_data = await cache_service.get_dashboard_data(current_user["username"])
        
        if not dashboard_data:
            raise HTTPException(
                status_code=404,
                detail="No dashboard data found. Please visit dashboard first."
            )
        
        # Get user email
        user_email = None
        if send_email:
            user = await UserService.get_user_by_github_id(current_user["github_id"])
            user_email = user.email if user else None
        
        # Generate insights
        insights = await gemini_service.generate_dashboard_insights(
            username=current_user["username"],
            dashboard_data=dashboard_data,
            user_email=user_email
        )
        
        logger.info(f"✅ Dashboard AI insights generated for {current_user['username']}")
        return insights
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error generating dashboard AI insights: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to generate insights: {str(e)}")


@app.post("/api/gemini/commits/generate")
async def generate_commits_ai_insights(
    send_email: bool = True,
    current_user: dict = Depends(get_current_user)
):
    """
    Generate AI insights for commits data using Gemini
    Automatically sends email notification if send_email=true
    """
    try:
        # Get latest commits data from cache
        commits_data = await cache_service.get_commits_data(current_user["username"])
        
        if not commits_data:
            raise HTTPException(
                status_code=404,
                detail="No commits data found. Please visit commits page first."
            )
        
        # Get user email
        user_email = None
        if send_email:
            user = await UserService.get_user_by_github_id(current_user["github_id"])
            user_email = user.email if user else None
        
        # Generate insights
        insights = await gemini_service.generate_commits_insights(
            username=current_user["username"],
            commits_data=commits_data,
            user_email=user_email
        )
        
        logger.info(f"✅ Commits AI insights generated for {current_user['username']}")
        return insights
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error generating commits AI insights: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to generate insights: {str(e)}")


@app.post("/api/gemini/pull-requests/generate")
async def generate_prs_ai_insights(
    send_email: bool = True,
    current_user: dict = Depends(get_current_user)
):
    """
    Generate AI insights for pull requests data using Gemini
    Automatically sends email notification if send_email=true
    """
    try:
        # Get latest PRs data from cache
        prs_data = await cache_service.get_prs_data(current_user["username"])
        
        if not prs_data:
            raise HTTPException(
                status_code=404,
                detail="No pull requests data found. Please visit PRs page first."
            )
        
        # Get user email
        user_email = None
        if send_email:
            user = await UserService.get_user_by_github_id(current_user["github_id"])
            user_email = user.email if user else None
        
        # Generate insights
        insights = await gemini_service.generate_prs_insights(
            username=current_user["username"],
            prs_data=prs_data,
            user_email=user_email
        )
        
        logger.info(f"✅ PRs AI insights generated for {current_user['username']}")
        return insights
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error generating PRs AI insights: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to generate insights: {str(e)}")


@app.post("/api/gemini/analytics/generate")
async def generate_analytics_ai_insights(
    send_email: bool = True,
    current_user: dict = Depends(get_current_user)
):
    """
    Generate AI insights for analytics data using Gemini
    Automatically sends email notification if send_email=true
    """
    try:
        # Get latest analytics data from cache
        analytics_data = await cache_service.get_analytics_data(current_user["username"])
        
        if not analytics_data:
            raise HTTPException(
                status_code=404,
                detail="No analytics data found. Please visit analytics page first."
            )
        
        # Get user email
        user_email = None
        if send_email:
            user = await UserService.get_user_by_github_id(current_user["github_id"])
            user_email = user.email if user else None
        
        # Generate insights
        insights = await gemini_service.generate_analytics_insights(
            username=current_user["username"],
            analytics_data=analytics_data,
            user_email=user_email
        )
        
        logger.info(f"✅ Analytics AI insights generated for {current_user['username']}")
        return insights
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error generating analytics AI insights: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to generate insights: {str(e)}")


# ============================================
# GEMINI INSIGHTS RETRIEVAL ENDPOINTS
# ============================================

@app.get("/api/gemini/dashboard/insights")
async def get_dashboard_insights(
    limit: int = 10,
    current_user: dict = Depends(get_current_user)
):
    """
    Get dashboard AI insights history
    Returns last N insights generated for dashboard
    """
    try:
        insights = await gemini_service.get_dashboard_insights(
            username=current_user["username"],
            limit=limit
        )
        
        logger.info(f"✅ Retrieved {len(insights)} dashboard insights for {current_user['username']}")
        return {"insights": insights, "count": len(insights)}
        
    except Exception as e:
        logger.error(f"❌ Error retrieving dashboard insights: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to retrieve insights: {str(e)}")


@app.get("/api/gemini/commits/insights")
async def get_commits_insights(
    limit: int = 10,
    current_user: dict = Depends(get_current_user)
):
    """
    Get commits AI insights history
    Returns last N insights generated for commits
    """
    try:
        insights = await gemini_service.get_commits_insights(
            username=current_user["username"],
            limit=limit
        )
        
        logger.info(f"✅ Retrieved {len(insights)} commits insights for {current_user['username']}")
        return {"insights": insights, "count": len(insights)}
        
    except Exception as e:
        logger.error(f"❌ Error retrieving commits insights: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to retrieve insights: {str(e)}")


@app.get("/api/gemini/pull-requests/insights")
async def get_prs_insights(
    limit: int = 10,
    current_user: dict = Depends(get_current_user)
):
    """
    Get pull requests AI insights history
    Returns last N insights generated for PRs
    """
    try:
        insights = await gemini_service.get_prs_insights(
            username=current_user["username"],
            limit=limit
        )
        
        logger.info(f"✅ Retrieved {len(insights)} PRs insights for {current_user['username']}")
        return {"insights": insights, "count": len(insights)}
        
    except Exception as e:
        logger.error(f"❌ Error retrieving PRs insights: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to retrieve insights: {str(e)}")


@app.get("/api/gemini/analytics/insights")
async def get_analytics_insights(
    limit: int = 10,
    current_user: dict = Depends(get_current_user)
):
    """
    Get analytics AI insights history
    Returns last N insights generated for analytics
    """
    try:
        insights = await gemini_service.get_analytics_insights(
            username=current_user["username"],
            limit=limit
        )
        
        logger.info(f"✅ Retrieved {len(insights)} analytics insights for {current_user['username']}")
        return {"insights": insights, "count": len(insights)}
        
    except Exception as e:
        logger.error(f"❌ Error retrieving analytics insights: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to retrieve insights: {str(e)}")


@app.get("/api/gemini/insights/overview")
async def get_all_insights_overview(current_user: dict = Depends(get_current_user)):
    """
    Get complete overview of all AI insights
    Returns the latest insight from each category (dashboard, commits, PRs, analytics)
    """
    try:
        overview = await gemini_service.get_all_insights_overview(current_user["username"])
        
        logger.info(f"✅ Retrieved insights overview for {current_user['username']}")
        return overview
        
    except Exception as e:
        logger.error(f"❌ Error retrieving insights overview: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to retrieve insights overview: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True
    )
