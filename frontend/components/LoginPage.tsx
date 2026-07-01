'use client';

import { useState } from 'react';
import { Database, Github, Chrome, AlertCircle } from 'lucide-react';

interface LoginPageProps {
  onLogin: () => void;
}

export default function LoginPage({ onLogin }: LoginPageProps) {
  const [showWarning, setShowWarning] = useState(false);
  const [selectedProvider, setSelectedProvider] = useState('');

  const handleSocialLogin = (provider: string) => {
    setSelectedProvider(provider);
    setShowWarning(true);
  };

  const handleProceed = () => {
    // Mock successful login
    localStorage.setItem('isLoggedIn', 'true');
    onLogin();
  };

  const handleSkipAuth = () => {
    // Allow skip for demo
    localStorage.setItem('isLoggedIn', 'true');
    onLogin();
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-gray-800 to-gray-900 flex items-center justify-center p-4">
      <div className="max-w-md w-full">
        {/* Logo & Title */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-orange-900 border-2 border-orange-500 mb-4">
            <Database className="w-8 h-8 text-orange-400" />
          </div>
          <h1 className="text-3xl font-bold text-white mb-2">Universal Data Copilot</h1>
          <p className="text-gray-400">Sign in to access your procurement analytics</p>
        </div>

        {/* Login Card */}
        <div className="bg-gray-800 border border-gray-700 rounded-2xl shadow-2xl p-8">
          {!showWarning ? (
            <>
              <h2 className="text-xl font-semibold text-white mb-6 text-center">Sign in to continue</h2>

              {/* Social Login Buttons */}
              <div className="space-y-3">
                <button
                  onClick={() => handleSocialLogin('Google')}
                  className="w-full flex items-center justify-center space-x-3 bg-white hover:bg-gray-100 text-gray-900 font-medium px-6 py-3 rounded-lg transition-colors border border-gray-300"
                >
                  <Chrome className="w-5 h-5" />
                  <span>Continue with Google</span>
                </button>

                <button
                  onClick={() => handleSocialLogin('GitHub')}
                  className="w-full flex items-center justify-center space-x-3 bg-gray-900 hover:bg-gray-950 text-white font-medium px-6 py-3 rounded-lg transition-colors border border-gray-600"
                >
                  <Github className="w-5 h-5" />
                  <span>Continue with GitHub</span>
                </button>
              </div>

              {/* Divider */}
              <div className="relative my-6">
                <div className="absolute inset-0 flex items-center">
                  <div className="w-full border-t border-gray-600"></div>
                </div>
                <div className="relative flex justify-center text-sm">
                  <span className="px-4 bg-gray-800 text-gray-400">or</span>
                </div>
              </div>

              {/* Email Input (disabled/mock) */}
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">Email address</label>
                  <input
                    type="email"
                    placeholder="you@company.com"
                    disabled
                    className="w-full px-4 py-3 bg-gray-700 border border-gray-600 rounded-lg text-gray-400 cursor-not-allowed"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">Password</label>
                  <input
                    type="password"
                    placeholder="••••••••"
                    disabled
                    className="w-full px-4 py-3 bg-gray-700 border border-gray-600 rounded-lg text-gray-400 cursor-not-allowed"
                  />
                </div>
                <button
                  disabled
                  className="w-full bg-gray-700 text-gray-500 font-semibold px-6 py-3 rounded-lg cursor-not-allowed"
                >
                  Email/Password Sign In (Coming Soon)
                </button>
              </div>

              {/* Demo Access */}
              <div className="mt-6 pt-6 border-t border-gray-700">
                <button
                  onClick={handleSkipAuth}
                  className="w-full text-sm text-orange-400 hover:text-blue-300 font-medium transition-colors"
                >
                  Skip authentication (Demo mode)
                </button>
              </div>
            </>
          ) : (
            /* Warning Modal */
            <div>
              <div className="flex items-start space-x-3 mb-6">
                <AlertCircle className="w-6 h-6 text-yellow-500 flex-shrink-0 mt-1" />
                <div>
                  <h3 className="text-lg font-semibold text-white mb-2">Feature In Development</h3>
                  <p className="text-gray-300 mb-4">
                    {selectedProvider} authentication is currently being implemented and will be available in a future release.
                  </p>
                  <div className="bg-gray-900 border border-gray-600 rounded-lg p-4 mb-4">
                    <p className="text-sm text-gray-400">
                      <span className="font-semibold text-gray-300">Planned Features:</span>
                    </p>
                    <ul className="text-sm text-gray-400 mt-2 space-y-1 list-disc list-inside">
                      <li>OAuth 2.0 integration with {selectedProvider}</li>
                      <li>Single Sign-On (SSO) support</li>
                      <li>Multi-factor authentication</li>
                      <li>Role-based access control</li>
                    </ul>
                  </div>
                  <span className="inline-block text-xs font-semibold bg-yellow-600 text-white px-3 py-1 rounded-full">
                    WORK IN PROGRESS
                  </span>
                </div>
              </div>

              <div className="flex space-x-3">
                <button
                  onClick={() => setShowWarning(false)}
                  className="flex-1 bg-gray-700 hover:bg-gray-600 text-white font-medium px-6 py-3 rounded-lg transition-colors"
                >
                  Go Back
                </button>
                <button
                  onClick={handleProceed}
                  className="flex-1 bg-orange-600 hover:bg-orange-500 text-white font-medium px-6 py-3 rounded-lg transition-colors"
                >
                  Continue (Demo)
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="text-center mt-6 text-sm text-gray-400">
          <p>By continuing, you agree to our Terms of Service and Privacy Policy</p>
          <p className="mt-2">Need help? Contact support@datacopilot.ai</p>
        </div>
      </div>
    </div>
  );
}
