from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel, EmailStr, Field
from bson import ObjectId


class PyObjectId(str):
    """Custom ObjectId type for Pydantic v2"""
    @classmethod
    def __get_pydantic_core_schema__(cls, source_type, handler):
        from pydantic_core import core_schema
        
        return core_schema.union_schema([
            core_schema.is_instance_schema(ObjectId),
            core_schema.chain_schema([
                core_schema.str_schema(),
                core_schema.no_info_plain_validator_function(cls.validate),
            ])
        ], serialization=core_schema.plain_serializer_function_ser_schema(
            lambda x: str(x)
        ))
    
    @classmethod
    def validate(cls, v):
        if isinstance(v, ObjectId):
            return v
        if isinstance(v, str) and ObjectId.is_valid(v):
            return ObjectId(v)
        raise ValueError("Invalid ObjectId")


class NotificationPreferences(BaseModel):
    """User notification preferences"""
    weekly_summaries: bool = True
    ai_insights: bool = True
    pr_updates: bool = True
    commit_milestones: bool = True


class UserInDB(BaseModel):
    """User model in database"""
    id: Optional[PyObjectId] = Field(default=None, alias="_id")
    github_id: str
    username: str
    email: Optional[str] = None
    avatar_url: str
    bio: Optional[str] = None
    location: Optional[str] = None
    joined_date: str
    email_verified: bool = False
    notifications: NotificationPreferences = Field(default_factory=NotificationPreferences)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    model_config = {
        "populate_by_name": True,
        "arbitrary_types_allowed": True,
        "json_encoders": {ObjectId: str}
    }


class User(BaseModel):
    """GitHub user model"""
    id: str
    username: str
    avatar_url: str
    email: Optional[str] = None
    bio: Optional[str] = None
    location: Optional[str] = None
    joined_date: str
    email_verified: bool = False
    notifications: NotificationPreferences = Field(default_factory=NotificationPreferences)


class TokenResponse(BaseModel):
    """OAuth token response"""
    access_token: str
    token_type: str = "bearer"
    user: User


class CommitStats(BaseModel):
    """Commit statistics"""
    total_commits: int
    weekly_commits: int
    lines_added: int
    lines_deleted: int
    files_changed: int
    average_commits_per_day: float


class PRStats(BaseModel):
    """Pull request statistics"""
    total_prs: int
    open_prs: int
    merged_prs: int
    closed_prs: int
    average_review_time: str
    weekly_prs: int


class CommitActivity(BaseModel):
    """Commit activity data point"""
    date: str
    commits: int
    additions: int
    deletions: int


class AIInsight(BaseModel):
    """AI-generated insight"""
    id: str
    type: Literal["success", "warning", "info", "tip"]
    title: str
    message: str
    timestamp: str
    category: Literal["performance", "refactoring", "collaboration", "productivity", "code-quality"]


class Repository(BaseModel):
    """Repository information"""
    id: int
    name: str
    full_name: str
    description: Optional[str] = None
    language: Optional[str] = None
    stars: int
    forks: int
    open_issues: int
    created_at: str
    updated_at: str


class Commit(BaseModel):
    """Commit information"""
    sha: str
    message: str
    author: str
    date: str
    additions: int
    deletions: int
    total_changes: int
    repo_name: str


class PullRequest(BaseModel):
    """Pull request information"""
    id: int
    number: int
    title: str
    state: str
    created_at: str
    updated_at: str
    closed_at: Optional[str] = None
    merged_at: Optional[str] = None
    repo_name: str
    additions: int
    deletions: int
    changed_files: int


class DashboardData(BaseModel):
    """Complete dashboard data"""
    user: User
    commit_stats: CommitStats
    pr_stats: PRStats
    commit_activity: list[CommitActivity]
    recent_commits: list[Commit]
    recent_prs: list[PullRequest]
    repositories: list[Repository]


# ============ ANALYTICS MODELS ============

