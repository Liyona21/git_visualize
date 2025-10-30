import { useState, useEffect, useRef } from 'react';
import { GitPullRequest, GitBranch, Calendar, Clock, Loader2, Search, CheckCircle2, XCircle, GitMerge } from 'lucide-react';
import DashboardLayout from '../components/DashboardLayout';
import { dashboardAPI } from '../services/api';

interface PullRequestData {
  id: number;
  number: number;
  title: string;
  state: string;
  created_at: string;
  updated_at: string;
  closed_at?: string;
  merged_at?: string;
  repo_name: string;
  url?: string;
}

const PullRequests = () => {
  const [pullRequests, setPullRequests] = useState<PullRequestData[]>([]);
  const [filteredPRs, setFilteredPRs] = useState<PullRequestData[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedRepo, setSelectedRepo] = useState<string>('all');
  const [selectedState, setSelectedState] = useState<string>('all');
  
  const hasFetchedRef = useRef(false);

  useEffect(() => {
    if (hasFetchedRef.current) return;
    hasFetchedRef.current = true;

    const fetchPullRequests = async () => {
      try {
        setLoading(true);
        setError(null);
        
        console.log('🔄 Fetching pull requests...');
        const data = await dashboardAPI.getPullRequests();
        console.log('✅ Pull requests received:', data);
        
        // Backend returns { pull_requests: [...] }, extract the array
        const prsArray = (data as any).pull_requests || data;
        setPullRequests(prsArray);
        setFilteredPRs(prsArray);
      } catch (err: any) {
        console.error('❌ Failed to fetch pull requests:', err);
        setError(err.message || 'Failed to load pull requests');
      } finally {
        setLoading(false);
      }
    };

    fetchPullRequests();
  }, []);

  // Filter pull requests
  useEffect(() => {
    let filtered = pullRequests;

    // Filter by repository
    if (selectedRepo !== 'all') {
      filtered = filtered.filter(pr => pr.repo_name === selectedRepo);
    }

    // Filter by state
    if (selectedState !== 'all') {
      filtered = filtered.filter(pr => pr.state === selectedState);
    }

    // Filter by search query
    if (searchQuery) {
      filtered = filtered.filter(pr => 
        pr.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
        pr.repo_name.toLowerCase().includes(searchQuery.toLowerCase())
      );
    }

    setFilteredPRs(filtered);
  }, [searchQuery, selectedRepo, selectedState, pullRequests]);

  // Get unique repositories
  const repositories = Array.from(new Set(pullRequests.map(pr => pr.repo_name))).sort();

  // Calculate stats
  const totalPRs = filteredPRs.length;
  const openPRs = filteredPRs.filter(pr => pr.state === 'open').length;
  const mergedPRs = filteredPRs.filter(pr => pr.merged_at).length;
  const closedPRs = filteredPRs.filter(pr => pr.state === 'closed' && !pr.merged_at).length;

  // Get state badge
  const getStateBadge = (pr: PullRequestData) => {
    if (pr.merged_at) {
      return (
        <span className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold bg-neon-950/50 text-neon-400 border border-neon-800/30">
          <GitMerge className="w-3.5 h-3.5" />
          Merged
        </span>
      );
    }
    if (pr.state === 'open') {
      return (
        <span className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold bg-cyber-950/50 text-cyber-400 border border-cyber-800/30">
          <CheckCircle2 className="w-3.5 h-3.5" />
          Open
        </span>
      );
    }
    return (
      <span className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold bg-red-950/50 text-red-400 border border-red-800/30">
        <XCircle className="w-3.5 h-3.5" />
        Closed
      </span>
    );
  };

  if (loading) {
    return (
      <DashboardLayout title="Pull Requests" subtitle="View all your GitHub pull requests">
        <div className="flex flex-col items-center justify-center h-64 space-y-4">
          <Loader2 className="w-12 h-12 animate-spin text-neon-500" />
          <span className="text-gray-400 font-medium animate-pulse">Loading pull requests...</span>
        </div>
      </DashboardLayout>
    );
  }

  if (error) {
    return (
      <DashboardLayout title="Pull Requests" subtitle="View all your GitHub pull requests">
        <div className="card-glow border-red-900/30 p-8 text-center max-w-md mx-auto">
          <div className="w-16 h-16 bg-red-950/50 rounded-full flex items-center justify-center mx-auto mb-4">
            <span className="text-3xl">⚠️</span>
          </div>
          <p className="text-red-400 font-semibold text-lg mb-2">Failed to load pull requests</p>
          <p className="text-red-300/70 text-sm mb-6">{error}</p>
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

  return (
    <DashboardLayout title="Pull Requests" subtitle="View and manage all your GitHub pull requests">
      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8 animate-fade-in">
        <div className="card-glow p-6 group hover:scale-105 transition-all duration-300">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-400 uppercase tracking-wide mb-2">Total PRs</p>
              <p className="text-4xl font-bold text-gray-100 tabular-nums">{totalPRs}</p>
            </div>
            <div className="bg-cyber-950/50 p-4 rounded-2xl group-hover:scale-110 group-hover:rotate-6 transition-all shadow-cyber">
              <GitPullRequest className="w-7 h-7 text-cyber-400" />
            </div>
          </div>
          <div className="absolute bottom-0 left-0 right-0 h-1 bg-gradient-to-r from-transparent via-cyber-500/50 to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />
        </div>

        <div className="card-glow p-6 group hover:scale-105 transition-all duration-300">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-400 uppercase tracking-wide mb-2">Open</p>
              <p className="text-4xl font-bold text-neon-400 tabular-nums">{openPRs}</p>
            </div>
            <div className="bg-neon-950/50 p-4 rounded-2xl group-hover:scale-110 group-hover:rotate-6 transition-all shadow-cyber">
              <CheckCircle2 className="w-7 h-7 text-neon-400" />
            </div>
          </div>
          <div className="absolute bottom-0 left-0 right-0 h-1 bg-gradient-to-r from-transparent via-neon-500/50 to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />
        </div>

        <div className="card-glow p-6 group hover:scale-105 transition-all duration-300">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-400 uppercase tracking-wide mb-2">Merged</p>
              <p className="text-4xl font-bold text-emerald-400 tabular-nums">{mergedPRs}</p>
            </div>
            <div className="bg-emerald-950/50 p-4 rounded-2xl group-hover:scale-110 group-hover:rotate-6 transition-all shadow-cyber">
              <GitMerge className="w-7 h-7 text-emerald-400" />
            </div>
          </div>
          <div className="absolute bottom-0 left-0 right-0 h-1 bg-gradient-to-r from-transparent via-emerald-500/50 to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />
        </div>

        <div className="card-glow p-6 group hover:scale-105 transition-all duration-300">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-400 uppercase tracking-wide mb-2">Closed</p>
              <p className="text-4xl font-bold text-red-400 tabular-nums">{closedPRs}</p>
            </div>
            <div className="bg-red-950/50 p-4 rounded-2xl group-hover:scale-110 group-hover:rotate-6 transition-all shadow-cyber">
              <XCircle className="w-7 h-7 text-red-400" />
            </div>
          </div>
          <div className="absolute bottom-0 left-0 right-0 h-1 bg-gradient-to-r from-transparent via-red-500/50 to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />
        </div>
      </div>

      {/* Filters */}
      <div className="card-glow p-6 mb-8 animate-slide-up">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {/* Search */}
          <div className="relative group">
            <Search className="absolute left-4 top-1/2 transform -translate-y-1/2 text-gray-500 w-5 h-5 group-hover:text-neon-400 transition-colors" />
            <input
              type="text"
              placeholder="Search pull requests..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-12 pr-4 py-3 bg-dark-100 border border-neon-900/30 rounded-xl text-gray-100 placeholder-gray-500 focus:border-neon-600/50 focus:ring-2 focus:ring-neon-600/20 transition-all outline-none"
            />
          </div>

          {/* Repository Filter */}
          <div className="relative group">
            <GitBranch className="absolute left-4 top-1/2 transform -translate-y-1/2 text-gray-500 w-5 h-5 group-hover:text-neon-400 transition-colors pointer-events-none z-10" />
            <select
              value={selectedRepo}
              onChange={(e) => setSelectedRepo(e.target.value)}
              className="w-full pl-12 pr-10 py-3 bg-dark-100 border border-neon-900/30 rounded-xl text-gray-100 focus:border-neon-600/50 focus:ring-2 focus:ring-neon-600/20 transition-all outline-none appearance-none cursor-pointer"
            >
              <option value="all" className="bg-dark-50">All Repositories</option>
              {repositories.map(repo => (
                <option key={repo} value={repo} className="bg-dark-50">
                  {repo} ({pullRequests.filter(pr => pr.repo_name === repo).length})
                </option>
              ))}
            </select>
            <div className="absolute right-4 top-1/2 transform -translate-y-1/2 pointer-events-none text-gray-500">
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
              </svg>
            </div>
          </div>

          {/* State Filter */}
          <div className="relative group">
            <GitPullRequest className="absolute left-4 top-1/2 transform -translate-y-1/2 text-gray-500 w-5 h-5 group-hover:text-neon-400 transition-colors pointer-events-none z-10" />
            <select
              value={selectedState}
              onChange={(e) => setSelectedState(e.target.value)}
              className="w-full pl-12 pr-10 py-3 bg-dark-100 border border-neon-900/30 rounded-xl text-gray-100 focus:border-neon-600/50 focus:ring-2 focus:ring-neon-600/20 transition-all outline-none appearance-none cursor-pointer"
            >
              <option value="all" className="bg-dark-50">All States</option>
              <option value="open" className="bg-dark-50">Open ({pullRequests.filter(pr => pr.state === 'open').length})</option>
              <option value="closed" className="bg-dark-50">Closed ({pullRequests.filter(pr => pr.state === 'closed').length})</option>
            </select>
            <div className="absolute right-4 top-1/2 transform -translate-y-1/2 pointer-events-none text-gray-500">
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
              </svg>
            </div>
          </div>
        </div>
      </div>

      {/* Pull Requests List */}
      <div className="card-glow animate-slide-up animation-delay-200">
        <div className="p-6 border-b border-neon-900/20">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-bold text-gray-100 flex items-center space-x-2">
              <div className="w-1.5 h-6 bg-gradient-to-b from-neon-500 to-cyber-500 rounded-full" />
              <span>Pull Requests</span>
            </h2>
            <div className="px-4 py-2 bg-neon-950/30 border border-neon-800/30 rounded-lg">
              <span className="text-sm font-mono text-neon-400">{filteredPRs.length} PRs</span>
            </div>
          </div>
        </div>

        <div className="divide-y divide-neon-900/20">
          {filteredPRs.length > 0 ? (
            filteredPRs.map((pr, index) => (
              <div 
                key={pr.id} 
                className="group p-6 hover:bg-neon-950/20 transition-all duration-300"
                style={{ animationDelay: `${index * 50}ms` }}
              >
                <div className="flex items-start justify-between gap-4">
                  <div className="flex-1 min-w-0">
                    <div className="flex items-start gap-3 mb-3">
                      <div className="mt-1 p-2 bg-cyber-950/50 rounded-lg group-hover:bg-cyber-900/50 transition-colors">
                        <GitPullRequest className="w-5 h-5 text-cyber-400 flex-shrink-0" />
                      </div>
                      <div className="flex-1 min-w-0">
                        <h3 className="text-base font-medium text-gray-100 group-hover:text-cyber-400 transition-colors leading-relaxed mb-2">
                          {pr.title}
                        </h3>
                        {getStateBadge(pr)}
                      </div>
                    </div>
                    
                    <div className="flex flex-wrap items-center gap-4 ml-12 text-sm text-gray-500">
                      <div className="flex items-center gap-2 bg-dark-100/50 px-3 py-1.5 rounded-lg">
                        <GitBranch className="w-4 h-4 text-neon-500" />
                        <span className="font-medium text-gray-300">{pr.repo_name}</span>
                      </div>
                      
                      <div className="flex items-center gap-2 bg-dark-100/50 px-3 py-1.5 rounded-lg">
                        <span className="text-gray-500 font-mono">#{pr.number}</span>
                      </div>

                      <div className="flex items-center gap-2 bg-dark-100/50 px-3 py-1.5 rounded-lg">
                        <Calendar className="w-4 h-4 text-cyber-500" />
                        <span className="font-mono">Created {new Date(pr.created_at).toLocaleDateString('en-US', {
                          month: 'short',
                          day: 'numeric',
                          year: 'numeric'
                        })}</span>
                      </div>

                      {pr.merged_at && (
                        <div className="flex items-center gap-2 bg-emerald-950/30 px-3 py-1.5 rounded-lg text-emerald-400">
                          <GitMerge className="w-4 h-4" />
                          <span className="font-mono">Merged {new Date(pr.merged_at).toLocaleDateString('en-US', {
                            month: 'short',
                            day: 'numeric'
                          })}</span>
                        </div>
                      )}

                      {pr.closed_at && !pr.merged_at && (
                        <div className="flex items-center gap-2 bg-red-950/30 px-3 py-1.5 rounded-lg text-red-400">
                          <Clock className="w-4 h-4" />
                          <span className="font-mono">Closed {new Date(pr.closed_at).toLocaleDateString('en-US', {
                            month: 'short',
                            day: 'numeric'
                          })}</span>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </div>
            ))
          ) : (
            <div className="p-16 text-center">
              <div className="w-20 h-20 bg-dark-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <GitPullRequest className="w-10 h-10 text-gray-600" />
              </div>
              <p className="text-lg font-medium text-gray-400 mb-2">No pull requests found</p>
              <p className="text-sm text-gray-600">Try adjusting your search or filters</p>
            </div>
          )}
        </div>
      </div>
    </DashboardLayout>
  );
};

export default PullRequests;
