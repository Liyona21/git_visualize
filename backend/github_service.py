from datetime import datetime, timedelta
from typing import Optional
import httpx
from backend.app.models import (
    User, CommitStats, PRStats, CommitActivity, 
    Repository, Commit, PullRequest, DashboardData
)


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
    
    async def get_user_repos(self, per_page: int = 100) -> list[Repository]:
        """Get user's repositories"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/user/repos",
                headers=self.headers,
                params={"per_page": per_page, "sort": "updated"}
            )
            response.raise_for_status()
            repos_data = response.json()
            
            repositories = []
            for repo in repos_data:
                repositories.append(Repository(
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
            
            return repositories
    
    async def get_user_commits(self, username: str, since: Optional[datetime] = None) -> list[Commit]:
        """Get user's commits across all repositories"""
        if since is None:
            since = datetime.now() - timedelta(days=30)
        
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
        now = datetime.now()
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
        now = datetime.now()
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
        """Get complete dashboard data"""
        user = await self.get_user_info()
        repos = await self.get_user_repos()
        commits = await self.get_user_commits(username)
        prs = await self.get_user_pull_requests(username)
        
        commit_stats = await self.calculate_commit_stats(commits)
        pr_stats = await self.calculate_pr_stats(prs)
        commit_activity = await self.get_commit_activity(commits)
        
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
        
        return DashboardData(
            user=user,
            commit_stats=commit_stats,
            pr_stats=pr_stats,
            commit_activity=commit_activity,
            recent_commits=recent_commits,
            recent_prs=recent_prs,
            repositories=repos[:10]
        )