# 1. Time-Based Metrics Models
class PRMergeTrend(BaseModel):
    """PR merge time trend data"""
    week: str  # e.g., "2025-W01"
    average_merge_time_hours: float
    median_merge_time_hours: float
    pr_count: int


class ReviewResponseTime(BaseModel):
    """Review response time metrics"""
    pr_number: int
    pr_title: str
    created_at: str
    first_review_at: Optional[str] = None
    response_time_hours: Optional[float] = None
    repo_name: str


class CommitFrequencyDay(BaseModel):
    """Commit frequency by day of week"""
    day: str  # e.g., "Monday"
    commit_count: int
    percentage: float


class ProductivityHour(BaseModel):
    """Peak productivity hour data"""
    hour: int  # 0-23
    commit_count: int
    percentage: float


class TimeBasedMetrics(BaseModel):
    """All time-based analytics metrics"""
    pr_merge_trends: list[PRMergeTrend]
    review_response_times: list[ReviewResponseTime]
    commit_frequency_by_day: list[CommitFrequencyDay]
    peak_productivity_hours: list[ProductivityHour]
    total_commits_analyzed: int
    total_prs_analyzed: int


# 2. Code Quality Metrics Models
class CodeChangesTrend(BaseModel):
    """Code changes over time"""
    date: str
    additions: int
    deletions: int
    net_change: int
    files_changed: int


class CodeChurn(BaseModel):
    """Code churn metrics (code added then deleted)"""
    file_path: str
    additions: int
    deletions: int
    churn_rate: float  # deletions / additions
    repo_name: str


class FileChangeFrequency(BaseModel):
    """Files changed frequency (hotspots)"""
    file_path: str
    change_count: int
    repos: list[str]
    last_changed: str


class PRSizeTrend(BaseModel):
    """PR size trend over time"""
    week: str
    average_additions: float
    average_deletions: float
    average_files_changed: float
    pr_count: int


class CodeQualityMetrics(BaseModel):
    """All code quality metrics"""
    code_changes_trend: list[CodeChangesTrend]
    code_churn: list[CodeChurn]
    file_hotspots: list[FileChangeFrequency]
    pr_size_trends: list[PRSizeTrend]
    total_lines_added: int
    total_lines_deleted: int
    average_churn_rate: float


# 3. Collaboration Metrics Models
class ReviewParticipation(BaseModel):
    """Review participation metrics"""
    reviewer: str
    reviews_given: int
    avg_response_time_hours: float
    repos_reviewed: list[str]


class RepositoryReviewStats(BaseModel):
    """Most reviewed repositories"""
    repo_name: str
    total_reviews: int
    total_prs: int
    review_rate: float  # reviews per PR
    avg_review_time_hours: float


class ReviewerTurnaround(BaseModel):
    """Review turnaround time per reviewer"""
    reviewer: str
    average_turnaround_hours: float
    reviews_count: int
    fastest_review_hours: float
    slowest_review_hours: float


class CollaborationNode(BaseModel):
    """Collaboration network node"""
    user: str
    avatar_url: Optional[str] = None
    interaction_count: int
    relationship: str  # "reviewed_by", "reviewed_for", "collaborated"


class CollaborationMetrics(BaseModel):
    """All collaboration metrics"""
    review_participation: list[ReviewParticipation]
    most_reviewed_repos: list[RepositoryReviewStats]
    reviewer_turnaround: list[ReviewerTurnaround]
    collaboration_network: list[CollaborationNode]
    total_reviewers: int
    total_reviews: int


# 4. Repository Insights Models
class RepositoryActivity(BaseModel):
    """Repository activity metrics"""
    repo_name: str
    commit_count: int
    pr_count: int
    issue_count: int
    stars: int
    forks: int
    activity_score: float
    last_active: str


class ContributionDistribution(BaseModel):
    """Contribution distribution across repos"""
    repo_name: str
    commit_percentage: float
    pr_percentage: float
    total_contributions: int


class LanguageUsage(BaseModel):
    """Language usage breakdown"""
    language: str
    bytes: int
    percentage: float
    repos_using: list[str]


