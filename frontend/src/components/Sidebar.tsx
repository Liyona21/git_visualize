import { Home, BarChart3, Sparkles, Settings, LogOut, GitPullRequest, GitCommit } from 'lucide-react';
import { Link, useLocation } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

const Sidebar = () => {
  const location = useLocation();
  const { logout } = useAuth();

  const menuItems = [
    { icon: Home, label: 'Dashboard', path: '/dashboard' },
    { icon: BarChart3, label: 'Analytics', path: '/analytics' },
    { icon: Sparkles, label: 'AI Insights', path: '/insights' },
    { icon: GitCommit, label: 'Commits', path: '/commits' },
    { icon: GitPullRequest, label: 'Pull Requests', path: '/pull-requests' },
  ];

  const isActive = (path: string) => location.pathname === path;

  const handleLogout = () => {
    logout();
  };

  return (
    <aside className="w-64 bg-dark-50 min-h-screen flex flex-col border-r border-neon-900/20 relative overflow-hidden">
      {/* Animated background gradient */}
      <div className="absolute inset-0 bg-gradient-to-b from-neon-950/20 via-transparent to-cyber-950/20 pointer-events-none" />
      <div className="absolute top-0 right-0 w-32 h-32 bg-neon-500/5 rounded-full blur-3xl animate-pulse-slow" />
      <div className="absolute bottom-0 left-0 w-32 h-32 bg-cyber-500/5 rounded-full blur-3xl animate-pulse-slow animation-delay-2000" />
      
      {/* Logo */}
      <div className="relative p-6 border-b border-neon-900/20">
        <Link to="/dashboard" className="flex items-center space-x-3 group">
          <div className="bg-gradient-to-br from-neon-500 to-cyber-600 p-2.5 rounded-xl group-hover:scale-110 group-hover:rotate-3 transition-all duration-300 shadow-neon">
            <GitCommit className="w-6 h-6 text-black" />
          </div>
          <span className="text-2xl font-bold text-gradient">
            Commityze
          </span>
        </Link>
        <div className="mt-2 text-xs text-neon-500/60 font-mono">v2.0.0-pro</div>
      </div>

      {/* Navigation */}
      <nav className="relative flex-1 p-4 space-y-1.5">
        {menuItems.map((item) => {
          const Icon = item.icon;
          const active = isActive(item.path);
          
          return (
            <Link
              key={item.path}
              to={item.path}
              className={`
                group relative flex items-center space-x-3 px-4 py-3.5 rounded-xl transition-all duration-300
                ${active 
                  ? 'bg-gradient-to-r from-neon-600/20 to-cyber-600/20 text-neon-400 shadow-cyber border border-neon-600/30' 
                  : 'text-gray-400 hover:text-neon-400 hover:bg-neon-950/30 border border-transparent hover:border-neon-900/30'
                }
              `}
            >
              {/* Active indicator glow */}
              {active && (
                <div className="absolute inset-0 bg-gradient-to-r from-neon-600/10 to-cyber-600/10 rounded-xl blur-sm" />
              )}
              
              <div className={`
                relative p-2 rounded-lg transition-all duration-300
                ${active 
                  ? 'bg-neon-600/20 text-neon-400 shadow-neon' 
                  : 'bg-dark-100/50 group-hover:bg-neon-900/20 group-hover:text-neon-500'
                }
              `}>
                <Icon className="w-5 h-5" />
              </div>
              <span className="relative font-medium tracking-wide">{item.label}</span>
              
              {/* Hover glow effect */}
              <div className={`
                absolute right-2 w-1.5 h-1.5 rounded-full transition-all duration-300
                ${active 
                  ? 'bg-neon-400 shadow-neon animate-pulse' 
                  : 'bg-transparent group-hover:bg-neon-600'
                }
              `} />
            </Link>
          );
        })}
      </nav>

      {/* Bottom section */}
      <div className="relative p-4 space-y-1.5 border-t border-neon-900/20">
        <Link
          to="/settings"
          className={`
            group relative flex items-center space-x-3 px-4 py-3.5 rounded-xl transition-all duration-300
            ${isActive('/settings')
              ? 'bg-gradient-to-r from-neon-600/20 to-cyber-600/20 text-neon-400 shadow-cyber border border-neon-600/30'
              : 'text-gray-400 hover:text-neon-400 hover:bg-neon-950/30 border border-transparent hover:border-neon-900/30'
            }
          `}
        >
          <div className={`
            relative p-2 rounded-lg transition-all duration-300
            ${isActive('/settings')
              ? 'bg-neon-600/20 text-neon-400 shadow-neon' 
              : 'bg-dark-100/50 group-hover:bg-neon-900/20 group-hover:text-neon-500'
            }
          `}>
            <Settings className="w-5 h-5" />
          </div>
          <span className="relative font-medium tracking-wide">Settings</span>
        </Link>
        
        <button
          onClick={handleLogout}
          className="group w-full relative flex items-center space-x-3 px-4 py-3.5 rounded-xl text-gray-400 hover:text-red-400 hover:bg-red-950/20 border border-transparent hover:border-red-900/30 transition-all duration-300"
        >
          <div className="relative p-2 rounded-lg bg-dark-100/50 group-hover:bg-red-900/20 transition-all duration-300">
            <LogOut className="w-5 h-5" />
          </div>
          <span className="relative font-medium tracking-wide">Logout</span>
        </button>
      </div>
    </aside>
  );
};

export default Sidebar;
