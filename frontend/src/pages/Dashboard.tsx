import { useState, useEffect, useRef } from 'react';
import { GitCommit, GitPullRequest, Code2, TrendingUp, Loader2 } from 'lucide-react';
import DashboardLayout from '../components/DashboardLayout';
import StatCard from '../components/StatCard';
import ActivityChart from '../components/ActivityChart';
import PRStatusChart from '../components/PRStatusChart';
import AIInsightCard from '../components/AIInsightCard';
import { dashboardAPI } from '../services/api';
import type { CommitActivity, AIInsight } from '../types';

const Dashboard = () => {
  const [dashboardData, setDashboardData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  
  // Prevent duplicate API calls in React StrictMode
  const hasFetchedRef = useRef(false);

  // Fetch dashboard data from single endpoint - only once
  useEffect(() => {
    // Skip if already fetched (prevents double-fetch in StrictMode)
    if (hasFetchedRef.current) return;
    hasFetchedRef.current = true;

    const fetchDashboardData = async () => {
      try {
        setLoading(true);
        setError(null);
        
        console.log('🔄 Fetching dashboard data...');
        const data = await dashboardAPI.getDashboardData();
        console.log('✅ Dashboard data received:', data);
        
        setDashboardData(data);
      } catch (err: any) {
        console.error('❌ Failed to fetch dashboard data:', err);
        setError(err.message || 'Failed to load dashboard data');
      } finally {
        setLoading(false);
      }
    };

    fetchDashboardData();
  }, []);

  // Show loading state
  if (loading) {
    return (
      <DashboardLayout title="Dashboard" subtitle="Welcome back! Here's your development overview">
        <div className="flex flex-col items-center justify-center h-64 space-y-4">
          <Loader2 className="w-12 h-12 animate-spin text-neon-500" />
          <span className="text-gray-400 font-medium animate-pulse">Loading your GitHub data...</span>
        </div>
      </DashboardLayout>
    );
  }

  // Show error state
  if (error || !dashboardData) {
    return (
      <DashboardLayout title="Dashboard" subtitle="Welcome back! Here's your development overview">
        <div className="card-glow border-red-900/30 p-8 text-center max-w-md mx-auto">
          <div className="w-16 h-16 bg-red-950/50 rounded-full flex items-center justify-center mx-auto mb-4">
            <span className="text-3xl">⚠️</span>
          </div>
          <p className="text-red-400 font-semibold text-lg mb-2">Failed to load dashboard data</p>
          <p className="text-red-300/70 text-sm mb-6">{error || 'Unknown error occurred'}</p>
          <button 
            onClick={() => window.location.reload()} 
            className="btn-neon"
          >
            Retry Loading
          </button>
        </div>
      </DashboardLayout>
    );
  }

  // Process commit activity data from backend (already formatted)
  const commitActivityData: CommitActivity[] = dashboardData.commit_activity || [];

  // Process PR data for status chart
  const prStatusData = [
    { 
      name: 'Merged', 
      value: dashboardData.pr_stats?.merged_prs || 0,
      color: '#10b981' 
    },
    { 
      name: 'Open', 
      value: dashboardData.pr_stats?.open_prs || 0,
      color: '#3b82f6' 
    },
    { 
      name: 'Closed', 
      value: dashboardData.pr_stats?.closed_prs || 0,
      color: '#6b7280' 
    },
  ];

  // Calculate total repositories from repositories array
  const totalRepos = dashboardData.repositories?.length || 0;
  const totalStars = dashboardData.repositories?.reduce((sum: number, repo: any) => sum + (repo.stars || 0), 0) || 0;

  // AI Insights (placeholder - will be replaced with real AI insights later)
  const aiInsights: AIInsight[] = [
    {
      id: '1',
      type: 'achievement',
      title: 'Active Development Period!',
      description: `You've made ${dashboardData.commit_stats?.total_commits || 0} commits this week with ${dashboardData.commit_stats?.lines_added || 0} lines added. Keep up the great work!`,
      timestamp: new Date().toISOString(),
    },
    {
      id: '2',
      type: 'suggestion',
      title: 'Pull Request Activity',
      description: `You have ${dashboardData.pr_stats?.total_prs || 0} total PRs with ${dashboardData.pr_stats?.merged_prs || 0} merged. Your average review time is ${dashboardData.pr_stats?.average_review_time || '0.0h'}.`,
      timestamp: new Date().toISOString(),
    },
    {
      id: '3',
      type: 'improvement',
      title: 'Code Statistics',
      description: `You're averaging ${dashboardData.commit_stats?.average_commits_per_day || 0} commits per day across ${totalRepos} repositories!`,
      timestamp: new Date().toISOString(),
    },
  ];

  return (
    <DashboardLayout 
      title="Dashboard" 
      subtitle="Welcome back! Here's your development overview"
    >
      {/* Stats Grid - Real Data from GitHub */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8 animate-fade-in">
        <StatCard
          title="Total Commits"
          value={dashboardData.commit_stats?.total_commits?.toString() || '0'}
          icon={GitCommit}
          iconColor="text-neon-400"
          iconBgColor="bg-neon-950/50"
        />
        <StatCard
          title="Pull Requests"
          value={dashboardData.pr_stats?.total_prs?.toString() || '0'}
          icon={GitPullRequest}
          iconColor="text-cyber-400"
          iconBgColor="bg-cyber-950/50"
        />
        <StatCard
          title="Total Repos"
          value={totalRepos.toString()}
          icon={Code2}
          iconColor="text-emerald-400"
          iconBgColor="bg-emerald-950/50"
        />
        <StatCard
          title="Total Stars"
          value={totalStars.toString()}
          icon={TrendingUp}
          iconColor="text-green-400"
          iconBgColor="bg-green-950/50"
        />
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8 animate-slide-up">
        <div className="lg:col-span-2">
          <ActivityChart data={commitActivityData} />
        </div>
        <div>
          <PRStatusChart data={prStatusData} />
        </div>
      </div>

      {/* AI Insights Section */}
      <div className="mb-8 animate-fade-in animation-delay-400">
        <div className="flex items-center justify-between mb-6">
          <div className="space-y-1">
            <div className="flex items-center space-x-3">
              <h2 className="text-2xl font-bold text-gradient">AI Insights</h2>
              <div className="px-3 py-1 bg-neon-950/30 border border-neon-800/30 rounded-full">
                <span className="text-xs font-mono text-neon-400">BETA</span>
              </div>
            </div>
            <p className="text-sm text-gray-400">Personalized recommendations based on your activity</p>
          </div>
          <button className="group px-5 py-2.5 text-sm font-semibold text-neon-400 hover:text-neon-300 bg-neon-950/30 hover:bg-neon-900/40 border border-neon-800/30 hover:border-neon-700/50 rounded-xl transition-all duration-300 flex items-center space-x-2">
            <span>View All Insights</span>
            <span className="group-hover:translate-x-1 transition-transform">→</span>
          </button>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {aiInsights.map((insight) => (
            <AIInsightCard key={insight.id} insight={insight} />
          ))}
        </div>
      </div>
    </DashboardLayout>
  );
};

export default Dashboard;
