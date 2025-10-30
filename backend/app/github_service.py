from datetime import datetime, timedelta, timezone
from typing import Optional, List, Dict, Any
import httpx
from app.models import (
    User, CommitStats, PRStats, CommitActivity, 
    Repository, Commit, PullRequest, DashboardData
)
import logging

logger = logging.getLogger(__name__)


class GitHubService:
    """Service for interacting with GitHub API"""
    
    def __init__(self, access_token: str):
        self.access_token = access_token
        self.base_url = "https://api.github.com"
        self.headers = {
            "Authorization": f"Bearer {access_token}",
            "Accept": "application/vnd.github.v3+json"
        }
    
    async def get_user_info(self) -> User:
        """Get authenticated user information"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/user",
                headers=self.headers
            )
            response.raise_for_status()
            data = response.json()
            
            return User(
                id=str(data["id"]),
                username=data["login"],
                avatar_url=data["avatar_url"],
                email=data.get("email"),
                bio=data.get("bio"),
                location=data.get("location"),
                joined_date=data["created_at"]
            )
    
    async def get_user_repos(self, per_page: int = 100, include_forks: bool = True) -> list[Repository]:
        """Get user's repositories (including forks and org repos)"""
        all_repos = []
        page = 1
        
        async with httpx.AsyncClient() as client:
            while True:
                response = await client.get(
                    f"{self.base_url}/user/repos",
                    headers=self.headers,
                    params={
                        "per_page": per_page,
                        "page": page,
                        "affiliation": "owner,collaborator,organization_member",
                        "sort": "updated"
                    }
                )
                
                if response.status_code != 200:
                    break
                    
                repos_data = response.json()
                if not repos_data:
                    break
                
                for repo in repos_data:
                    # Include all repos if include_forks=True, otherwise filter forks
                    if include_forks or not repo.get("fork", False):
                        all_repos.append(Repository(
                            id=repo["id"],
                            name=repo["name"],
                            full_name=repo["full_name"],
                            description=repo.get("description"),
                            language=repo.get("language"),
                            stars=repo["stargazers_count"],
                            forks=repo["forks_count"],
                            open_issues=repo["open_issues_count"],
                            created_at=repo["created_at"],
                            updated_at=repo["updated_at"]
                        ))
                
                page += 1
                
                # Stop if we got less than per_page results (last page)
                if len(repos_data) < per_page:
                    break
            
            return all_repos
    
    async def get_user_commits(self, username: str, since: Optional[datetime] = None) -> list[Commit]:
        """Get user's commits across all repositories"""
        if since is None:
            since = datetime.now(timezone.utc) - timedelta(days=30)
        
        commits = []
        repos = await self.get_user_repos()
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            for repo in repos[:10]:  # Limit to 10 most recent repos to avoid rate limits
                try:
                    response = await client.get(
                        f"{self.base_url}/repos/{repo.full_name}/commits",
                        headers=self.headers,
                        params={
                            "author": username,
                            "since": since.isoformat(),
                            "per_page": 100
                        }
                    )
                    
                    if response.status_code == 200:
                        commits_data = response.json()
                        
                        for commit in commits_data:
                            # Get detailed commit info
                            detail_response = await client.get(
                                commit["url"],
                                headers=self.headers
                            )
                            
                            if detail_response.status_code == 200:
                                detail = detail_response.json()
                                stats = detail.get("stats", {})
                                
                                commits.append(Commit(
                                    sha=commit["sha"],
                                    message=commit["commit"]["message"],
                                    author=commit["commit"]["author"]["name"],
                                    date=commit["commit"]["author"]["date"],
                                    additions=stats.get("additions", 0),
                                    deletions=stats.get("deletions", 0),
                                    total_changes=stats.get("total", 0),
                                    repo_name=repo.name
                                ))
                except Exception as e:
                    print(f"Error fetching commits for {repo.name}: {e}")
                    continue
        
        return commits
    
    async def get_user_pull_requests(self, username: str) -> list[PullRequest]:
        """Get user's pull requests"""
        pull_requests = []
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Search for PRs by the user
            response = await client.get(
                f"{self.base_url}/search/issues",
                headers=self.headers,
                params={
                    "q": f"author:{username} type:pr",
                    "sort": "updated",
                    "order": "desc",
                    "per_page": 100
                }
            )
            
            if response.status_code == 200:
                prs_data = response.json()
                
                for pr in prs_data.get("items", []):
                    # Extract repo name from URL
                    repo_full_name = "/".join(pr["repository_url"].split("/")[-2:])
                    pr_number = pr["number"]
                    
                    # Get detailed PR info
                    try:
                        detail_response = await client.get(
                            f"{self.base_url}/repos/{repo_full_name}/pulls/{pr_number}",
                            headers=self.headers
                        )
                        
                        if detail_response.status_code == 200:
                            detail = detail_response.json()
                            
                            pull_requests.append(PullRequest(
                                id=pr["id"],
                                number=pr["number"],
                                title=pr["title"],
                                state=pr["state"],
                                created_at=pr["created_at"],
                                updated_at=pr["updated_at"],
                                closed_at=pr.get("closed_at"),
                                merged_at=detail.get("merged_at"),
                                repo_name=repo_full_name.split("/")[-1],
                                additions=detail.get("additions", 0),
                                deletions=detail.get("deletions", 0),
                                changed_files=detail.get("changed_files", 0)
                            ))
                    except Exception as e:
                        print(f"Error fetching PR details: {e}")
                        continue
        
        return pull_requests
    
    async def calculate_commit_stats(self, commits: list[Commit]) -> CommitStats:
        """Calculate commit statistics"""
        now = datetime.now(timezone.utc)
        week_ago = now - timedelta(days=7)
        
        weekly_commits = [
            c for c in commits 
            if datetime.fromisoformat(c.date.replace("Z", "+00:00")) >= week_ago
        ]
        
        total_additions = sum(c.additions for c in commits)
        total_deletions = sum(c.deletions for c in commits)
        total_files = len(set(c.repo_name for c in commits))
        
        days_with_commits = len(set(
            datetime.fromisoformat(c.date.replace("Z", "+00:00")).date() 
            for c in commits
        ))
        avg_commits = len(commits) / max(days_with_commits, 1)
        
        return CommitStats(
            total_commits=len(commits),
            weekly_commits=len(weekly_commits),
            lines_added=total_additions,
            lines_deleted=total_deletions,
            files_changed=total_files,
            average_commits_per_day=round(avg_commits, 1)
        )
    
    async def calculate_pr_stats(self, prs: list[PullRequest]) -> PRStats:
        """Calculate pull request statistics"""
        now = datetime.now(timezone.utc)
        week_ago = now - timedelta(days=7)
        
        open_prs = [pr for pr in prs if pr.state == "open"]
        merged_prs = [pr for pr in prs if pr.merged_at is not None]
        closed_prs = [pr for pr in prs if pr.state == "closed" and pr.merged_at is None]
        
        weekly_prs = [
            pr for pr in prs
            if datetime.fromisoformat(pr.created_at.replace("Z", "+00:00")) >= week_ago
        ]
        
        # Calculate average review time for merged PRs
        review_times = []
        for pr in merged_prs:
            if pr.merged_at and pr.created_at:
                created = datetime.fromisoformat(pr.created_at.replace("Z", "+00:00"))
                merged = datetime.fromisoformat(pr.merged_at.replace("Z", "+00:00"))
                review_times.append((merged - created).total_seconds())
        
        avg_review_time = "N/A"
        if review_times:
            avg_seconds = sum(review_times) / len(review_times)
            avg_hours = avg_seconds / 3600
            if avg_hours < 24:
                avg_review_time = f"{avg_hours:.1f}h"
            else:
                avg_review_time = f"{avg_hours / 24:.1f}d"
        
        return PRStats(
            total_prs=len(prs),
            open_prs=len(open_prs),
            merged_prs=len(merged_prs),
            closed_prs=len(closed_prs),
            average_review_time=avg_review_time,
            weekly_prs=len(weekly_prs)
        )
    
    async def get_contribution_stats(self, username: str) -> Optional[Dict[str, Any]]:
        """Get contribution statistics from GitHub GraphQL API"""
        query = """
        query($username: String!) {
          user(login: $username) {
            contributionsCollection {
              totalCommitContributions
              totalIssueContributions
              totalPullRequestContributions
              totalPullRequestReviewContributions
              totalRepositoryContributions
            }
            repositories(first: 1, ownerAffiliations: [OWNER, COLLABORATOR, ORGANIZATION_MEMBER]) {
              totalCount
            }
            followers {
              totalCount
            }
            following {
              totalCount
            }
          }
        }
        """
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    "https://api.github.com/graphql",
                    headers={
                        "Authorization": f"Bearer {self.access_token}",
                        "Accept": "application/vnd.github.v4+json"
                    },
                    json={"query": query, "variables": {"username": username}},
                    timeout=30.0
                )
                
                if response.status_code != 200:
                    logger.error(f"GraphQL API error: {response.status_code} - {response.text}")
                    return None
                
                data = response.json()
                
                if "errors" in data:
                    logger.error(f"GraphQL errors: {data['errors']}")
                    return None
                
                if "data" in data and data["data"]["user"]:
                    user_data = data["data"]["user"]
                    contributions = user_data["contributionsCollection"]
                    
                    return {
                        "total_commits": contributions["totalCommitContributions"],
                        "total_prs": contributions["totalPullRequestContributions"],
                        "total_issues": contributions["totalIssueContributions"],
                        "total_reviews": contributions["totalPullRequestReviewContributions"],
                        "total_repos": user_data["repositories"]["totalCount"],
                        "followers": user_data["followers"]["totalCount"],
                        "following": user_data["following"]["totalCount"]
                    }
            except Exception as e:
                logger.error(f"Error fetching contribution stats: {e}")
                return None
        
        return None
    
    async def get_total_stars(self, repos: list[Repository]) -> int:
        """Calculate total stars across ALL repos"""
        return sum(repo.stars for repo in repos)
    
    async def get_commit_activity(self, commits: list[Commit], days: int = 30) -> list[CommitActivity]:
        """Get commit activity data for charts"""
        activity_map = {}
        
        for commit in commits:
            date = datetime.fromisoformat(commit.date.replace("Z", "+00:00")).date()
            date_str = date.strftime("%b %d")
            
            if date_str not in activity_map:
                activity_map[date_str] = {
                    "commits": 0,
                    "additions": 0,
                    "deletions": 0
                }
            
            activity_map[date_str]["commits"] += 1
            activity_map[date_str]["additions"] += commit.additions
            activity_map[date_str]["deletions"] += commit.deletions
        
        # Convert to list and sort by date
        activity = [
            CommitActivity(
                date=date,
                commits=data["commits"],
                additions=data["additions"],
                deletions=data["deletions"]
            )
            for date, data in activity_map.items()
        ]
        
        return sorted(activity, key=lambda x: datetime.strptime(x.date, "%b %d"))
    
    async def get_dashboard_data(self, username: str) -> DashboardData:
        """Get complete dashboard data matching GitHub profile"""
        try:
            # Get user profile
            user = await self.get_user_info()
            
            # Get ALL repositories (including forks, org repos)
            all_repos = await self.get_user_repos(include_forks=True)
            
            # Get contribution stats from GraphQL (more accurate)
            contrib_stats = await self.get_contribution_stats(username)
            
            # Determine which stats to use
            if contrib_stats:
                logger.info(f"Using GraphQL contribution stats for {username}")
                total_commits = contrib_stats["total_commits"]
                total_prs = contrib_stats["total_prs"]
                total_repos = contrib_stats["total_repos"]
            else:
                logger.warning(f"GraphQL unavailable, using REST API fallback for {username}")
                # Fallback to REST API
                total_repos = len(all_repos)
                commits = await self.get_user_commits(username)
                total_commits = len(commits)
                prs = await self.get_user_pull_requests(username)
                total_prs = len(prs)
            
            # Calculate total stars across all repos
            total_stars = await self.get_total_stars(all_repos)
            
            # Get commits for activity chart
            commits = await self.get_user_commits(username)
            commit_stats = await self.calculate_commit_stats(commits)
            commit_activity = await self.get_commit_activity(commits)
            
            # Get PR data
            prs = await self.get_user_pull_requests(username)
            pr_stats = await self.calculate_pr_stats(prs)
            
            # Get most recent commits and PRs
            recent_commits = sorted(
                commits,
                key=lambda x: x.date,
                reverse=True
            )[:10]
            
            recent_prs = sorted(
                prs,
                key=lambda x: x.updated_at,
                reverse=True
            )[:10]
            
            # Update user object with accurate stats
            user_response = User(
                id=user.id,
                username=user.username,
                avatar_url=user.avatar_url,
                email=user.email,
                bio=user.bio,
                location=user.location,
                joined_date=user.joined_date,
                email_verified=user.email_verified,
                notifications=user.notifications
            )
            
            # Override commit stats with accurate totals
            commit_stats_response = CommitStats(
                total_commits=total_commits,  # From GraphQL
                weekly_commits=commit_stats.weekly_commits,
                lines_added=commit_stats.lines_added,
                lines_deleted=commit_stats.lines_deleted,
                files_changed=commit_stats.files_changed,
                average_commits_per_day=commit_stats.average_commits_per_day
            )
            
            # Override PR stats with accurate totals
            pr_stats_response = PRStats(
                total_prs=total_prs,  # From GraphQL
                open_prs=pr_stats.open_prs,
                merged_prs=pr_stats.merged_prs,
                closed_prs=pr_stats.closed_prs,
                average_review_time=pr_stats.average_review_time,
                weekly_prs=pr_stats.weekly_prs
            )
            
            return DashboardData(
                user=user_response,
                commit_stats=commit_stats_response,
                pr_stats=pr_stats_response,
                commit_activity=commit_activity,
                recent_commits=recent_commits,
                recent_prs=recent_prs,
                repositories=all_repos[:20]  # Return top 20 most recently updated
            )
            
        except Exception as e:
            logger.error(f"Error fetching dashboard data: {e}", exc_info=True)
            raise
