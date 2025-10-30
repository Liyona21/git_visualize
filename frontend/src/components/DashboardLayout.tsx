import { ReactNode } from 'react';
import { Link } from 'react-router-dom';
import Sidebar from './Sidebar';
import { useAuth } from '../contexts/AuthContext';

interface DashboardLayoutProps {
  children: ReactNode;
  title?: string;
  subtitle?: string;
}

const DashboardLayout = ({ children }: DashboardLayoutProps) => {
  const { user } = useAuth();

  return (
    <div className="flex h-screen bg-black overflow-hidden">
      <Sidebar />
      <div className="flex-1 flex flex-col overflow-hidden relative">
        {/* Animated background */}
        <div className="absolute inset-0 grid-bg opacity-40" />
        <div className="absolute top-0 right-0 w-96 h-96 bg-neon-500/5 rounded-full blur-3xl animate-pulse-slow" />
        <div className="absolute bottom-0 left-0 w-96 h-96 bg-cyber-500/5 rounded-full blur-3xl animate-pulse-slow animation-delay-2000" />
        
        {/* Content */}
        <div className="relative z-10 flex-1 flex flex-col overflow-hidden">
          {/* Top Bar with User Profile Only */}
          <div className="glass backdrop-blur-xl border-b border-neon-900/20 px-6 py-4">
            <div className="flex items-center justify-end max-w-[1600px] mx-auto w-full">
              {/* User Profile - Clickable to navigate to Settings */}
              <Link to="/settings" className="flex items-center space-x-3 px-4 py-2 rounded-xl bg-dark-100/50 border border-neon-900/20 hover:border-neon-700/40 transition-all duration-300 group">
                <div className="text-right hidden sm:block">
                  <p className="text-sm font-semibold text-gray-100 group-hover:text-neon-400 transition-colors">
                    {user?.username || 'Developer'}
                  </p>
                  <p className="text-xs text-gray-500 font-mono">Pro Member</p>
                </div>
                
                <div className="relative">
                  {user?.avatar_url ? (
                    <img 
                      src={user.avatar_url} 
                      alt={user.username} 
                      className="w-10 h-10 rounded-full border-2 border-neon-500 shadow-neon group-hover:scale-110 transition-transform duration-300"
                    />
                  ) : (
                    <div className="w-10 h-10 rounded-full bg-gradient-to-br from-neon-500 to-cyber-600 flex items-center justify-center text-black font-bold shadow-neon group-hover:scale-110 transition-transform duration-300">
                      {user?.username?.charAt(0).toUpperCase() || 'U'}
                    </div>
                  )}
                  {/* Online status indicator */}
                  <div className="absolute bottom-0 right-0 w-3 h-3 bg-neon-500 rounded-full border-2 border-dark-50 animate-pulse" />
                </div>
              </Link>
            </div>
          </div>

          <main className="flex-1 overflow-y-auto">
            <div className="p-6 max-w-[1600px] mx-auto">
              {children}
            </div>
          </main>
        </div>
      </div>
    </div>
  );
};

export default DashboardLayout;
