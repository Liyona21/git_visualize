import type {
  User,
  DashboardData,
  Commit,
  PullRequest,
  Repository,
  Stats,
  ProfileUpdateRequest,
  NotificationUpdateRequest,
  EmailConfirmationResponse,
  TestNotificationRequest,
} from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Helper function to get auth token
const getAuthToken = (): string | null => {
  return localStorage.getItem('access_token');
};

// Helper function for API calls with authentication
async function apiCall<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const token = getAuthToken();

  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
  };

  // Add Bearer token if available
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  // Merge with provided headers
  if (options?.headers) {
    Object.assign(headers, options.headers);
  }

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    if (response.status === 401) {
      // Unauthorized - clear token and redirect to login
      localStorage.removeItem('access_token');
      localStorage.removeItem('user');
      window.location.href = '/';
    }
    const error = await response.json().catch(() => ({ detail: 'An error occurred' }));
    throw new Error(error.detail || `API call failed: ${response.statusText}`);
  }

  return response.json();
}

// ========== AUTH API ==========
export const authAPI = {
  // Exchange GitHub OAuth code for access token
  exchangeCodeForToken: async (code: string) => {
    return apiCall<{ access_token: string; token_type: string; user: User }>(
      `/auth/github/callback?code=${code}`,
      { method: 'POST' }
    );
  },

  // Get current authenticated user
  getCurrentUser: async () => {
    return apiCall<User>('/auth/me');
  },
};

// ========== DASHBOARD API ==========
export const dashboardAPI = {
  getDashboardData: async () => {
    return apiCall<DashboardData>('/api/dashboard');
  },

  getCommits: async () => {
    return apiCall<Commit[]>('/api/commits');
  },

  getPullRequests: async () => {
    return apiCall<PullRequest[]>('/api/pull-requests');
  },

  getRepositories: async () => {
    return apiCall<Repository[]>('/api/repositories');
  },
};

// ========== STATS API ==========
export const statsAPI = {
  getCommitStats: async () => {
    return apiCall<Stats>('/api/stats/commits');
  },

  getPRStats: async () => {
    return apiCall<Stats>('/api/stats/pull-requests');
  },
};

