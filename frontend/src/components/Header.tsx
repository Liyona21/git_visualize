import { useAuth } from '../contexts/AuthContext';

interface HeaderProps {
  title: string;
  subtitle?: string;
}

const Header = ({ title, subtitle }: HeaderProps) => {
  const { user } = useAuth();

  return (
    <header className="glass sticky top-0 z-40 backdrop-blur-xl border-b border-neon-900/20">
      <div className="px-6 py-4">
        <div className="flex items-center justify-between">
          {/* Title section with glow effect */}
          <div className="space-y-1">
            <h1 className="text-3xl font-bold text-gradient drop-shadow-lg">
              {title}
            </h1>
            {subtitle && (
              <p className="text-sm text-gray-400 font-light tracking-wide flex items-center space-x-2">
                <span className="w-1 h-1 rounded-full bg-neon-500 animate-pulse" />
                <span>{subtitle}</span>
              </p>
            )}
          </div>

          {/* User profile with enhanced design */}
          <div className="flex items-center space-x-4">
            <div className="hidden sm:flex items-center space-x-3 px-4 py-2 rounded-xl bg-dark-100/50 border border-neon-900/20 hover:border-neon-700/40 transition-all duration-300 group cursor-pointer">
              <div className="text-right">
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
            </div>
          </div>
        </div>
      </div>
    </header>
  );
};

export default Header;
