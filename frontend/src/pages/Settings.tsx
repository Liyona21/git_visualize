import { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { userAPI, notificationAPI } from '../services/api';
import DashboardLayout from '../components/DashboardLayout';
import { CheckCircle2, XCircle, Mail, User, Loader2, Send } from 'lucide-react';
import type { ProfileUpdateRequest } from '../types';

const Settings = () => {
  const { user, refreshUser } = useAuth();
  const [activeTab, setActiveTab] = useState<'profile' | 'notifications'>('profile');
  
  // Profile state
  const [username, setUsername] = useState(user?.username || '');
  const [email, setEmail] = useState(user?.email || '');
  const [profileLoading, setProfileLoading] = useState(false);
  const [profileMessage, setProfileMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);
  
  // Email verification state
  const [emailSending, setEmailSending] = useState(false);
  const [emailMessage, setEmailMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);
  
  // Email notification state
  const [testLoading, setTestLoading] = useState<string | null>(null);
  const [testMessage, setTestMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);

  // Update local state when user changes
  useEffect(() => {
    if (user) {
      setUsername(user.username);
      setEmail(user.email);
    }
  }, [user]);

  // Handle profile update
  const handleProfileUpdate = async (e: React.FormEvent) => {
    e.preventDefault();
    setProfileLoading(true);
    setProfileMessage(null);

    try {
      const updateData: ProfileUpdateRequest = {};
      if (username !== user?.username) updateData.username = username;
      if (email !== user?.email) updateData.email = email;

      if (Object.keys(updateData).length === 0) {
        setProfileMessage({ type: 'error', text: 'No changes to save' });
        setProfileLoading(false);
        return;
      }

      await userAPI.updateProfile(updateData);
      await refreshUser();
      setProfileMessage({ type: 'success', text: 'Profile updated successfully!' });
    } catch (error: any) {
      setProfileMessage({ type: 'error', text: error.message || 'Failed to update profile' });
    } finally {
      setProfileLoading(false);
    }
  };

  // Handle email confirmation send
  const handleSendConfirmation = async () => {
    setEmailSending(true);
    setEmailMessage(null);

    try {
      const response = await userAPI.sendConfirmationEmail();
      setEmailMessage({ type: 'success', text: response.message });
    } catch (error: any) {
      setEmailMessage({ type: 'error', text: error.message || 'Failed to send confirmation email' });
    } finally {
      setEmailSending(false);
    }
  };

  // Handle notification preferences update
  // REMOVED - Notifications tab removed as requested

  // Handle notification preview
  const handleSendNotification = async (type: 'weekly' | 'ai_insights' | 'pr_updates' | 'commit_milestones') => {
    setTestLoading(type);
    setTestMessage(null);

    try {
      if (type === 'weekly') {
        const response = await notificationAPI.testWeeklySummary();
        setTestMessage({ type: 'success', text: response.message });
      } else {
        const response = await notificationAPI.testCustomNotification({ notification_type: type });
        setTestMessage({ type: 'success', text: response.message });
      }
    } catch (error: any) {
      setTestMessage({ type: 'error', text: error.message || 'Failed to send notification' });
    } finally {
      setTestLoading(null);
    }
  };

  if (!user) {
    return (
      <div className="flex items-center justify-center h-screen bg-black">
        <Loader2 className="w-12 h-12 animate-spin text-neon-500" />
      </div>
    );
  }

  return (
    <DashboardLayout title="Settings" subtitle="Manage your account settings and preferences">
      {/* Tabs */}
      <div className="flex space-x-2 card-glow p-2 mb-8 animate-fade-in">
        <button
          onClick={() => setActiveTab('profile')}
          className={`flex-1 px-6 py-3 rounded-xl font-semibold transition-all duration-300 flex items-center justify-center space-x-2 ${
            activeTab === 'profile'
              ? 'bg-gradient-to-r from-neon-600/20 to-cyber-600/20 text-neon-400 border border-neon-700/50 shadow-cyber'
              : 'text-gray-400 hover:text-gray-200 hover:bg-dark-100/50'
          }`}
        >
          <User className="w-5 h-5" />
          <span>Profile</span>
        </button>
        <button
          onClick={() => setActiveTab('notifications')}
          className={`flex-1 px-6 py-3 rounded-xl font-semibold transition-all duration-300 flex items-center justify-center space-x-2 ${
            activeTab === 'notifications'
              ? 'bg-gradient-to-r from-neon-600/20 to-cyber-600/20 text-neon-400 border border-neon-700/50 shadow-cyber'
              : 'text-gray-400 hover:text-gray-200 hover:bg-dark-100/50'
          }`}
        >
          <Send className="w-5 h-5" />
          <span>Email Notifications</span>
        </button>
      </div>

      {/* Profile Tab */}
      {activeTab === 'profile' && (
        <div className="card-glow p-8 animate-slide-up">
          {/* Email Verification Status */}
          <div className={`mb-8 p-6 rounded-xl border ${
            user.email_verified
              ? 'bg-neon-950/20 border-neon-800/30'
              : 'bg-yellow-950/20 border-yellow-800/30'
          }`}>
            <div className="flex items-start justify-between">
              <div className="flex items-start">
                {user.email_verified ? (
                  <CheckCircle2 className="w-6 h-6 text-neon-400 mt-0.5 mr-4 flex-shrink-0" />
                ) : (
                  <XCircle className="w-6 h-6 text-yellow-400 mt-0.5 mr-4 flex-shrink-0" />
                )}
                <div>
                  <p className="font-bold text-lg text-gray-100">
                    {user.email_verified ? 'Email Verified' : 'Email Not Verified'}
                  </p>
                  <p className="text-sm text-gray-400 mt-2">
                    {user.email_verified
                      ? 'Your email address has been confirmed.'
                      : 'Please verify your email to receive notifications.'}
                  </p>
                </div>
              </div>
              {!user.email_verified && (
                <button
                  onClick={handleSendConfirmation}
                  disabled={emailSending}
                  className="px-5 py-3 bg-yellow-600 hover:bg-yellow-700 text-black font-semibold rounded-xl transition-all disabled:opacity-50 flex items-center space-x-2 shadow-cyber hover:scale-105"
                >
                  {emailSending ? (
                    <Loader2 className="w-5 h-5 animate-spin" />
                  ) : (
                    <Mail className="w-5 h-5" />
                  )}
                  <span>Send Confirmation</span>
                </button>
              )}
            </div>
            {emailMessage && (
              <div className={`mt-4 p-3 rounded-lg text-sm font-medium ${
                emailMessage.type === 'success' 
                  ? 'bg-neon-950/30 text-neon-400 border border-neon-800/30' 
                  : 'bg-red-950/30 text-red-400 border border-red-800/30'
              }`}>
                {emailMessage.text}
              </div>
            )}
          </div>

          {/* Profile Form */}
          <form onSubmit={handleProfileUpdate}>
            <div className="space-y-6">
              <div>
                <label className="block text-sm font-semibold text-gray-300 mb-3 uppercase tracking-wide">Username</label>
                <input
                  type="text"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  className="w-full px-5 py-3 rounded-xl border border-neon-900/30 bg-dark-100 text-gray-100 focus:ring-2 focus:ring-neon-600/20 focus:border-neon-600/50 transition-all outline-none"
                  required
                />
              </div>

              <div>
                <label className="block text-sm font-semibold text-gray-300 mb-3 uppercase tracking-wide">Email</label>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full px-5 py-3 rounded-xl border border-neon-900/30 bg-dark-100 text-gray-100 focus:ring-2 focus:ring-neon-600/20 focus:border-neon-600/50 transition-all outline-none"
                  required
                />
              </div>

              <div>
                <label className="block text-sm font-semibold text-gray-300 mb-3 uppercase tracking-wide">GitHub Username</label>
                <input
                  type="text"
                  value={user.github_username}
                  disabled
                  className="w-full px-5 py-3 rounded-xl border border-neon-900/30 bg-dark-200/50 text-gray-500 cursor-not-allowed"
                />
                <p className="text-xs text-gray-500 mt-2 font-mono">GitHub username cannot be changed</p>
              </div>
            </div>

            {profileMessage && (
              <div className={`mt-6 p-4 rounded-xl font-medium ${
                profileMessage.type === 'success'
                  ? 'bg-neon-950/30 text-neon-400 border border-neon-800/30'
                  : 'bg-red-950/30 text-red-400 border border-red-800/30'
              }`}>
                {profileMessage.text}
              </div>
            )}

            <div className="mt-8">
              <button
                type="submit"
                disabled={profileLoading}
                className="btn-neon flex items-center space-x-2"
              >
                {profileLoading && <Loader2 className="w-5 h-5 animate-spin" />}
                <span>Save Changes</span>
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Email Notifications Tab */}
      {activeTab === 'notifications' && (
        <div className="card-glow p-8 animate-slide-up">
          <div className="mb-8">
            <h2 className="text-2xl font-bold text-gradient mb-3">Email Notification Templates</h2>
            <p className="text-gray-400 leading-relaxed">
              Preview and send notification emails to your inbox. These are the same templates sent automatically based on your activity.
            </p>
          </div>

          {testMessage && (
            <div className={`mb-6 p-4 rounded-xl font-medium ${
              testMessage.type === 'success'
                ? 'bg-neon-950/30 text-neon-400 border border-neon-800/30'
                : 'bg-red-950/30 text-red-400 border border-red-800/30'
            }`}>
              {testMessage.text}
            </div>
          )}

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <button
              onClick={() => handleSendNotification('weekly')}
              disabled={testLoading !== null}
              className="group p-6 border-2 border-neon-900/30 rounded-xl hover:bg-neon-950/20 hover:border-neon-700/50 transition-all disabled:opacity-50 text-left hover:scale-105 duration-300"
            >
              <div className="flex items-center justify-between mb-4">
                <span className="text-4xl">📊</span>
                {testLoading === 'weekly' && <Loader2 className="w-5 h-5 animate-spin text-neon-400" />}
              </div>
              <h3 className="font-bold text-lg text-gray-100 mb-2 group-hover:text-neon-400 transition-colors">Weekly Activity Summary</h3>
              <p className="text-sm text-gray-400">Comprehensive overview of your weekly development activity</p>
            </button>

            <button
              onClick={() => handleSendNotification('ai_insights')}
              disabled={testLoading !== null}
              className="group p-6 border-2 border-cyber-900/30 rounded-xl hover:bg-cyber-950/20 hover:border-cyber-700/50 transition-all disabled:opacity-50 text-left hover:scale-105 duration-300"
            >
              <div className="flex items-center justify-between mb-4">
                <span className="text-4xl">🤖</span>
                {testLoading === 'ai_insights' && <Loader2 className="w-5 h-5 animate-spin text-cyber-400" />}
              </div>
              <h3 className="font-bold text-lg text-gray-100 mb-2 group-hover:text-cyber-400 transition-colors">AI-Powered Insights</h3>
              <p className="text-sm text-gray-400">Personalized recommendations and productivity insights</p>
            </button>

            <button
              onClick={() => handleSendNotification('pr_updates')}
              disabled={testLoading !== null}
              className="group p-6 border-2 border-emerald-900/30 rounded-xl hover:bg-emerald-950/20 hover:border-emerald-700/50 transition-all disabled:opacity-50 text-left hover:scale-105 duration-300"
            >
              <div className="flex items-center justify-between mb-4">
                <span className="text-4xl">🔔</span>
                {testLoading === 'pr_updates' && <Loader2 className="w-5 h-5 animate-spin text-emerald-400" />}
              </div>
              <h3 className="font-bold text-lg text-gray-100 mb-2 group-hover:text-emerald-400 transition-colors">Pull Request Updates</h3>
              <p className="text-sm text-gray-400">Notifications for PR reviews, merges, and comments</p>
            </button>

            <button
              onClick={() => handleSendNotification('commit_milestones')}
              disabled={testLoading !== null}
              className="group p-6 border-2 border-blue-900/30 rounded-xl hover:bg-blue-950/20 hover:border-blue-700/50 transition-all disabled:opacity-50 text-left hover:scale-105 duration-300"
            >
              <div className="flex items-center justify-between mb-4">
                <span className="text-4xl">🎯</span>
                {testLoading === 'commit_milestones' && <Loader2 className="w-5 h-5 animate-spin text-blue-400" />}
              </div>
              <h3 className="font-bold text-lg text-gray-100 mb-2 group-hover:text-blue-400 transition-colors">Achievement Milestones</h3>
              <p className="text-sm text-gray-400">Celebrate your coding milestones and achievements</p>
            </button>
          </div>

          <div className="mt-8 p-6 bg-neon-950/20 border border-neon-800/30 rounded-xl">
            <p className="text-sm text-gray-300 flex items-center space-x-2">
              <Mail className="w-5 h-5 text-neon-400 flex-shrink-0" />
              <span>
                <strong className="text-neon-400">Delivery:</strong> Notifications will be sent to <strong className="text-gray-100">{user.email}</strong>
                {!user.email_verified && <span className="text-yellow-400 ml-2">(Please verify your email first)</span>}
              </span>
            </p>
          </div>
        </div>
      )}
    </DashboardLayout>
  );
};

export default Settings;
