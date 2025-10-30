import { useEffect, useState } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { userAPI } from '../services/api';
import { CheckCircle2, XCircle, Loader2, ArrowRight } from 'lucide-react';

export default function ConfirmEmail() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const [status, setStatus] = useState<'loading' | 'success' | 'error'>('loading');
  const [message, setMessage] = useState('');

  useEffect(() => {
    const confirmEmail = async () => {
      const token = searchParams.get('token');
      
      if (!token) {
        setStatus('error');
        setMessage('Invalid confirmation link. No token provided.');
        return;
      }

      try {
        const response = await userAPI.confirmEmail(token);
        if (response.success) {
          setStatus('success');
          setMessage(response.message || 'Email confirmed successfully!');
        } else {
          setStatus('error');
          setMessage(response.message || 'Failed to confirm email.');
        }
      } catch (error: any) {
        setStatus('error');
        setMessage(error.message || 'Failed to confirm email. The link may have expired.');
      }
    };

    confirmEmail();
  }, [searchParams]);

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-50 via-pink-50 to-blue-50 flex items-center justify-center p-4">
      <div className="max-w-md w-full">
        {/* Card */}
        <div className="bg-white rounded-2xl shadow-xl p-8">
          {/* Logo/Header */}
          <div className="text-center mb-8">
            <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-r from-purple-600 to-pink-600 rounded-full mb-4">
              <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
              </svg>
            </div>
            <h1 className="text-2xl font-bold text-gray-900">Email Confirmation</h1>
          </div>

          {/* Status Display */}
          <div className="text-center">
            {status === 'loading' && (
              <div className="py-8">
                <Loader2 className="w-16 h-16 mx-auto text-purple-600 animate-spin mb-4" />
                <p className="text-gray-600">Confirming your email address...</p>
              </div>
            )}

            {status === 'success' && (
              <div className="py-8">
                <CheckCircle2 className="w-16 h-16 mx-auto text-green-600 mb-4" />
                <h2 className="text-xl font-semibold text-gray-900 mb-2">Success!</h2>
                <p className="text-gray-600 mb-6">{message}</p>
                <button
                  onClick={() => navigate('/dashboard')}
                  className="inline-flex items-center px-6 py-3 bg-gradient-to-r from-purple-600 to-pink-600 text-white font-semibold rounded-lg hover:from-purple-700 hover:to-pink-700 transition-all"
                >
                  Go to Dashboard
                  <ArrowRight className="w-4 h-4 ml-2" />
                </button>
              </div>
            )}

            {status === 'error' && (
              <div className="py-8">
                <XCircle className="w-16 h-16 mx-auto text-red-600 mb-4" />
                <h2 className="text-xl font-semibold text-gray-900 mb-2">Confirmation Failed</h2>
                <p className="text-gray-600 mb-6">{message}</p>
                <div className="space-y-3">
                  <button
                    onClick={() => navigate('/settings')}
                    className="w-full px-6 py-3 bg-gradient-to-r from-purple-600 to-pink-600 text-white font-semibold rounded-lg hover:from-purple-700 hover:to-pink-700 transition-all"
                  >
                    Go to Settings
                  </button>
                  <button
                    onClick={() => navigate('/dashboard')}
                    className="w-full px-6 py-3 border-2 border-gray-300 text-gray-700 font-semibold rounded-lg hover:bg-gray-50 transition-all"
                  >
                    Back to Dashboard
                  </button>
                </div>
              </div>
            )}
          </div>

          {/* Footer */}
          <div className="mt-8 pt-6 border-t border-gray-200 text-center">
            <p className="text-sm text-gray-500">
              Need help? Contact support at{' '}
              <a href="mailto:support@commityze.com" className="text-purple-600 hover:underline">
                support@commityze.com
              </a>
            </p>
          </div>
        </div>

        {/* Additional Info */}
        <p className="text-center text-sm text-gray-600 mt-6">
          By confirming your email, you'll be able to receive:
        </p>
        <div className="grid grid-cols-2 gap-3 mt-3">
          <div className="bg-white bg-opacity-70 rounded-lg p-3 text-center">
            <span className="text-2xl">📊</span>
            <p className="text-xs text-gray-700 mt-1">Weekly Summaries</p>
          </div>
          <div className="bg-white bg-opacity-70 rounded-lg p-3 text-center">
            <span className="text-2xl">🤖</span>
            <p className="text-xs text-gray-700 mt-1">AI Insights</p>
          </div>
          <div className="bg-white bg-opacity-70 rounded-lg p-3 text-center">
            <span className="text-2xl">🔔</span>
            <p className="text-xs text-gray-700 mt-1">PR Updates</p>
          </div>
          <div className="bg-white bg-opacity-70 rounded-lg p-3 text-center">
            <span className="text-2xl">🎯</span>
            <p className="text-xs text-gray-700 mt-1">Milestones</p>
          </div>
        </div>
      </div>
    </div>
  );
}