class RepositoryHealth(BaseModel):
    """Repository health score"""
    repo_name: str
    health_score: float  # 0-100
    has_readme: bool
    has_license: bool
    has_description: bool
    recent_activity: bool
    open_issues_count: int
    stars: int


class RepositoryInsights(BaseModel):
    """All repository insights"""
    most_active_repos: list[RepositoryActivity]
    contribution_distribution: list[ContributionDistribution]
    language_usage: list[LanguageUsage]
    repository_health: list[RepositoryHealth]
    total_repos: int
    total_languages: int


# 5. Comparative Analytics Models
class MonthComparison(BaseModel):
    """Month-over-month comparison"""
    current_month: str
    previous_month: str
    commits_current: int
    commits_previous: int
    commits_change_percent: float
    prs_current: int
    prs_previous: int
    prs_change_percent: float
    reviews_current: int
    reviews_previous: int
    reviews_change_percent: float


class YearComparison(BaseModel):
    """Year-over-year comparison"""
    current_year: int
    previous_year: int
    commits_current: int
    commits_previous: int
    growth_percent: float
    prs_current: int
    prs_previous: int
    repos_created_current: int
    repos_created_previous: int


class StreakInfo(BaseModel):
    """Contribution streak information"""
    current_streak: int
    longest_streak: int
    streak_start_date: Optional[str] = None
    streak_end_date: Optional[str] = None
    active_days: list[str]


class ComparativeAnalytics(BaseModel):
    """All comparative analytics"""
    month_comparison: MonthComparison
    year_comparison: Optional[YearComparison] = None
    streak_info: StreakInfo
    total_active_days: int
    total_inactive_days: int


# 6. Advanced Visualizations Models
class SunburstNode(BaseModel):
    """Sunburst chart node for repository hierarchy"""
    name: str
    value: int
    children: Optional[list['SunburstNode']] = None


class SankeyLink(BaseModel):
    """Sankey diagram link for code flow"""
    source: str
    target: str
    value: int


class RadarMetric(BaseModel):
    """Radar chart metric for skill assessment"""
    skill: str
    value: float
    max_value: float


class TimelineEvent(BaseModel):
    """Timeline event for major contributions"""
    date: str
    event_type: str  # "commit", "pr_merged", "repo_created", "milestone"
    title: str
    description: str
    repo_name: Optional[str] = None
    impact_score: int


class AdvancedVisualizations(BaseModel):
    """All advanced visualization data"""
    sunburst_data: SunburstNode
    sankey_links: list[SankeyLink]
    radar_metrics: list[RadarMetric]
    timeline_events: list[TimelineEvent]


# 7. Export & Reports Models
class ExportRequest(BaseModel):
    """Export request model"""
    format: Literal["pdf", "csv"]
    date_range_start: str
    date_range_end: str
    include_charts: bool = True
    sections: list[str]  # ["time-metrics", "code-quality", etc.]


class ExportResponse(BaseModel):
    """Export response model"""
    download_url: str
    expires_at: str
    file_size_bytes: int
    format: str


class ShareableLink(BaseModel):
    """Shareable analytics link"""
    link_id: str
    url: str
    created_at: str
    expires_at: str
    view_count: int


class EmailReportSchedule(BaseModel):
    """Email report schedule"""
    frequency: Literal["daily", "weekly", "monthly"]
    email: str
    sections: list[str]
    next_send_date: str
    active: bool


# 8. Combined Analytics Response
class AnalyticsData(BaseModel):
    """Complete analytics data response"""
    time_based_metrics: Optional[TimeBasedMetrics] = None
    code_quality_metrics: Optional[CodeQualityMetrics] = None
    collaboration_metrics: Optional[CollaborationMetrics] = None
    repository_insights: Optional[RepositoryInsights] = None
    comparative_analytics: Optional[ComparativeAnalytics] = None
    advanced_visualizations: Optional[AdvancedVisualizations] = None
    generated_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


# Allow forward references for nested models
SunburstNode.model_rebuild()
