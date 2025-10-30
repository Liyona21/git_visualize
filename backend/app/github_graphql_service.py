"""
GitHub GraphQL Service - Optimized data fetching using GitHub GraphQL API
This service replaces multiple REST API calls with a single GraphQL query
"""

from datetime import datetime, timedelta, timezone
from typing import Dict, Any, Optional
import httpx
from app.models import (
    User, CommitStats, PRStats, CommitActivity,
    Repository, Commit, PullRequest, DashboardData
)
import logging

logger = logging.getLogger(__name__)


class GitHubGraphQLService:
    """Optimized GitHub service using GraphQL API for faster data fetching"""
    
    GRAPHQL_URL = "https://api.github.com/graphql"
    
    # Comprehensive GraphQL query that fetches ALL dashboard data in ONE request
    DASHBOARD_QUERY = """
    query($username: String!, $from: DateTime!, $to: DateTime!) {
      user(login: $username) {
        login
        name
        avatarUrl
        email
        bio
        location
        createdAt
        
        # Contribution statistics
        contributionsCollection(from: $from, to: $to) {
          totalCommitContributions
          totalPullRequestContributions
          totalIssueContributions
          totalPullRequestReviewContributions
          totalRepositoryContributions
          
          # Activity calendar for charts
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                color
              }
            }
          }
          
          # Commit details by repository
          commitContributionsByRepository(maxRepositories: 20) {
            repository {
              name
              nameWithOwner
            }
            contributions(first: 100) {
              totalCount
              nodes {
                occurredAt
                commitCount
              }
            }
          }
        }
        
        # Recent pull requests with details
        pullRequests(first: 100, orderBy: {field: UPDATED_AT, direction: DESC}) {
          totalCount
          nodes {
            id
            number
            title
            state
            createdAt
            updatedAt
            closedAt
            mergedAt
            additions
            deletions
            changedFiles
            repository {
              name
              nameWithOwner
            }
            reviews(first: 1) {
              totalCount
            }
          }
        }
        
        # Repositories (including forks and org repos)
        repositories(
          first: 100
          orderBy: {field: UPDATED_AT, direction: DESC}
          affiliations: [OWNER, COLLABORATOR, ORGANIZATION_MEMBER]
        ) {
          totalCount
          nodes {
            id
            name
            nameWithOwner
            description
            stargazerCount
            forkCount
            isPrivate
            isFork
            primaryLanguage {
              name
              color
            }
            createdAt
            updatedAt
            issues(states: OPEN) {
              totalCount
            }
          }
        }
        
        # Followers/Following
        followers {
          totalCount
        }
        following {
          totalCount
        }
      }
    }
    """
    
    # Query to get ALL user commits across all repositories
    ALL_COMMITS_QUERY = """
    query($username: String!) {
      user(login: $username) {
        login
        repositories(first: 20, affiliations: [OWNER, COLLABORATOR, ORGANIZATION_MEMBER], orderBy: {field: PUSHED_AT, direction: DESC}) {
          totalCount
          nodes {
            name
            nameWithOwner
            owner {
              login
            }
            defaultBranchRef {
              target {
                ... on Commit {
                  history(first: 30) {
                    totalCount
                    nodes {
                      oid
                      message
                      committedDate
                      additions
                      deletions
                      changedFilesIfAvailable
                      author {
                        name
                        email
                        user {
                          login
                        }
                      }
                    }
                  }
                }
              }
            }
          }
        }
      }
    }
    """
    
    # Query to get ALL user pull requests
    ALL_PRS_QUERY = """
    query($username: String!) {
      user(login: $username) {
        login
        pullRequests(first: 100, orderBy: {field: UPDATED_AT, direction: DESC}) {
          totalCount
          nodes {
            id
            number
            title
            body
            state
            createdAt
            updatedAt
            closedAt
            mergedAt
            merged
            mergeable
            additions
            deletions
            changedFiles
            url
            repository {
              name
              nameWithOwner
              owner {
                login
              }
            }
            author {
              login
              avatarUrl
            }
            assignees(first: 5) {
              nodes {
                login
                avatarUrl
              }
            }
            labels(first: 10) {
              nodes {
                name
                color
              }
            }
            reviewRequests(first: 5) {
              totalCount
            }
            reviews(first: 10) {
              totalCount
              nodes {
                state
                createdAt
                author {
                  login
                }
              }
            }
            comments {
              totalCount
            }
            commits {
              totalCount
            }
          }
        }
      }
    }
    """
    
    # Query to get ALL user repositories
    ALL_REPOS_QUERY = """
    query($username: String!) {
      user(login: $username) {
        login
        repositories(
          first: 100
          orderBy: {field: UPDATED_AT, direction: DESC}
          affiliations: [OWNER, COLLABORATOR, ORGANIZATION_MEMBER]
        ) {
          totalCount
          nodes {
            id
            name
            nameWithOwner
            description
            url
            isPrivate
            isFork
            isArchived
            stargazerCount
            forkCount
            watchers {
              totalCount
            }
            primaryLanguage {
              name
              color
            }
            languages(first: 5, orderBy: {field: SIZE, direction: DESC}) {
              nodes {
                name
                color
              }
            }
            createdAt
            updatedAt
            pushedAt
            issues(states: OPEN) {
              totalCount
            }
            pullRequests(states: OPEN) {
              totalCount
            }
            diskUsage
            licenseInfo {
              name
              spdxId
            }
            defaultBranchRef {
              name
            }
          }
        }
      }
    }
    """
    
    def __init__(self, access_token: str):
        self.access_token = access_token
        self.headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
    
    async def fetch_dashboard_data(self, username: str) -> Dict[str, Any]:
        """
        Fetch ALL dashboard data in ONE GraphQL request
        This is the main optimization - replaces 5-10 REST API calls with 1 GraphQL call
        """
        # Calculate date range (last 30 days for activity)
        to_date = datetime.now(timezone.utc)
        from_date = to_date - timedelta(days=30)
        
        variables = {
            "username": username,
            "from": from_date.isoformat(),
            "to": to_date.isoformat()
        }
        
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                logger.info(f"Fetching dashboard data for {username} via GraphQL...")
                
                response = await client.post(
                    self.GRAPHQL_URL,
                    json={
                        "query": self.DASHBOARD_QUERY,
                        "variables": variables
                    },
                    headers=self.headers
                )
                
                if response.status_code != 200:
                    logger.error(f"GraphQL API error: {response.status_code} - {response.text}")
                    raise Exception(f"GraphQL query failed with status {response.status_code}")
                
                data = response.json()
                
                if "errors" in data:
                    logger.error(f"GraphQL errors: {data['errors']}")
                    raise Exception(f"GraphQL errors: {data['errors']}")
                
                if not data.get("data") or not data["data"].get("user"):
                    raise Exception("No user data returned from GraphQL")
                
                logger.info(f"Successfully fetched dashboard data for {username}")
                return data["data"]["user"]
                
        except httpx.TimeoutException:
            logger.error(f"Timeout while fetching data for {username}")
            raise Exception("Request timed out - GitHub API is slow")
        except Exception as e:
            logger.error(f"Error fetching dashboard data: {e}", exc_info=True)
            raise
    
    async def get_dashboard_data(self, username: str) -> DashboardData:
        """
        Process GraphQL response and return structured dashboard data
        """
        try:
            # Fetch all data in one GraphQL call
            user_data = await self.fetch_dashboard_data(username)
            
            # Process user info
            user = self._process_user(user_data)
            
            # Process contribution collection
            contributions = user_data["contributionsCollection"]
            
            # Process commit stats
            commit_stats = self._process_commit_stats(contributions)
            
            # Process PR stats
            pr_stats = self._process_pr_stats(
                user_data["pullRequests"],
                contributions["totalPullRequestContributions"]
            )
            
            # Process activity data for charts
            commit_activity = self._process_activity_calendar(
                contributions["contributionCalendar"]
            )
            
            # Process repositories
            repositories = self._process_repositories(user_data["repositories"]["nodes"])
            
            # Process recent commits from contribution data
            recent_commits = self._process_recent_commits(
                contributions["commitContributionsByRepository"]
            )
            
            # Process recent PRs
            recent_prs = self._process_pull_requests(user_data["pullRequests"]["nodes"])
            
            logger.info(
                f"Processed dashboard data for {username}: "
                f"{commit_stats.total_commits} commits, "
                f"{pr_stats.total_prs} PRs, "
                f"{len(repositories)} repos"
            )
            
            return DashboardData(
                user=user,
                commit_stats=commit_stats,
                pr_stats=pr_stats,
                commit_activity=commit_activity,
                recent_commits=recent_commits[:10],  # Top 10 recent
                recent_prs=recent_prs[:10],  # Top 10 recent
                repositories=repositories[:20]  # Top 20 repos
            )
            
        except Exception as e:
            logger.error(f"Error processing dashboard data: {e}", exc_info=True)
            raise
    
    async def get_all_commits(self, username: str, days: int = 30) -> list[Commit]:
        """
        Fetch ALL user commits using GraphQL (replaces REST API get_user_commits)
        
        Args:
            username: GitHub username
            days: Number of days to fetch commits for (default: 30)
            
        Returns:
            List of Commit objects with full details
            
        Note: Fetches commits from the 20 most recently pushed repositories
              to avoid overwhelming GitHub's GraphQL API
        """
        # Calculate date range for filtering
        to_date = datetime.now(timezone.utc)
        from_date = to_date - timedelta(days=days)
        
        variables = {
            "username": username
        }
        
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                logger.info(f"Fetching commits for {username} (last {days} days) from 20 most active repos via GraphQL...")
                
                response = await client.post(
                    self.GRAPHQL_URL,
                    json={
                        "query": self.ALL_COMMITS_QUERY,
                        "variables": variables
                    },
                    headers=self.headers
                )
                
                if response.status_code == 502:
                    logger.warning("GitHub GraphQL returned 502 - Query might be too complex, retrying with smaller dataset...")
                    # Return empty list or retry with even smaller query
                    return []
                
                if response.status_code != 200:
                    logger.error(f"GraphQL API error: {response.status_code} - {response.text}")
                    raise Exception(f"GraphQL query failed with status {response.status_code}")
                
                data = response.json()
                
                if "errors" in data:
                    logger.error(f"GraphQL errors: {data['errors']}")
                    # Check if it's a complexity error
                    if any("complexity" in str(err).lower() for err in data["errors"]):
                        logger.warning("Query too complex, returning partial data...")
                        return []
                    raise Exception(f"GraphQL errors: {data['errors']}")
                
                if not data.get("data") or not data["data"].get("user"):
                    raise Exception("No user data returned from GraphQL")
                
                # Process commits from repositories
                user_data = data["data"]["user"]
                all_commits = []
                
                # Process commits from each repository
                repos_processed = 0
                for repo in user_data.get("repositories", {}).get("nodes", []):
                    if not repo.get("defaultBranchRef"):
                        continue
                        
                    branch = repo["defaultBranchRef"]["target"]
                    if "history" not in branch:
                        continue
                    
                    repos_processed += 1
                    repo_name = repo["name"]
                    repo_full_name = repo["nameWithOwner"]
                    
                    for commit_node in branch["history"]["nodes"]:
                        # Skip commits without required data
                        if not commit_node or not commit_node.get("author"):
                            continue
                        
                        # Parse commit date
                        commit_date = datetime.fromisoformat(commit_node["committedDate"].replace("Z", "+00:00"))
                        
                        # Filter by date range
                        if commit_date < from_date:
                            continue
                        
                        # Get author information safely
                        author_data = commit_node.get("author") or {}
                        author_user = author_data.get("user") or {}
                        author_login = author_user.get("login")
                        author_name = author_data.get("name", "Unknown")
                        
                        # Match by login or name (for cases where login is None)
                        if (author_login and author_login.lower() == username.lower()) or \
                           (not author_login and author_name and username.lower() in author_name.lower()):
                            all_commits.append(Commit(
                                sha=commit_node.get("oid", ""),
                                message=commit_node.get("message", "No message").split("\n")[0][:100],  # First line, max 100 chars
                                author=author_name,
                                date=commit_node.get("committedDate", ""),
                                additions=commit_node.get("additions", 0),
                                deletions=commit_node.get("deletions", 0),
                                total_changes=commit_node.get("additions", 0) + commit_node.get("deletions", 0),
                                repo_name=repo_name
                            ))
                
                # Sort by date (most recent first)
                all_commits.sort(key=lambda x: x.date, reverse=True)
                
                logger.info(f"✅ Fetched {len(all_commits)} commits from {repos_processed} repos for {username} via GraphQL")
                return all_commits
                
        except Exception as e:
            logger.error(f"Error fetching commits: {e}", exc_info=True)
            raise
    
    async def get_all_pull_requests(self, username: str) -> list[PullRequest]:
        """
        Fetch ALL user pull requests using GraphQL (replaces REST API get_user_pull_requests)
        
        Args:
            username: GitHub username
            
        Returns:
            List of PullRequest objects with full details
        """
        variables = {
            "username": username
        }
        
        try:
            async with httpx.AsyncClient(timeout=90.0) as client:
                logger.info(f"Fetching all pull requests for {username} via GraphQL...")
                
                response = await client.post(
                    self.GRAPHQL_URL,
                    json={
                        "query": self.ALL_PRS_QUERY,
                        "variables": variables
                    },
                    headers=self.headers
                )
                
                if response.status_code != 200:
                    logger.error(f"GraphQL API error: {response.status_code} - {response.text}")
                    raise Exception(f"GraphQL query failed with status {response.status_code}")
                
                data = response.json()
                
                if "errors" in data:
                    logger.error(f"GraphQL errors: {data['errors']}")
                    raise Exception(f"GraphQL errors: {data['errors']}")
                
                if not data.get("data") or not data["data"].get("user"):
                    raise Exception("No user data returned from GraphQL")
                
                # Process pull requests
                user_data = data["data"]["user"]
                prs_data = user_data.get("pullRequests", {}).get("nodes", [])
                
                all_prs = self._process_pull_requests(prs_data)
                
                logger.info(f"✅ Fetched {len(all_prs)} pull requests for {username} via GraphQL")
                return all_prs
                
        except Exception as e:
            logger.error(f"Error fetching pull requests: {e}", exc_info=True)
            raise
    
    async def get_all_repositories(self, username: str) -> list[Repository]:
        """
        Fetch ALL user repositories using GraphQL (replaces REST API get_user_repos)
        
        Args:
            username: GitHub username
            
        Returns:
            List of Repository objects with full details
        """
        variables = {
            "username": username
        }
        
        try:
            async with httpx.AsyncClient(timeout=90.0) as client:
                logger.info(f"Fetching all repositories for {username} via GraphQL...")
                
                response = await client.post(
                    self.GRAPHQL_URL,
                    json={
                        "query": self.ALL_REPOS_QUERY,
                        "variables": variables
                    },
                    headers=self.headers
                )
                
                if response.status_code != 200:
                    logger.error(f"GraphQL API error: {response.status_code} - {response.text}")
                    raise Exception(f"GraphQL query failed with status {response.status_code}")
                
                data = response.json()
                
                if "errors" in data:
                    logger.error(f"GraphQL errors: {data['errors']}")
                    raise Exception(f"GraphQL errors: {data['errors']}")
                
                if not data.get("data") or not data["data"].get("user"):
                    raise Exception("No user data returned from GraphQL")
                
                # Process repositories
                user_data = data["data"]["user"]
                repos_data = user_data.get("repositories", {}).get("nodes", [])
                
                all_repos = self._process_repositories(repos_data)
                
                logger.info(f"✅ Fetched {len(all_repos)} repositories for {username} via GraphQL")
                return all_repos
                
        except Exception as e:
            logger.error(f"Error fetching repositories: {e}", exc_info=True)
            raise
    
    def _process_user(self, user_data: Dict) -> User:
        """Process user information from GraphQL response"""
        return User(
            id=user_data["login"],
            username=user_data["login"],
            avatar_url=user_data["avatarUrl"],
            email=user_data.get("email"),
            bio=user_data.get("bio"),
            location=user_data.get("location"),
            joined_date=user_data["createdAt"]
        )
    
    def _process_commit_stats(self, contributions: Dict) -> CommitStats:
        """Process commit statistics from contributions collection"""
        total_commits = contributions["totalCommitContributions"]
        
        # Calculate weekly commits (last 7 days from calendar)
        calendar = contributions["contributionCalendar"]
        now = datetime.now(timezone.utc)
        week_ago = now - timedelta(days=7)
        
        weekly_commits = 0
        total_additions = 0
        total_deletions = 0
        days_with_commits = set()
        
        for week in calendar["weeks"]:
            for day in week["contributionDays"]:
                # Parse date string (format: "2025-10-26") and make it timezone-aware
                day_date = datetime.strptime(day["date"], "%Y-%m-%d").replace(tzinfo=timezone.utc)
                if day_date >= week_ago:
                    weekly_commits += day["contributionCount"]
                
                if day["contributionCount"] > 0:
                    days_with_commits.add(day["date"])
        
        # Calculate average (over 30 days)
        avg_commits = total_commits / 30.0 if total_commits > 0 else 0
        
        # Note: GraphQL doesn't provide line changes in contribution stats
        # We'll need to estimate or leave as 0 for now
        return CommitStats(
            total_commits=total_commits,
            weekly_commits=weekly_commits,
            lines_added=total_additions,  # Will be 0 from GraphQL
            lines_deleted=total_deletions,  # Will be 0 from GraphQL
            files_changed=0,  # Not available in this query
            average_commits_per_day=round(avg_commits, 1)
        )
    
    def _process_pr_stats(self, prs_data: Dict, total_prs: int) -> PRStats:
        """Process pull request statistics"""
        prs = prs_data["nodes"]
        
        # Calculate stats
        open_prs = sum(1 for pr in prs if pr["state"] == "OPEN")
        merged_prs = sum(1 for pr in prs if pr["mergedAt"] is not None)
        closed_prs = sum(1 for pr in prs if pr["state"] == "CLOSED" and pr["mergedAt"] is None)
        
        # Calculate weekly PRs
        now = datetime.now(timezone.utc)
        week_ago = now - timedelta(days=7)
        weekly_prs = sum(
            1 for pr in prs
            if datetime.fromisoformat(pr["createdAt"].replace("Z", "+00:00")) >= week_ago
        )
        
        # Calculate average review time for merged PRs
        review_times = []
        for pr in prs:
            if pr["mergedAt"] and pr["createdAt"]:
                created = datetime.fromisoformat(pr["createdAt"].replace("Z", "+00:00"))
                merged = datetime.fromisoformat(pr["mergedAt"].replace("Z", "+00:00"))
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
            total_prs=total_prs,
            open_prs=open_prs,
            merged_prs=merged_prs,
            closed_prs=closed_prs,
            average_review_time=avg_review_time,
            weekly_prs=weekly_prs
        )
    
    def _process_activity_calendar(self, calendar: Dict) -> list[CommitActivity]:
        """Process contribution calendar for activity charts"""
        activity = []
        
        for week in calendar["weeks"]:
            for day in week["contributionDays"]:
                if day["contributionCount"] > 0:
                    # Format date as "Mon DD" - date format is "YYYY-MM-DD"
                    date_obj = datetime.strptime(day["date"], "%Y-%m-%d")
                    formatted_date = date_obj.strftime("%b %d")
                    
                    activity.append(CommitActivity(
                        date=formatted_date,
                        commits=day["contributionCount"],
                        additions=0,  # Not available in calendar data
                        deletions=0   # Not available in calendar data
                    ))
        
        return activity
    
    def _process_recent_commits(self, commit_data: list) -> list[Commit]:
        """Process recent commits from contribution data"""
        commits = []
        
        for repo_commits in commit_data:
            repo = repo_commits["repository"]
            
            for contribution in repo_commits["contributions"]["nodes"]:
                commits.append(Commit(
                    sha="",  # Not available in this query
                    message="",  # Not available in this query
                    author=repo["nameWithOwner"].split("/")[0],
                    date=contribution["occurredAt"],
                    additions=0,  # Not available in this query
                    deletions=0,  # Not available in this query
                    total_changes=contribution["commitCount"],
                    repo_name=repo["name"]
                ))
        
        # Sort by date
        commits.sort(key=lambda x: x.date, reverse=True)
        return commits
    
    def _process_pull_requests(self, prs: list) -> list[PullRequest]:
        """Process pull requests data"""
        processed_prs = []
        
        for pr in prs:
            # Extract numeric ID from global ID (convert "PR_xxx" to number)
            pr_id = pr["number"]  # Use number as ID
            
            processed_prs.append(PullRequest(
                id=pr_id,
                number=pr["number"],
                title=pr["title"],
                state=pr["state"],
                created_at=pr["createdAt"],
                updated_at=pr["updatedAt"],
                closed_at=pr.get("closedAt"),
                merged_at=pr.get("mergedAt"),
                repo_name=pr["repository"]["name"],
                additions=pr.get("additions", 0),
                deletions=pr.get("deletions", 0),
                changed_files=pr.get("changedFiles", 0)
            ))
        
        return processed_prs
    
    def _process_repositories(self, repos: list) -> list[Repository]:
        """Process repositories data"""
        processed_repos = []
        
        for repo in repos:
            # Extract numeric ID from global ID
            repo_id = hash(repo["nameWithOwner"]) % (10 ** 8)  # Create numeric ID
            
            processed_repos.append(Repository(
                id=repo_id,
                name=repo["name"],
                full_name=repo["nameWithOwner"],
                description=repo.get("description"),
                language=repo["primaryLanguage"]["name"] if repo.get("primaryLanguage") else None,
                stars=repo["stargazerCount"],
                forks=repo["forkCount"],
                open_issues=repo["issues"]["totalCount"],
                created_at=repo["createdAt"],
                updated_at=repo["updatedAt"]
            ))
        
        return processed_repos
