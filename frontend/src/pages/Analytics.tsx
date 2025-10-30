import { useState, useEffect } from 'react';
import DashboardLayout from '../components/DashboardLayout';
import { 
  TrendingUp, BarChart3, Activity, PieChart, Clock, Code2, 
  GitPullRequest, Star, Users, Calendar, Download, Share2,
  Loader2, AlertCircle, RefreshCw, Filter
} from 'lucide-react';
import { analyticsAPI, exportAPI } from '../services/api';
import {
  LineChart, Line, BarChart, Bar, PieChart as RePieChart, Pie, Cell,
  RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, Area, AreaChart
} from 'recharts';

const Analytics = () => {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [analyticsData, setAnalyticsData] = useState<any>(null);
  const [days, setDays] = useState(90);
  const [activeTab, setActiveTab] = useState<'overview' | 'time' | 'quality' | 'collaboration' | 'repos'>('overview');
  const [exporting, setExporting] = useState(false);

  useEffect(() => {
    fetchAnalytics();
  }, [days]);

  const fetchAnalytics = async () => {
    try {
      setLoading(true);
      setError(null);
      console.log('📊 Fetching analytics data...');
      
      const data = await analyticsAPI.getAllAnalytics(days);
      console.log('✅ Analytics data received:', data);
      
      setAnalyticsData(data);
    } catch (err: any) {
      console.error('❌ Failed to fetch analytics:', err);
      setError(err.message || 'Failed to load analytics data');
    } finally {
      setLoading(false);
    }
  };

  const handleExport = async (format: 'csv' | 'pdf') => {
    try {
      setExporting(true);
      const endDate = new Date();
      const startDate = new Date();
      startDate.setDate(startDate.getDate() - days);

      const exportData = await exportAPI.generateExport({
        format,
        date_range_start: startDate.toISOString(),
        date_range_end: endDate.toISOString(),
        include_charts: true,
        sections: ['time-metrics', 'code-quality', 'collaboration', 'repository-insights']
      });

      window.open(exportData.download_url, '_blank');
    } catch (err) {
      console.error('Export failed:', err);
      alert('Failed to generate export');
    } finally {
      setExporting(false);
    }
  };

  const handleShare = async () => {
    try {
      const shareLink = await exportAPI.createShareLink(days, 24);
      navigator.clipboard.writeText(shareLink.url);
      alert('Shareable link copied to clipboard!');
    } catch (err) {
      console.error('Share failed:', err);
      alert('Failed to create shareable link');
    }
  };

  // Loading State
  if (loading) {
    return (
      <DashboardLayout>
        <div className="flex flex-col items-center justify-center min-h-[600px] space-y-4">
          <Loader2 className="w-16 h-16 animate-spin text-neon-500" />
          <span className="text-gray-400 font-medium animate-pulse">Loading analytics data...</span>
          <span className="text-xs text-gray-500">This may take 30-60 seconds</span>
        </div>
      </DashboardLayout>
    );
  }

  // Error State
  if (error) {
    return (
      <DashboardLayout>
        <div className="card-glow border-red-900/30 p-8 text-center max-w-md mx-auto">
          <div className="w-16 h-16 bg-red-950/50 rounded-full flex items-center justify-center mx-auto mb-4">
            <AlertCircle className="w-8 h-8 text-red-400" />
          </div>
          <p className="text-red-400 font-semibold text-lg mb-2">Failed to load analytics</p>
          <p className="text-red-300/70 text-sm mb-6">{error}</p>
          <button 
            onClick={fetchAnalytics} 
            className="btn-neon inline-flex items-center space-x-2"
          >
            <RefreshCw className="w-4 h-4" />
            <span>Retry</span>
          </button>
        </div>
      </DashboardLayout>
    );
  }

  const COLORS = ['#22c55e', '#10b981', '#6b7280', '#3b82f6', '#8b5cf6', '#ec4899'];

  return (
    <DashboardLayout>
      {/* Header Section */}
      <div className="mb-8">
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
          <div>
            <h1 className="text-3xl font-bold text-gradient mb-2">Analytics Dashboard</h1>
            <p className="text-gray-400">Deep insights into your development patterns</p>
          </div>
          
          <div className="flex items-center space-x-3">
            {/* Date Range Filter */}
            <div className="flex items-center space-x-2 glass px-4 py-2 rounded-lg border border-neon-900/30">
              <Calendar className="w-4 h-4 text-neon-400" />
              <select
                value={days}
                onChange={(e) => setDays(Number(e.target.value))}
                className="bg-transparent text-sm text-gray-300 outline-none cursor-pointer"
              >
                <option value={30}>Last 30 days</option>
                <option value={60}>Last 60 days</option>
                <option value={90}>Last 90 days</option>
                <option value={180}>Last 6 months</option>
                <option value={365}>Last year</option>
              </select>
            </div>

            {/* Export Button */}
            <button
              onClick={() => handleExport('csv')}
              disabled={exporting}
              className="glass px-4 py-2 rounded-lg border border-neon-900/30 hover:border-neon-700/50 transition-all text-sm font-medium text-gray-300 hover:text-neon-400 inline-flex items-center space-x-2"
            >
              <Download className="w-4 h-4" />
              <span>Export</span>
            </button>

            {/* Share Button */}
            <button
              onClick={handleShare}
              className="glass px-4 py-2 rounded-lg border border-neon-900/30 hover:border-neon-700/50 transition-all text-sm font-medium text-gray-300 hover:text-neon-400 inline-flex items-center space-x-2"
            >
              <Share2 className="w-4 h-4" />
              <span>Share</span>
            </button>
          </div>
        </div>

        {/* Tabs */}
        <div className="flex items-center space-x-2 mt-6 overflow-x-auto pb-2">
          {[
            { id: 'overview', label: 'Overview', icon: Activity },
            { id: 'time', label: 'Time Metrics', icon: Clock },
            { id: 'quality', label: 'Code Quality', icon: Code2 },
            { id: 'collaboration', label: 'Collaboration', icon: Users },
            { id: 'repos', label: 'Repositories', icon: GitPullRequest }
          ].map((tab) => {
            const Icon = tab.icon;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id as any)}
                className={`px-4 py-2 rounded-lg font-medium text-sm whitespace-nowrap transition-all inline-flex items-center space-x-2 ${
                  activeTab === tab.id
                    ? 'bg-gradient-to-r from-neon-500 to-cyber-500 text-white shadow-neon'
                    : 'glass text-gray-300 hover:text-neon-500 border border-gray-700 hover:border-neon-500/50'
                }`}
              >
                <Icon className="w-4 h-4" />
                <span>{tab.label}</span>
              </button>
            );
          })}
        </div>
      </div>

      {/* Overview Tab */}
      {activeTab === 'overview' && (
        <div className="space-y-6">
          {/* Summary Cards */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="card-glow p-6">
              <div className="flex items-center justify-between mb-2">
                <span className="text-gray-400 text-sm">Total Commits</span>
                <TrendingUp className="w-5 h-5 text-neon-400" />
              </div>
              <p className="text-3xl font-bold text-white">
                {analyticsData?.time_based_metrics?.total_commits_analyzed || 0}
              </p>
            </div>

            <div className="card-glow p-6">
              <div className="flex items-center justify-between mb-2">
                <span className="text-gray-400 text-sm">Pull Requests</span>
                <GitPullRequest className="w-5 h-5 text-cyber-400" />
              </div>
              <p className="text-3xl font-bold text-white">
                {analyticsData?.time_based_metrics?.total_prs_analyzed || 0}
              </p>
            </div>

            <div className="card-glow p-6">
              <div className="flex items-center justify-between mb-2">
                <span className="text-gray-400 text-sm">Active Repos</span>
                <Code2 className="w-5 h-5 text-emerald-400" />
              </div>
              <p className="text-3xl font-bold text-white">
                {analyticsData?.repository_insights?.total_repos || 0}
              </p>
            </div>

            <div className="card-glow p-6">
              <div className="flex items-center justify-between mb-2">
                <span className="text-gray-400 text-sm">Languages</span>
                <BarChart3 className="w-5 h-5 text-blue-400" />
              </div>
              <p className="text-3xl font-bold text-white">
                {analyticsData?.repository_insights?.total_languages || 0}
              </p>
            </div>
          </div>

          {/* Comparative Analytics */}
          {analyticsData?.comparative_analytics && (
            <div className="card-glow p-6">
              <h3 className="text-xl font-bold text-white mb-4 flex items-center space-x-2">
                <TrendingUp className="w-5 h-5 text-neon-400" />
                <span>Month-over-Month Comparison</span>
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div>
                  <p className="text-sm text-gray-400 mb-2">Commits</p>
                  <div className="flex items-center space-x-2">
                    <span className="text-2xl font-bold text-white">
                      {analyticsData.comparative_analytics.month_comparison.commits_current}
                    </span>
                    <span className={`text-sm font-medium ${
                      analyticsData.comparative_analytics.month_comparison.commits_change_percent >= 0 
                        ? 'text-neon-400' 
                        : 'text-red-400'
                    }`}>
                      {analyticsData.comparative_analytics.month_comparison.commits_change_percent >= 0 ? '+' : ''}
                      {analyticsData.comparative_analytics.month_comparison.commits_change_percent.toFixed(1)}%
                    </span>
                  </div>
                </div>
                <div>
                  <p className="text-sm text-gray-400 mb-2">Pull Requests</p>
                  <div className="flex items-center space-x-2">
                    <span className="text-2xl font-bold text-white">
                      {analyticsData.comparative_analytics.month_comparison.prs_current}
                    </span>
                    <span className={`text-sm font-medium ${
                      analyticsData.comparative_analytics.month_comparison.prs_change_percent >= 0 
                        ? 'text-neon-400' 
                        : 'text-red-400'
                    }`}>
                      {analyticsData.comparative_analytics.month_comparison.prs_change_percent >= 0 ? '+' : ''}
                      {analyticsData.comparative_analytics.month_comparison.prs_change_percent.toFixed(1)}%
                    </span>
                  </div>
                </div>
                <div>
                  <p className="text-sm text-gray-400 mb-2">Current Streak</p>
                  <div className="flex items-center space-x-2">
                    <span className="text-2xl font-bold text-white">
                      {analyticsData.comparative_analytics.streak_info.current_streak}
                    </span>
                    <span className="text-sm text-gray-400">days</span>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Language Distribution */}
          {analyticsData?.repository_insights?.language_usage && (
            <div className="card-glow p-6">
              <h3 className="text-xl font-bold text-white mb-4 flex items-center space-x-2">
                <PieChart className="w-5 h-5 text-neon-400" />
                <span>Language Distribution</span>
              </h3>
              <ResponsiveContainer width="100%" height={300}>
                <RePieChart>
                  <Pie
                    data={analyticsData.repository_insights.language_usage}
                    dataKey="percentage"
                    nameKey="language"
                    cx="50%"
                    cy="50%"
                    outerRadius={100}
                    label={(entry) => `${entry.language} ${entry.percentage.toFixed(1)}%`}
                  >
                    {analyticsData.repository_insights.language_usage.map((_: any, index: number) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#18181b',
                      border: '1px solid rgba(34, 197, 94, 0.3)',
                      borderRadius: '12px',
                    }}
                  />
                </RePieChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>
      )}

      {/* Time Metrics Tab */}
      {activeTab === 'time' && analyticsData?.time_based_metrics && (
        <div className="space-y-6">
          {/* PR Merge Time Trends */}
          <div className="card-glow p-6">
            <h3 className="text-xl font-bold text-white mb-4">PR Merge Time Trends</h3>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={analyticsData.time_based_metrics.pr_merge_trends}>
                <CartesianGrid strokeDasharray="3 3" stroke="#2a2a2a" opacity={0.3} />
                <XAxis dataKey="week" stroke="#6b7280" style={{ fontSize: '11px' }} />
                <YAxis stroke="#6b7280" style={{ fontSize: '11px' }} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#18181b',
                    border: '1px solid rgba(34, 197, 94, 0.3)',
                    borderRadius: '12px',
                  }}
                />
                <Legend />
                <Line
                  type="monotone"
                  dataKey="average_merge_time_hours"
                  stroke="#22c55e"
                  strokeWidth={2}
                  name="Avg Merge Time (hours)"
                />
                <Line
                  type="monotone"
                  dataKey="median_merge_time_hours"
                  stroke="#10b981"
                  strokeWidth={2}
                  name="Median Merge Time (hours)"
                />
              </LineChart>
            </ResponsiveContainer>
          </div>

          {/* Commit Frequency by Day */}
          <div className="card-glow p-6">
            <h3 className="text-xl font-bold text-white mb-4">Commit Frequency by Day of Week</h3>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={analyticsData.time_based_metrics.commit_frequency_by_day}>
                <CartesianGrid strokeDasharray="3 3" stroke="#2a2a2a" opacity={0.3} />
                <XAxis dataKey="day" stroke="#6b7280" style={{ fontSize: '11px' }} />
                <YAxis stroke="#6b7280" style={{ fontSize: '11px' }} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#18181b',
                    border: '1px solid rgba(34, 197, 94, 0.3)',
                    borderRadius: '12px',
                  }}
                />
                <Bar dataKey="commit_count" fill="#22c55e" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Peak Productivity Hours */}
          <div className="card-glow p-6">
            <h3 className="text-xl font-bold text-white mb-4">Peak Productivity Hours</h3>
            <ResponsiveContainer width="100%" height={300}>
              <AreaChart data={analyticsData.time_based_metrics.peak_productivity_hours}>
                <defs>
                  <linearGradient id="colorHours" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#22c55e" stopOpacity={0.4} />
                    <stop offset="95%" stopColor="#22c55e" stopOpacity={0.05} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#2a2a2a" opacity={0.3} />
                <XAxis dataKey="hour" stroke="#6b7280" style={{ fontSize: '11px' }} />
                <YAxis stroke="#6b7280" style={{ fontSize: '11px' }} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#18181b',
                    border: '1px solid rgba(34, 197, 94, 0.3)',
                    borderRadius: '12px',
                  }}
                />
                <Area
                  type="monotone"
                  dataKey="commit_count"
                  stroke="#22c55e"
                  strokeWidth={2}
                  fill="url(#colorHours)"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {/* Code Quality Tab */}
      {activeTab === 'quality' && analyticsData?.code_quality_metrics && (
        <div className="space-y-6">
          {/* Summary Stats */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="card-glow p-6">
              <p className="text-sm text-gray-400 mb-2">Total Lines Added</p>
              <p className="text-3xl font-bold text-neon-400">
                {analyticsData.code_quality_metrics.total_lines_added.toLocaleString()}
              </p>
            </div>
            <div className="card-glow p-6">
              <p className="text-sm text-gray-400 mb-2">Total Lines Deleted</p>
              <p className="text-3xl font-bold text-red-400">
                {analyticsData.code_quality_metrics.total_lines_deleted.toLocaleString()}
              </p>
            </div>
            <div className="card-glow p-6">
              <p className="text-sm text-gray-400 mb-2">Average Churn Rate</p>
              <p className="text-3xl font-bold text-amber-400">
                {(analyticsData.code_quality_metrics.average_churn_rate * 100).toFixed(1)}%
              </p>
            </div>
          </div>

          {/* Code Changes Trend */}
          <div className="card-glow p-6">
            <h3 className="text-xl font-bold text-white mb-4">Code Changes Over Time</h3>
            <ResponsiveContainer width="100%" height={300}>
              <AreaChart data={analyticsData.code_quality_metrics.code_changes_trend}>
                <CartesianGrid strokeDasharray="3 3" stroke="#2a2a2a" opacity={0.3} />
                <XAxis dataKey="date" stroke="#6b7280" style={{ fontSize: '11px' }} />
                <YAxis stroke="#6b7280" style={{ fontSize: '11px' }} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#18181b',
                    border: '1px solid rgba(34, 197, 94, 0.3)',
                    borderRadius: '12px',
                  }}
                />
                <Legend />
                <Area
                  type="monotone"
                  dataKey="additions"
                  stackId="1"
                  stroke="#22c55e"
                  fill="#22c55e"
                  fillOpacity={0.6}
                  name="Additions"
                />
                <Area
                  type="monotone"
                  dataKey="deletions"
                  stackId="1"
                  stroke="#ef4444"
                  fill="#ef4444"
                  fillOpacity={0.6}
                  name="Deletions"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>

          {/* File Hotspots */}
          <div className="card-glow p-6">
            <h3 className="text-xl font-bold text-white mb-4">File Change Hotspots (Top 10)</h3>
            <div className="space-y-3">
              {analyticsData.code_quality_metrics.file_hotspots.slice(0, 10).map((file: any, index: number) => (
                <div key={index} className="flex items-center justify-between py-3 border-b border-neon-900/20 last:border-0">
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-gray-100 truncate">{file.file_path}</p>
                    <p className="text-xs text-gray-500 mt-1">{file.repos.join(', ')}</p>
                  </div>
                  <div className="flex items-center space-x-4">
                    <span className="text-sm font-bold text-neon-400">{file.change_count} changes</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Collaboration Tab */}
      {activeTab === 'collaboration' && analyticsData?.collaboration_metrics && (
        <div className="space-y-6">
          {/* Summary Stats */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="card-glow p-6">
              <p className="text-sm text-gray-400 mb-2">Total Reviewers</p>
              <p className="text-3xl font-bold text-white">
                {analyticsData.collaboration_metrics.total_reviewers}
              </p>
            </div>
            <div className="card-glow p-6">
              <p className="text-sm text-gray-400 mb-2">Total Reviews</p>
              <p className="text-3xl font-bold text-white">
                {analyticsData.collaboration_metrics.total_reviews}
              </p>
            </div>
          </div>

          {/* Review Participation */}
          <div className="card-glow p-6">
            <h3 className="text-xl font-bold text-white mb-4">Review Participation</h3>
            <div className="space-y-3">
              {analyticsData.collaboration_metrics.review_participation.map((reviewer: any, index: number) => (
                <div key={index} className="flex items-center justify-between py-3 border-b border-neon-900/20 last:border-0">
                  <div>
                    <p className="text-sm font-medium text-gray-100">{reviewer.reviewer}</p>
                    <p className="text-xs text-gray-500 mt-1">
                      {reviewer.repos_reviewed.length} repos reviewed
                    </p>
                  </div>
                  <div className="flex items-center space-x-4 text-sm">
                    <span className="text-neon-400 font-medium">{reviewer.reviews_given} reviews</span>
                    <span className="text-gray-400">{reviewer.avg_response_time_hours.toFixed(1)}h avg</span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Most Reviewed Repos */}
          <div className="card-glow p-6">
            <h3 className="text-xl font-bold text-white mb-4">Most Reviewed Repositories</h3>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={analyticsData.collaboration_metrics.most_reviewed_repos}>
                <CartesianGrid strokeDasharray="3 3" stroke="#2a2a2a" opacity={0.3} />
                <XAxis dataKey="repo_name" stroke="#6b7280" style={{ fontSize: '11px' }} />
                <YAxis stroke="#6b7280" style={{ fontSize: '11px' }} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#18181b',
                    border: '1px solid rgba(34, 197, 94, 0.3)',
                    borderRadius: '12px',
                  }}
                />
                <Bar dataKey="total_reviews" fill="#22c55e" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {/* Repositories Tab */}
      {activeTab === 'repos' && analyticsData?.repository_insights && (
        <div className="space-y-6">
          {/* Most Active Repos */}
          <div className="card-glow p-6">
            <h3 className="text-xl font-bold text-white mb-4">Most Active Repositories</h3>
            <div className="space-y-3">
              {analyticsData.repository_insights.most_active_repos.map((repo: any, index: number) => (
                <div key={index} className="flex items-center justify-between py-4 border-b border-neon-900/20 last:border-0">
                  <div className="flex-1">
                    <p className="text-sm font-medium text-gray-100">{repo.repo_name}</p>
                    <div className="flex items-center space-x-4 mt-2 text-xs text-gray-400">
                      <span className="flex items-center space-x-1">
                        <Code2 className="w-3 h-3" />
                        <span>{repo.commit_count} commits</span>
                      </span>
                      <span className="flex items-center space-x-1">
                        <GitPullRequest className="w-3 h-3" />
                        <span>{repo.pr_count} PRs</span>
                      </span>
                      <span className="flex items-center space-x-1">
                        <Star className="w-3 h-3" />
                        <span>{repo.stars} stars</span>
                      </span>
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="px-3 py-1 bg-neon-950/50 rounded-full">
                      <span className="text-xs font-medium text-neon-400">
                        Score: {repo.activity_score.toFixed(1)}
                      </span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Contribution Distribution */}
          <div className="card-glow p-6">
            <h3 className="text-xl font-bold text-white mb-4">Contribution Distribution</h3>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={analyticsData.repository_insights.contribution_distribution}>
                <CartesianGrid strokeDasharray="3 3" stroke="#2a2a2a" opacity={0.3} />
                <XAxis dataKey="repo_name" stroke="#6b7280" style={{ fontSize: '11px' }} />
                <YAxis stroke="#6b7280" style={{ fontSize: '11px' }} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#18181b',
                    border: '1px solid rgba(34, 197, 94, 0.3)',
                    borderRadius: '12px',
                  }}
                />
                <Legend />
                <Bar dataKey="commit_percentage" fill="#22c55e" name="Commit %" radius={[6, 6, 0, 0]} />
                <Bar dataKey="pr_percentage" fill="#10b981" name="PR %" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Repository Health */}
          <div className="card-glow p-6">
            <h3 className="text-xl font-bold text-white mb-4">Repository Health Scores</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {analyticsData.repository_insights.repository_health.map((repo: any, index: number) => (
                <div key={index} className="glass p-4 rounded-lg border border-neon-900/20">
                  <div className="flex items-center justify-between mb-3">
                    <p className="text-sm font-medium text-gray-100">{repo.repo_name}</p>
                    <div className={`px-3 py-1 rounded-full ${
                      repo.health_score >= 80 ? 'bg-neon-950/50 text-neon-400' :
                      repo.health_score >= 60 ? 'bg-amber-950/50 text-amber-400' :
                      'bg-red-950/50 text-red-400'
                    }`}>
                      <span className="text-xs font-bold">{repo.health_score.toFixed(0)}/100</span>
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-2 text-xs">
                    <div className="flex items-center space-x-1">
                      <span className={repo.has_readme ? 'text-neon-400' : 'text-gray-500'}>
                        {repo.has_readme ? '✓' : '✗'}
                      </span>
                      <span className="text-gray-400">README</span>
                    </div>
                    <div className="flex items-center space-x-1">
                      <span className={repo.has_license ? 'text-neon-400' : 'text-gray-500'}>
                        {repo.has_license ? '✓' : '✗'}
                      </span>
                      <span className="text-gray-400">License</span>
                    </div>
                    <div className="flex items-center space-x-1">
                      <span className={repo.has_description ? 'text-neon-400' : 'text-gray-500'}>
                        {repo.has_description ? '✓' : '✗'}
                      </span>
                      <span className="text-gray-400">Description</span>
                    </div>
                    <div className="flex items-center space-x-1">
                      <span className={repo.recent_activity ? 'text-neon-400' : 'text-gray-500'}>
                        {repo.recent_activity ? '✓' : '✗'}
                      </span>
                      <span className="text-gray-400">Active</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </DashboardLayout>
  );
};

export default Analytics;