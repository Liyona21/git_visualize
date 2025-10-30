// Notification Preferences
export interface NotificationPreferences {
  weekly_summaries: boolean;
  ai_insights: boolean;
  pr_updates: boolean;
  commit_milestones: boolean;
}

// User Interface
export interface User {
  id: string;
  username: string;
  email: string;
  github_username: string;
  avatar_url: string;
  created_at: string;
  email_verified: boolean;
  notification_preferences: NotificationPreferences;
}

// Auth Context
export interface AuthContextType {
  user: User | null;
  token: string | null;
  login: (token: string) => void;
  logout: () => void;
  loading: boolean;
  refreshUser: () => Promise<void>;
}

// Commit Interface
export interface Commit {
  sha: string;
  message: string;
  date: string;
  repo: string;
  url: string;
  additions: number;
  deletions: number;
}

// Pull Request Interface
export interface PullRequest {
  id: number;
  number: number;
  title: string;
  state: string;
  created_at: string;
  updated_at: string;
  repo: string;
  url: string;
}

// Repository Interface
export interface Repository {
  id: number;
  name: string;
  description: string;
  stars: number;
  forks: number;
  language: string;
  url: string;
}

// Stats Interface
export interface Stats {
  total_commits: number;
  total_prs: number;
  total_repos: number;
  total_stars: number;
  languages: Record<string, number>;
  commit_streak: number;
}

// Dashboard Data
export interface DashboardData {
  user: User;
  recent_commits: Commit[];
  recent_prs: PullRequest[];
  stats: Stats;
}

// AI Insight Interface
export interface AIInsight {
  id: string;
  type: 'suggestion' | 'achievement' | 'improvement' | 'success' | 'tip' | 'info' | 'warning';
  title: string;
  description?: string;
  message?: string;
  timestamp: string;
  date?: string;
  category?: string;
}

// Weekly Summary Interface
export interface WeeklySummary {
  weekStart: string;
  weekEnd: string;
  highlights: string[];
  concerns: string[];
  recommendations: string[];
  commitCount: number;
  prCount: number;
  focusAreas: string[];
}

// API Request/Response Types
export interface ProfileUpdateRequest {
  username?: string;
  email?: string;
}

export interface NotificationUpdateRequest {
  notification_preferences: NotificationPreferences;
}

export interface EmailConfirmationResponse {
  success: boolean;
  message: string;
}

export interface TestNotificationRequest {
  notification_type: 'ai_insights' | 'pr_updates' | 'commit_milestones';
}

// Commit Activity (for charts)
export interface CommitActivity {
  date: string;
  commits: number;
  additions: number;
  deletions: number;
}
