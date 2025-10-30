import { Github, TrendingUp, GitBranch, BarChart3, Sparkles } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { useEffect } from 'react';

const Login = () => {
  const navigate = useNavigate();
  const { login, isAuthenticated, isLoading } = useAuth();

  // Redirect if already authenticated
  useEffect(() => {
    if (isAuthenticated && !isLoading) {
      navigate('/dashboard');
    }
  }, [isAuthenticated, isLoading, navigate]);

  const handleGitHubLogin = () => {
    login(); // This will redirect to GitHub OAuth
  };

  return (
    <div className="min-h-screen bg-black flex items-center justify-center p-4 relative overflow-hidden">
      {/* Animated background elements */}
      <div className="absolute inset-0 grid-bg opacity-30" />
      <div className="absolute inset-0 overflow-hidden">
        <div className="absolute -top-40 -right-40 w-96 h-96 bg-neon-500/10 rounded-full filter blur-3xl animate-pulse-slow"></div>
        <div className="absolute -bottom-40 -left-40 w-96 h-96 bg-cyber-500/10 rounded-full filter blur-3xl animate-pulse-slow animation-delay-2000"></div>
        <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 w-96 h-96 bg-neon-600/5 rounded-full filter blur-3xl animate-pulse-slow animation-delay-4000"></div>
      </div>

      <div className="w-full max-w-6xl mx-auto grid lg:grid-cols-2 gap-12 items-center relative z-10">
        {/* Left side - Branding and features */}
        <div className="text-white space-y-10 px-4">
          <div className="space-y-6">
            <div className="flex items-center space-x-4">
              <div className="bg-gradient-to-br from-neon-500 to-cyber-600 p-4 rounded-2xl shadow-neon animate-float">
                <GitBranch className="w-10 h-10 text-black" />
              </div>
              <div>
                <h1 className="text-6xl font-bold text-gradient drop-shadow-lg">
                  Commityze
                </h1>
                <p className="text-xs font-mono text-neon-400 mt-1">v2.0.0-pro</p>
              </div>
            </div>
            <p className="text-xl text-gray-300 leading-relaxed">
              Transform your GitHub activity into actionable insights with AI-powered analytics
            </p>
          </div>

          <div className="space-y-4">
            <div className="group flex items-start space-x-4 card-glow p-5 hover:scale-105 transition-all duration-300">
              <div className="bg-neon-950/50 p-3 rounded-xl mt-1 group-hover:bg-neon-900/50 transition-colors shadow-cyber">
                <TrendingUp className="w-6 h-6 text-neon-400" />
              </div>
              <div>
                <h3 className="font-bold text-lg mb-1 text-gray-100 group-hover:text-neon-400 transition-colors">Track Your Progress</h3>
                <p className="text-gray-400 text-sm">Monitor commits, PRs, and code patterns in real-time</p>
              </div>
            </div>

            <div className="group flex items-start space-x-4 card-glow p-5 hover:scale-105 transition-all duration-300">
              <div className="bg-cyber-950/50 p-3 rounded-xl mt-1 group-hover:bg-cyber-900/50 transition-colors shadow-cyber">
                <Sparkles className="w-6 h-6 text-cyber-400" />
              </div>
              <div>
                <h3 className="font-bold text-lg mb-1 text-gray-100 group-hover:text-cyber-400 transition-colors">AI-Powered Insights</h3>
                <p className="text-gray-400 text-sm">Get personalized recommendations to improve your workflow</p>
              </div>
            </div>

            <div className="group flex items-start space-x-4 card-glow p-5 hover:scale-105 transition-all duration-300">
              <div className="bg-emerald-950/50 p-3 rounded-xl mt-1 group-hover:bg-emerald-900/50 transition-colors shadow-cyber">
                <BarChart3 className="w-6 h-6 text-emerald-400" />
              </div>
              <div>
                <h3 className="font-bold text-lg mb-1 text-gray-100 group-hover:text-emerald-400 transition-colors">Beautiful Visualizations</h3>
                <p className="text-gray-400 text-sm">Understand your coding patterns through interactive charts</p>
              </div>
            </div>
          </div>
        </div>

        {/* Right side - Login card */}
        <div className="px-4">
          <div className="glass p-10 shadow-cyber-lg rounded-3xl border-neon-900/30 hover:border-neon-700/50 transition-all duration-500 animate-scale-in">
            <div className="text-center space-y-8">
              <div className="space-y-3">
                <h2 className="text-4xl font-bold text-gradient drop-shadow-lg">Welcome Back</h2>
                <p className="text-gray-400 text-lg">Sign in to continue your journey</p>
              </div>

              <div className="space-y-5">
                <button
                  onClick={handleGitHubLogin}
                  disabled={isLoading}
                  className="btn-neon w-full py-5 flex items-center justify-center space-x-3 text-lg disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <Github className="w-7 h-7" />
                  <span>{isLoading ? 'Loading...' : 'Continue with GitHub'}</span>
                </button>
                
                <p className="text-center text-sm text-gray-500">
                  Sign in with your GitHub account to access your personalized analytics dashboard
                </p>
              </div>

              <div className="pt-8 border-t border-neon-900/20">
                <p className="text-sm text-gray-500">
                  By signing in, you agree to our{' '}
                  <a href="#" className="text-neon-400 hover:text-neon-300 underline font-medium">
                    Terms of Service
                  </a>{' '}
                  and{' '}
                  <a href="#" className="text-neon-400 hover:text-neon-300 underline font-medium">
                    Privacy Policy
                  </a>
                </p>
              </div>
            </div>
          </div>

          <div className="mt-8 text-center">
            <p className="text-gray-500 text-sm flex items-center justify-center space-x-2">
              <span className="text-neon-400 text-lg">🔒</span>
              <span>Your data is secure and never shared with third parties</span>
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Login;
