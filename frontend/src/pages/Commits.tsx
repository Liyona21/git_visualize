import { useState, useEffect, useRef } from 'react';
import { GitCommit, GitBranch, Calendar, Code2, Plus, Minus, Loader2, FileCode, Search } from 'lucide-react';
import DashboardLayout from '../components/DashboardLayout';
import { dashboardAPI } from '../services/api';

interface CommitData {
  sha: string;
  message: string;
  author: string;
  date: string;
  additions: number;
  deletions: number;
  total_changes: number;
  repo_name: string;
  url?: string;
}

const Commits = () => {
  const [commits, setCommits] = useState<CommitData[]>([]);
  const [filteredCommits, setFilteredCommits] = useState<CommitData[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedRepo, setSelectedRepo] = useState<string>('all');
  
  const hasFetchedRef = useRef(false);

  useEffect(() => {
    if (hasFetchedRef.current) return;
    hasFetchedRef.current = true;

    const fetchCommits = async () => {
      try {
        setLoading(true);
        setError(null);
        
        console.log('🔄 Fetching commits...');
        const data = await dashboardAPI.getCommits();
        console.log('✅ Commits received:', data);
        
        // Backend returns { commits: [...] }, extract the array
        const commitsArray = (data as any).commits || data;
        setCommits(commitsArray);
        setFilteredCommits(commitsArray);
      } catch (err: any) {
        console.error('❌ Failed to fetch commits:', err);
        setError(err.message || 'Failed to load commits');
      } finally {
        setLoading(false);
      }
    };

    fetchCommits();
  }, []);

  // Filter commits based on search and repository
  useEffect(() => {
    let filtered = commits;

    // Filter by repository
    if (selectedRepo !== 'all') {
      filtered = filtered.filter(commit => commit.repo_name === selectedRepo);
    }

    // Filter by search query
    if (searchQuery) {
      filtered = filtered.filter(commit => 
        commit.message.toLowerCase().includes(searchQuery.toLowerCase()) ||
        commit.author.toLowerCase().includes(searchQuery.toLowerCase()) ||
        commit.repo_name.toLowerCase().includes(searchQuery.toLowerCase())
      );
    }

    setFilteredCommits(filtered);
  }, [searchQuery, selectedRepo, commits]);

  // Get unique repositories
  const repositories = Array.from(new Set(commits.map(c => c.repo_name))).sort();

  // Calculate stats
  const totalCommits = filteredCommits.length;
  const totalAdditions = filteredCommits.reduce((sum, c) => sum + c.additions, 0);
  const totalDeletions = filteredCommits.reduce((sum, c) => sum + c.deletions, 0);
  const totalChanges = filteredCommits.reduce((sum, c) => sum + c.total_changes, 0);

  if (loading) {
    return (
      <DashboardLayout title="Commits" subtitle="View all your GitHub commits">
        <div className="flex flex-col items-center justify-center h-64 space-y-4">
          <Loader2 className="w-12 h-12 animate-spin text-neon-500" />
          <span className="text-gray-400 font-medium animate-pulse">Loading commits...</span>
        </div>
      </DashboardLayout>
    );
  }

  if (error) {
    return (
      <DashboardLayout title="Commits" subtitle="View all your GitHub commits">
        <div className="card-glow border-red-900/30 p-8 text-center max-w-md mx-auto">
          <div className="w-16 h-16 bg-red-950/50 rounded-full flex items-center justify-center mx-auto mb-4">
            <span className="text-3xl">⚠️</span>
          </div>
          <p className="text-red-400 font-semibold text-lg mb-2">Failed to load commits</p>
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
    <DashboardLayout title="Commits" subtitle="View and analyze all your GitHub commits">
      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8 animate-fade-in">
        <div className="card-glow p-6 group hover:scale-105 transition-all duration-300">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-400 uppercase tracking-wide mb-2">Total Commits</p>
              <p className="text-4xl font-bold text-gray-100 tabular-nums">{totalCommits}</p>
            </div>
            <div className="bg-neon-950/50 p-4 rounded-2xl group-hover:scale-110 group-hover:rotate-6 transition-all shadow-cyber">
              <GitCommit className="w-7 h-7 text-neon-400" />
            </div>
          </div>
          <div className="absolute bottom-0 left-0 right-0 h-1 bg-gradient-to-r from-transparent via-neon-500/50 to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />
        </div>

        <div className="card-glow p-6 group hover:scale-105 transition-all duration-300">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-400 uppercase tracking-wide mb-2">Lines Added</p>
              <p className="text-4xl font-bold text-neon-400 tabular-nums">+{totalAdditions.toLocaleString()}</p>
            </div>
            <div className="bg-neon-950/50 p-4 rounded-2xl group-hover:scale-110 group-hover:rotate-6 transition-all shadow-cyber">
              <Plus className="w-7 h-7 text-neon-400" />
            </div>
          </div>
          <div className="absolute bottom-0 left-0 right-0 h-1 bg-gradient-to-r from-transparent via-neon-500/50 to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />
        </div>

        <div className="card-glow p-6 group hover:scale-105 transition-all duration-300">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-400 uppercase tracking-wide mb-2">Lines Deleted</p>
              <p className="text-4xl font-bold text-red-400 tabular-nums">-{totalDeletions.toLocaleString()}</p>
            </div>
            <div className="bg-red-950/50 p-4 rounded-2xl group-hover:scale-110 group-hover:rotate-6 transition-all shadow-cyber">
              <Minus className="w-7 h-7 text-red-400" />
            </div>
          </div>
          <div className="absolute bottom-0 left-0 right-0 h-1 bg-gradient-to-r from-transparent via-red-500/50 to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />
        </div>

        <div className="card-glow p-6 group hover:scale-105 transition-all duration-300">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-400 uppercase tracking-wide mb-2">Total Changes</p>
              <p className="text-4xl font-bold text-cyber-400 tabular-nums">{totalChanges.toLocaleString()}</p>
            </div>
            <div className="bg-cyber-950/50 p-4 rounded-2xl group-hover:scale-110 group-hover:rotate-6 transition-all shadow-cyber">
              <Code2 className="w-7 h-7 text-cyber-400" />
            </div>
          </div>
          <div className="absolute bottom-0 left-0 right-0 h-1 bg-gradient-to-r from-transparent via-cyber-500/50 to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />
        </div>
      </div>

      {/* Filters */}
      <div className="card-glow p-6 mb-8 animate-slide-up">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {/* Search */}
          <div className="relative group">
            <Search className="absolute left-4 top-1/2 transform -translate-y-1/2 text-gray-500 w-5 h-5 group-hover:text-neon-400 transition-colors" />
            <input
              type="text"
              placeholder="Search commits, authors, or repos..."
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
              <option value="all" className="bg-dark-50">All Repositories ({commits.length})</option>
              {repositories.map(repo => (
                <option key={repo} value={repo} className="bg-dark-50">
                  {repo} ({commits.filter(c => c.repo_name === repo).length})
                </option>
              ))}
            </select>
            <div className="absolute right-4 top-1/2 transform -translate-y-1/2 pointer-events-none text-gray-500">
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
              </svg>
            </div>
          </div>
        </div>
      </div>

      {/* Commits List */}
      <div className="card-glow animate-slide-up animation-delay-200">
        <div className="p-6 border-b border-neon-900/20">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-bold text-gray-100 flex items-center space-x-2">
              <div className="w-1.5 h-6 bg-gradient-to-b from-neon-500 to-cyber-500 rounded-full" />
              <span>Commit History</span>
            </h2>
            <div className="px-4 py-2 bg-neon-950/30 border border-neon-800/30 rounded-lg">
              <span className="text-sm font-mono text-neon-400">{filteredCommits.length} commits</span>
            </div>
          </div>
        </div>

        <div className="divide-y divide-neon-900/20">
          {filteredCommits.length > 0 ? (
            filteredCommits.map((commit, index) => (
              <div 
                key={commit.sha} 
                className="group p-6 hover:bg-neon-950/20 transition-all duration-300"
                style={{ animationDelay: `${index * 50}ms` }}
              >
                <div className="flex items-start justify-between gap-4">
                  <div className="flex-1 min-w-0">
                    <div className="flex items-start gap-3 mb-3">
                      <div className="mt-1 p-2 bg-neon-950/50 rounded-lg group-hover:bg-neon-900/50 transition-colors">
                        <GitCommit className="w-5 h-5 text-neon-400 flex-shrink-0" />
                      </div>
                      <h3 className="text-base font-medium text-gray-100 group-hover:text-neon-400 transition-colors leading-relaxed">
                        {commit.message}
                      </h3>
                    </div>
                    
                    <div className="flex flex-wrap items-center gap-4 ml-12 text-sm text-gray-500">
                      <div className="flex items-center gap-2 bg-dark-100/50 px-3 py-1.5 rounded-lg">
                        <FileCode className="w-4 h-4 text-neon-500" />
                        <span className="font-medium text-gray-300">{commit.repo_name}</span>
                      </div>
                      
                      <div className="flex items-center gap-2 bg-dark-100/50 px-3 py-1.5 rounded-lg">
                        <Calendar className="w-4 h-4 text-cyber-500" />
                        <span className="font-mono">{new Date(commit.date).toLocaleDateString('en-US', {
                          month: 'short',
                          day: 'numeric',
                          year: 'numeric',
                          hour: '2-digit',
                          minute: '2-digit'
                        })}</span>
                      </div>

                      <div className="flex items-center gap-2 bg-dark-100/50 px-3 py-1.5 rounded-lg">
                        <span className="text-gray-500">by</span>
                        <span className="font-medium text-gray-300">{commit.author}</span>
                      </div>
                    </div>
                  </div>

                  <div className="flex items-center gap-4 flex-shrink-0">
                    <div className="text-right space-y-1">
                      <div className="text-sm font-semibold text-neon-400 bg-neon-950/30 px-3 py-1 rounded-lg">
                        +{commit.additions}
                      </div>
                      <div className="text-sm font-semibold text-red-400 bg-red-950/30 px-3 py-1 rounded-lg">
                        -{commit.deletions}
                      </div>
                    </div>
                    
                    <div className="bg-dark-100/70 px-3 py-2 rounded-lg border border-neon-900/30 group-hover:border-neon-700/50 transition-colors">
                      <span className="text-xs font-mono text-gray-400 group-hover:text-neon-400 transition-colors">
                        {commit.sha.substring(0, 7)}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            ))
          ) : (
            <div className="p-16 text-center">
              <div className="w-20 h-20 bg-dark-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <GitCommit className="w-10 h-10 text-gray-600" />
              </div>
              <p className="text-lg font-medium text-gray-400 mb-2">No commits found</p>
              <p className="text-sm text-gray-600">Try adjusting your search or filters</p>
            </div>
          )}
        </div>
      </div>
    </DashboardLayout>
  );
};

export default Commits;