// ========== USER PROFILE & SETTINGS API ==========
export const userAPI = {
  // Update user profile (username, email)
  updateProfile: async (data: ProfileUpdateRequest) => {
    return apiCall<User>('/api/user/profile', {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  },

  // Update notification preferences
  updateNotifications: async (data: NotificationUpdateRequest) => {
    return apiCall<User>('/api/user/notifications', {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  },

  // Send email confirmation
  sendConfirmationEmail: async () => {
    return apiCall<{ message: string }>('/api/user/send-confirmation', {
      method: 'POST',
    });
  },

  // Confirm email with token
  confirmEmail: async (token: string) => {
    return apiCall<EmailConfirmationResponse>(`/api/user/confirm-email?token=${token}`, {
      method: 'GET',
    });
  },
};

// ========== NOTIFICATION TESTING API (Development) ==========
export const notificationAPI = {
  // Test weekly summary email
  testWeeklySummary: async () => {
    return apiCall<{ message: string }>('/api/notifications/test-weekly-summary', {
      method: 'POST',
    });
  },

  // Test custom notification email
  testCustomNotification: async (data: TestNotificationRequest) => {
    return apiCall<{ message: string }>('/api/notifications/test-custom', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },
};

// ========== ANALYTICS API ==========
export const analyticsAPI = {
  // Get all analytics data
  getAllAnalytics: async (days: number = 90) => {
    return apiCall<any>(`/api/analytics/all?days=${days}`);
  },

  // Get time-based metrics
  getTimeMetrics: async (days: number = 90) => {
    return apiCall<any>(`/api/analytics/time-metrics?days=${days}`);
  },

  // Get code quality metrics
  getCodeQuality: async (days: number = 90) => {
    return apiCall<any>(`/api/analytics/code-quality?days=${days}`);
  },

  // Get collaboration metrics
  getCollaboration: async (days: number = 90) => {
    return apiCall<any>(`/api/analytics/collaboration?days=${days}`);
  },

  // Get repository insights
  getRepositoryInsights: async (days: number = 90) => {
    return apiCall<any>(`/api/analytics/repository-insights?days=${days}`);
  },

  // Get comparative analytics
  getComparative: async () => {
    return apiCall<any>('/api/analytics/comparative');
  },

  // Get advanced visualizations
  getVisualizations: async (days: number = 90) => {
    return apiCall<any>(`/api/analytics/visualizations?days=${days}`);
  },
};

// ========== EXPORT API ==========
export const exportAPI = {
  // Generate export (CSV/PDF)
  generateExport: async (data: {
    format: 'csv' | 'pdf';
    date_range_start: string;
    date_range_end: string;
    include_charts?: boolean;
    sections: string[];
  }) => {
    return apiCall<any>('/api/exports/generate', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },

  // Create shareable link
  createShareLink: async (days: number = 90, expiryHours: number = 24) => {
    return apiCall<any>(`/api/exports/share?days=${days}&expiry_hours=${expiryHours}`, {
      method: 'POST',
    });
  },

  // Get shared analytics (no auth required)
  getSharedAnalytics: async (linkId: string) => {
    return apiCall<any>(`/api/exports/shared/${linkId}`);
  },
};

// ========== GEMINI AI API ==========
export const geminiAPI = {
  // Generate AI insights for dashboard
  generateDashboardInsights: async (sendEmail: boolean = true) => {
    return apiCall<{
      id: string;
      username: string;
      insight_type: string;
      ai_response: string;
      created_at: string;
      email_sent: boolean;
    }>(`/api/gemini/dashboard/generate?send_email=${sendEmail}`, {
      method: 'POST',
    });
  },

  // Generate AI insights for commits
  generateCommitsInsights: async (sendEmail: boolean = true) => {
    return apiCall<{
      id: string;
      username: string;
      insight_type: string;
      ai_response: string;
      created_at: string;
      email_sent: boolean;
    }>(`/api/gemini/commits/generate?send_email=${sendEmail}`, {
      method: 'POST',
    });
  },

  // Generate AI insights for pull requests
  generatePRsInsights: async (sendEmail: boolean = true) => {
    return apiCall<{
      id: string;
      username: string;
      insight_type: string;
      ai_response: string;
      created_at: string;
      email_sent: boolean;
    }>(`/api/gemini/pull-requests/generate?send_email=${sendEmail}`, {
      method: 'POST',
    });
  },

  // Generate AI insights for analytics
  generateAnalyticsInsights: async (sendEmail: boolean = true) => {
    return apiCall<{
      id: string;
      username: string;
      insight_type: string;
      ai_response: string;
      created_at: string;
      email_sent: boolean;
    }>(`/api/gemini/analytics/generate?send_email=${sendEmail}`, {
      method: 'POST',
    });
  },

  // Get dashboard insights history
  getDashboardInsights: async (limit: number = 10) => {
    return apiCall<{
      insights: Array<{
        id: string;
        username: string;
        insight_type: string;
        ai_response: string;
        created_at: string;
        email_sent: boolean;
      }>;
      count: number;
    }>(`/api/gemini/dashboard/insights?limit=${limit}`);
  },

  // Get commits insights history
  getCommitsInsights: async (limit: number = 10) => {
    return apiCall<{
      insights: Array<{
        id: string;
        username: string;
        insight_type: string;
        ai_response: string;
        created_at: string;
        email_sent: boolean;
      }>;
      count: number;
    }>(`/api/gemini/commits/insights?limit=${limit}`);
  },

  // Get PRs insights history
  getPRsInsights: async (limit: number = 10) => {
    return apiCall<{
      insights: Array<{
        id: string;
        username: string;
        insight_type: string;
        ai_response: string;
        created_at: string;
        email_sent: boolean;
      }>;
      count: number;
    }>(`/api/gemini/pull-requests/insights?limit=${limit}`);
  },

  // Get analytics insights history
  getAnalyticsInsights: async (limit: number = 10) => {
    return apiCall<{
      insights: Array<{
        id: string;
        username: string;
        insight_type: string;
        ai_response: string;
        created_at: string;
        email_sent: boolean;
      }>;
      count: number;
    }>(`/api/gemini/analytics/insights?limit=${limit}`);
  },

  // Get all insights overview
  getInsightsOverview: async () => {
    return apiCall<{
      username: string;
      dashboard_insights: any;
      commits_insights: any;
      prs_insights: any;
      analytics_insights: any;
      total_insights: number;
    }>('/api/gemini/insights/overview');
  },
};


export { API_BASE_URL };
