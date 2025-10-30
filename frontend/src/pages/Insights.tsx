import { useState, useEffect } from 'react';
import { Calendar, TrendingUp, Loader2, AlertCircle } from 'lucide-react';
import DashboardLayout from '../components/DashboardLayout';
import { geminiAPI } from '../services/api';

interface GeminiInsight {
  id: string;
  username: string;
  insight_type: string;
  ai_response: string;
  created_at: string;
  email_sent: boolean;
}

const Insights = () => {
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  
  const [dashboardInsights, setDashboardInsights] = useState<GeminiInsight[]>([]);
  const [commitsInsights, setCommitsInsights] = useState<GeminiInsight[]>([]);
  const [prsInsights, setPrsInsights] = useState<GeminiInsight[]>([]);
  const [analyticsInsights, setAnalyticsInsights] = useState<GeminiInsight[]>([]);
  
  const [activeTab, setActiveTab] = useState<'all' | 'dashboard' | 'commits' | 'prs' | 'analytics'>('all');

  useEffect(() => {
    fetchAllInsights();
  }, []);

  const fetchAllInsights = async () => {
    try {
      setLoading(true);
      setError(null);
      
      const [dashboard, commits, prs, analytics] = await Promise.all([
        geminiAPI.getDashboardInsights(5),
        geminiAPI.getCommitsInsights(5),
        geminiAPI.getPRsInsights(5),
        geminiAPI.getAnalyticsInsights(5),
      ]);

      setDashboardInsights(dashboard.insights || []);
      setCommitsInsights(commits.insights || []);
      setPrsInsights(prs.insights || []);
      setAnalyticsInsights(analytics.insights || []);
    } catch (err: any) {
      console.error('Failed to fetch insights:', err);
      setError(err.message || 'Failed to load insights');
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateInsights = async (type: 'dashboard' | 'commits' | 'prs' | 'analytics') => {
    try {
      setGenerating(type);
      setError(null);
      setSuccess(null);
      
      let result: GeminiInsight;
      
      switch (type) {
        case 'dashboard':
          result = await geminiAPI.generateDashboardInsights(true);
          setDashboardInsights(prev => [result, ...prev].slice(0, 5));
          break;
        case 'commits':
          result = await geminiAPI.generateCommitsInsights(true);
          setCommitsInsights(prev => [result, ...prev].slice(0, 5));
          break;
        case 'prs':
          result = await geminiAPI.generatePRsInsights(true);
          setPrsInsights(prev => [result, ...prev].slice(0, 5));
          break;
        case 'analytics':
          result = await geminiAPI.generateAnalyticsInsights(true);
          setAnalyticsInsights(prev => [result, ...prev].slice(0, 5));
          break;
      }
      
      setSuccess('AI insights generated successfully! ' + (result.email_sent ? 'Email sent.' : ''));
      setTimeout(() => setSuccess(null), 5000);
    } catch (err: any) {
      console.error('Failed to generate insights:', err);
      setError(err.message || 'Failed to generate insights. Make sure you have visited the page first.');
    } finally {
      setGenerating(null);
    }
  };

  const formatAIResponse = (text: string) => {
    const lines = text.split('\n');
    const elements: React.ReactNode[] = [];
    let currentList: string[] = [];
    let listKey = 0;

    const flushList = () => {
      if (currentList.length > 0) {
        elements.push(
          <ul key={`list-${listKey++}`} className="space-y-3 my-4 pl-6">
            {currentList.map((item, idx) => {
              // Process inline markdown in list items
              let processedItem = item
                .replace(/\*\*(.+?)\*\*/g, '<strong class="text-neon-400 font-semibold">$1</strong>')
                .replace(/`(.+?)`/g, '<code class="bg-gray-800 text-cyan-400 px-1.5 py-0.5 rounded text-sm font-mono">$1</code>');
              
              return (
                <li key={idx} className="text-gray-300 flex items-start gap-3">
                  <span className="text-neon-500 text-lg mt-0.5 flex-shrink-0">•</span>
                  <span dangerouslySetInnerHTML={{ __html: processedItem }} />
                </li>
              );
            })}
          </ul>
        );
        currentList = [];
      }
    };

    lines.forEach((line, index) => {
      const trimmed = line.trim();
      if (!trimmed) {
        flushList();
        elements.push(<div key={`space-${index}`} className="h-2" />);
        return;
      }

      // Check for numbered section headers (e.g., "1. PR Quality Assessment")
      const numberedHeaderMatch = trimmed.match(/^(\d+)\.\s+(.+)$/);
      if (numberedHeaderMatch && !trimmed.includes('**')) {
        flushList();
        const number = numberedHeaderMatch[1];
        const text = numberedHeaderMatch[2];
        elements.push(
          <div key={`num-header-${index}`} className="mt-6 mb-4">
            <h3 className="text-xl font-bold text-white flex items-center gap-3">
              <span className="bg-neon-500/20 text-neon-400 px-3 py-1 rounded-lg text-lg">
                {number}
              </span>
              <span className="text-neon-400">{text}</span>
            </h3>
          </div>
        );
        return;
      }

      // Check for markdown headers (##, ###, etc.)
      const headerMatch = trimmed.match(/^(#{1,6})\s+(.+)$/);
      if (headerMatch) {
        flushList();
        const level = headerMatch[1].length;
        const text = headerMatch[2];
        const className = level === 1 ? 'text-2xl font-bold text-neon-400 mt-6 mb-4' :
                         level === 2 ? 'text-xl font-bold text-neon-400 mt-5 mb-3' :
                         'text-lg font-bold text-neon-400 mt-4 mb-2';
        elements.push(
          <h4 key={`header-${index}`} className={className}>
            {text}
          </h4>
        );
        return;
      }

      // Check for bold text at start (**text:** pattern for sub-headings)
      const boldSubheadingMatch = trimmed.match(/^\*\*(.+?):\*\*\s*(.*)$/);
      if (boldSubheadingMatch) {
        flushList();
        const heading = boldSubheadingMatch[1];
        const content = boldSubheadingMatch[2];
        elements.push(
          <div key={`subhead-${index}`} className="my-3">
            <p className="text-gray-200 leading-relaxed">
              <span className="text-neon-400 font-bold">{heading}:</span>
              {content && <span className="ml-2">{content}</span>}
            </p>
          </div>
        );
        return;
      }

      // Check for standalone bold text
      const boldMatch = trimmed.match(/^\*\*(.+?)\*\*:?\s*$/);
      if (boldMatch) {
        flushList();
        elements.push(
          <p key={`bold-${index}`} className="text-neon-400 font-bold text-lg mt-4 mb-2">
            {boldMatch[1]}
          </p>
        );
        return;
      }

      // Check for bullet points (-, *, •) or **text** at start of line
      const bulletMatch = trimmed.match(/^[-*•]\s+(.+)$/);
      if (bulletMatch) {
        currentList.push(bulletMatch[1]);
        return;
      }

      // Regular paragraph with inline formatting
      flushList();
      
      // Process inline markdown (bold, italic, code)
      let processedLine = trimmed;
      
      // Replace **bold** with <strong>
      processedLine = processedLine.replace(/\*\*(.+?)\*\*/g, '<strong class="text-neon-400 font-semibold">$1</strong>');
      
      // Replace *italic* with <em>
      processedLine = processedLine.replace(/\*(.+?)\*/g, '<em class="text-gray-400 italic">$1</em>');
      
      // Replace `code` with <code>
      processedLine = processedLine.replace(/`(.+?)`/g, '<code class="bg-gray-800 text-cyan-400 px-2 py-1 rounded text-sm font-mono">$1</code>');

      // Check if line has emoji
      const hasEmoji = /[\u{1F300}-\u{1F9FF}]/u.test(processedLine);

      elements.push(
        <p 
          key={`para-${index}`} 
          className={`text-gray-300 mb-3 leading-relaxed ${hasEmoji ? 'text-base' : ''}`}
          dangerouslySetInnerHTML={{ __html: processedLine }}
        />
      );
    });

    flushList(); // Flush any remaining list items
    return elements;
  };

  const getAllInsights = () => {
    return [
      ...dashboardInsights.map(i => ({ ...i, category: 'Dashboard' })),
      ...commitsInsights.map(i => ({ ...i, category: 'Commits' })),
      ...prsInsights.map(i => ({ ...i, category: 'Pull Requests' })),
      ...analyticsInsights.map(i => ({ ...i, category: 'Analytics' })),
    ].sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime());
  };

  const getFilteredInsights = () => {
    switch (activeTab) {
      case 'dashboard':
        return dashboardInsights.map(i => ({ ...i, category: 'Dashboard' }));
      case 'commits':
        return commitsInsights.map(i => ({ ...i, category: 'Commits' }));
      case 'prs':
        return prsInsights.map(i => ({ ...i, category: 'Pull Requests' }));
      case 'analytics':
        return analyticsInsights.map(i => ({ ...i, category: 'Analytics' }));
      default:
        return getAllInsights();
    }
  };

  if (loading) {
    return (
      <DashboardLayout>
        <div className="flex flex-col items-center justify-center min-h-[600px] space-y-4">
          <Loader2 className="w-16 h-16 animate-spin text-neon-500" />
          <span className="text-gray-400 font-medium animate-pulse">Loading AI insights...</span>
        </div>
      </DashboardLayout>
    );
  }

  const totalInsights = dashboardInsights.length + commitsInsights.length + prsInsights.length + analyticsInsights.length;
  const filteredInsights = getFilteredInsights();

  return (
    <DashboardLayout title="AI Insights" subtitle="Personalized recommendations powered by Google Gemini AI">
      {error && (
        <div className="mb-6 p-4 bg-red-500/10 border border-red-500/30 rounded-lg flex items-center gap-3">
          <AlertCircle className="w-5 h-5 text-red-400 flex-shrink-0" />
          <p className="text-red-300 text-sm">{error}</p>
        </div>
      )}
      
      {success && (
        <div className="mb-6 p-4 bg-neon-500/10 border border-neon-500/30 rounded-lg flex items-center gap-3">
          <TrendingUp className="w-5 h-5 text-neon-400 flex-shrink-0" />
          <p className="text-neon-300 text-sm">{success}</p>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
        <div className="card-glow bg-dark-50 rounded-xl p-4 border border-neon-500/20">
          <div className="flex items-center justify-between mb-2">
            <span className="text-gray-400 text-sm">Total Insights</span>
            <div className="bg-neon-500/20 p-2 rounded-lg">
              <TrendingUp className="w-4 h-4 text-neon-500" />
            </div>
          </div>
          <p className="text-3xl font-bold text-neon-500">{totalInsights}</p>
        </div>
        
        <div className="card-glow bg-dark-50 rounded-xl p-4 border border-blue-500/20">
          <div className="flex items-center justify-between mb-2">
            <span className="text-gray-400 text-sm">Dashboard</span>
            <div className="bg-blue-500/20 p-2 rounded-lg">
              <Calendar className="w-4 h-4 text-blue-400" />
            </div>
          </div>
          <p className="text-3xl font-bold text-blue-400">{dashboardInsights.length}</p>
        </div>
        
        <div className="card-glow bg-dark-50 rounded-xl p-4 border border-purple-500/20">
          <div className="flex items-center justify-between mb-2">
            <span className="text-gray-400 text-sm">Commits</span>
            <div className="bg-purple-500/20 p-2 rounded-lg">
              <TrendingUp className="w-4 h-4 text-purple-400" />
            </div>
          </div>
          <p className="text-3xl font-bold text-purple-400">{commitsInsights.length}</p>
        </div>
        
        <div className="card-glow bg-dark-50 rounded-xl p-4 border border-cyan-500/20">
          <div className="flex items-center justify-between mb-2">
            <span className="text-gray-400 text-sm">Analytics</span>
            <div className="bg-cyan-500/20 p-2 rounded-lg">
              <TrendingUp className="w-4 h-4 text-cyan-400" />
            </div>
          </div>
          <p className="text-3xl font-bold text-cyan-400">{analyticsInsights.length}</p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
        <button onClick={() => handleGenerateInsights('dashboard')} disabled={generating === 'dashboard'} className="btn-neon py-4 flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed">
          {generating === 'dashboard' ? (<><Loader2 className="w-5 h-5 animate-spin" /><span>Generating...</span></>) : (<><Calendar className="w-5 h-5" /><span>Dashboard</span></>)}
        </button>
        
        <button onClick={() => handleGenerateInsights('commits')} disabled={generating === 'commits'} className="btn-neon py-4 flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed">
          {generating === 'commits' ? (<><Loader2 className="w-5 h-5 animate-spin" /><span>Generating...</span></>) : (<><TrendingUp className="w-5 h-5" /><span>Commits</span></>)}
        </button>
        
        <button onClick={() => handleGenerateInsights('prs')} disabled={generating === 'prs'} className="btn-neon py-4 flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed">
          {generating === 'prs' ? (<><Loader2 className="w-5 h-5 animate-spin" /><span>Generating...</span></>) : (<><TrendingUp className="w-5 h-5" /><span>Pull Requests</span></>)}
        </button>
        
        <button onClick={() => handleGenerateInsights('analytics')} disabled={generating === 'analytics'} className="btn-neon py-4 flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed">
          {generating === 'analytics' ? (<><Loader2 className="w-5 h-5 animate-spin" /><span>Generating...</span></>) : (<><TrendingUp className="w-5 h-5" /><span>Analytics</span></>)}
        </button>
      </div>

      <div className="flex flex-wrap gap-2 mb-6">
        {['all', 'dashboard', 'commits', 'prs', 'analytics'].map((tab) => (
          <button key={tab} onClick={() => setActiveTab(tab as any)} className={'px-6 py-2 rounded-lg font-medium transition-all ' + (activeTab === tab ? 'bg-neon-500 text-dark-50 shadow-neon' : 'bg-dark-50/50 text-gray-400 hover:bg-dark-50 hover:text-gray-300')}>
            {tab.charAt(0).toUpperCase() + tab.slice(1)}
          </button>
        ))}
      </div>

      {filteredInsights.length === 0 ? (
        <div className="text-center py-16 card-glow bg-dark-50 rounded-xl border border-gray-700">
          <div className="flex flex-col items-center gap-4">
            <div className="bg-neon-500/10 p-6 rounded-full">
              <TrendingUp className="w-12 h-12 text-neon-500" />
            </div>
            <h3 className="text-xl font-bold text-white">No Insights Yet</h3>
            <p className="text-gray-400 max-w-md">
              Generate your first AI-powered insights by clicking one of the buttons above. Make sure you have visited the respective pages first.
            </p>
          </div>
        </div>
      ) : (
        <div className="grid gap-6">
          {filteredInsights.map((insight) => (
            <div key={insight.id} className="card-glow bg-dark-50 rounded-xl p-6 border border-neon-500/20 hover:border-neon-500/40 transition-all group">
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-center gap-3">
                  <div className="bg-neon-500/20 p-3 rounded-lg">
                    <TrendingUp className="w-5 h-5 text-neon-500" />
                  </div>
                  <div>
                    <h3 className="text-lg font-bold text-white">{(insight as any).category} Analysis</h3>
                    <p className="text-sm text-gray-400">{new Date(insight.created_at).toLocaleDateString()} at {new Date(insight.created_at).toLocaleTimeString()}</p>
                  </div>
                </div>
                
                {insight.email_sent && (
                  <span className="px-3 py-1 bg-neon-500/10 text-neon-400 text-xs rounded-full border border-neon-500/30 flex items-center gap-1">
                    <TrendingUp className="w-3 h-3" />Email Sent
                  </span>
                )}
              </div>

              <div className="mt-4">
                <div className="bg-gradient-to-br from-gray-900/50 to-gray-800/30 rounded-lg p-6 border border-gray-700/50 backdrop-blur-sm">
                  <div className="space-y-2">
                    {formatAIResponse(insight.ai_response)}
                  </div>
                </div>
              </div>

              <div className="mt-4 pt-4 border-t border-gray-700 flex items-center justify-between">
                <span className="text-xs text-gray-500">ID: {insight.id.slice(0, 8)}...</span>
                <span className="text-xs text-gray-500">Type: {insight.insight_type}</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </DashboardLayout>
  );
};

export default Insights;
