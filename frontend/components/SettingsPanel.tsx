'use client';

import { useState, useEffect } from 'react';
import { Settings, Key, AlertCircle, CheckCircle, Info, Sparkles } from 'lucide-react';

export default function SettingsPanel() {
  const [apiKey, setApiKey] = useState('');
  const [savedKey, setSavedKey] = useState('');
  const [isSaving, setIsSaving] = useState(false);
  const [saveStatus, setSaveStatus] = useState<'idle' | 'success' | 'error'>('idle');
  const [isKeyVisible, setIsKeyVisible] = useState(false);

  useEffect(() => {
    // Load saved API key from localStorage
    const stored = localStorage.getItem('openai_api_key');
    if (stored) {
      setSavedKey(stored);
      setApiKey(stored);
    }
  }, []);

  const handleSave = async () => {
    if (!apiKey.trim()) {
      setSaveStatus('error');
      setTimeout(() => setSaveStatus('idle'), 3000);
      return;
    }

    setIsSaving(true);

    try {
      // Save to localStorage
      localStorage.setItem('openai_api_key', apiKey);
      setSavedKey(apiKey);
      setSaveStatus('success');

      setTimeout(() => {
        setSaveStatus('idle');
      }, 3000);
    } catch (error) {
      setSaveStatus('error');
      setTimeout(() => setSaveStatus('idle'), 3000);
    } finally {
      setIsSaving(false);
    }
  };

  const handleClear = () => {
    setApiKey('');
    setSavedKey('');
    localStorage.removeItem('openai_api_key');
    setSaveStatus('idle');
  };

  const maskApiKey = (key: string) => {
    if (key.length < 10) return key;
    return key.substring(0, 7) + '...' + key.substring(key.length - 4);
  };

  return (
    <div className="h-full flex flex-col bg-gray-50">
      {/* Header */}
      <div className="bg-gradient-to-r from-gray-900 to-gray-800 text-white px-8 py-6 border-b border-gray-700">
        <div className="max-w-7xl mx-auto">
          <div className="flex items-center space-x-3 mb-2">
            <Settings className="w-6 h-6 text-orange-400" />
            <h1 className="text-2xl font-bold">Settings</h1>
          </div>
          <p className="text-gray-300">Configure your OpenAI API credentials</p>
        </div>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-auto">
        <div className="max-w-4xl mx-auto px-8 py-6">

          {/* Important Notice */}
          <div className="mb-6 bg-blue-50 border border-blue-200 rounded-lg p-6">
            <div className="flex items-start space-x-3">
              <Info className="w-5 h-5 text-blue-600 flex-shrink-0 mt-0.5" />
              <div>
                <h3 className="text-sm font-semibold text-blue-900 mb-2">Why Do I Need an API Key?</h3>
                <p className="text-sm text-blue-800 mb-2">
                  Universal Data Copilot uses your OpenAI API key to generate SQL queries from natural language.
                  This ensures you have full control over your AI usage and costs.
                </p>
                <p className="text-sm text-blue-800">
                  <strong>Note:</strong> LLM-agnostic support (Azure OpenAI, Anthropic Claude, local models)
                  is coming soon!
                </p>
              </div>
            </div>
          </div>

          {/* API Key Configuration */}
          <div className="bg-white rounded-lg border border-gray-200 shadow-sm">
            <div className="p-6 border-b border-gray-200">
              <div className="flex items-center space-x-3 mb-2">
                <Key className="w-5 h-5 text-orange-600" />
                <h2 className="text-xl font-bold text-gray-900">OpenAI API Key</h2>
              </div>
              <p className="text-sm text-gray-600">
                Enter your OpenAI API key with access to <strong>GPT-4o</strong> model
              </p>
            </div>

            <div className="p-6 space-y-4">
              {/* API Key Input */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  API Key
                </label>
                <div className="relative">
                  <input
                    type={isKeyVisible ? "text" : "password"}
                    value={apiKey}
                    onChange={(e) => setApiKey(e.target.value)}
                    placeholder="sk-proj-..."
                    className="w-full px-4 py-3 pr-24 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent font-mono text-sm"
                  />
                  <button
                    type="button"
                    onClick={() => setIsKeyVisible(!isKeyVisible)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-sm text-gray-500 hover:text-gray-700"
                  >
                    {isKeyVisible ? 'Hide' : 'Show'}
                  </button>
                </div>
                {savedKey && (
                  <p className="mt-2 text-xs text-gray-500">
                    Currently using: <code className="bg-gray-100 px-2 py-0.5 rounded">{maskApiKey(savedKey)}</code>
                  </p>
                )}
              </div>

              {/* Action Buttons */}
              <div className="flex items-center space-x-3">
                <button
                  onClick={handleSave}
                  disabled={isSaving || !apiKey.trim() || apiKey === savedKey}
                  className="px-6 py-2 bg-orange-600 text-white rounded-lg hover:bg-orange-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors font-medium"
                >
                  {isSaving ? 'Saving...' : 'Save API Key'}
                </button>

                {savedKey && (
                  <button
                    onClick={handleClear}
                    className="px-6 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition-colors font-medium"
                  >
                    Clear Key
                  </button>
                )}
              </div>

              {/* Status Messages */}
              {saveStatus === 'success' && (
                <div className="flex items-center space-x-2 text-green-700 bg-green-50 border border-green-200 rounded-lg p-3">
                  <CheckCircle className="w-5 h-5" />
                  <span className="text-sm font-medium">API key saved successfully!</span>
                </div>
              )}

              {saveStatus === 'error' && (
                <div className="flex items-center space-x-2 text-red-700 bg-red-50 border border-red-200 rounded-lg p-3">
                  <AlertCircle className="w-5 h-5" />
                  <span className="text-sm font-medium">Please enter a valid API key</span>
                </div>
              )}
            </div>
          </div>

          {/* How to Get API Key */}
          <div className="mt-6 bg-white rounded-lg border border-gray-200 shadow-sm">
            <div className="p-6">
              <h3 className="text-lg font-bold text-gray-900 mb-4">How to Get Your OpenAI API Key</h3>

              <div className="space-y-4">
                <div className="flex items-start space-x-3">
                  <div className="flex-shrink-0 w-6 h-6 rounded-full bg-orange-100 text-orange-600 flex items-center justify-center text-sm font-bold">
                    1
                  </div>
                  <div>
                    <p className="text-sm text-gray-700">
                      Go to <a href="https://platform.openai.com/api-keys" target="_blank" rel="noopener noreferrer" className="text-orange-600 hover:text-orange-700 font-medium underline">OpenAI Platform</a>
                    </p>
                  </div>
                </div>

                <div className="flex items-start space-x-3">
                  <div className="flex-shrink-0 w-6 h-6 rounded-full bg-orange-100 text-orange-600 flex items-center justify-center text-sm font-bold">
                    2
                  </div>
                  <div>
                    <p className="text-sm text-gray-700">
                      Sign in or create an account
                    </p>
                  </div>
                </div>

                <div className="flex items-start space-x-3">
                  <div className="flex-shrink-0 w-6 h-6 rounded-full bg-orange-100 text-orange-600 flex items-center justify-center text-sm font-bold">
                    3
                  </div>
                  <div>
                    <p className="text-sm text-gray-700">
                      Click <strong>"Create new secret key"</strong>
                    </p>
                  </div>
                </div>

                <div className="flex items-start space-x-3">
                  <div className="flex-shrink-0 w-6 h-6 rounded-full bg-orange-100 text-orange-600 flex items-center justify-center text-sm font-bold">
                    4
                  </div>
                  <div>
                    <p className="text-sm text-gray-700">
                      Copy the key and paste it above
                    </p>
                  </div>
                </div>

                <div className="flex items-start space-x-3">
                  <div className="flex-shrink-0 w-6 h-6 rounded-full bg-orange-100 text-orange-600 flex items-center justify-center text-sm font-bold">
                    5
                  </div>
                  <div>
                    <p className="text-sm text-gray-700">
                      Ensure your account has access to <strong>GPT-4o</strong> model
                    </p>
                  </div>
                </div>
              </div>

              <div className="mt-4 p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
                <p className="text-sm text-yellow-800">
                  <strong>Important:</strong> Your API key must have access to the <strong>gpt-4o</strong> model.
                  Legacy or restricted keys may not work.
                </p>
              </div>
            </div>
          </div>

          {/* Cost Information */}
          <div className="mt-6 bg-white rounded-lg border border-gray-200 shadow-sm">
            <div className="p-6">
              <h3 className="text-lg font-bold text-gray-900 mb-4">Expected Costs</h3>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="text-center p-4 bg-orange-50 rounded-lg">
                  <p className="text-sm text-orange-700 font-medium mb-1">Per Query</p>
                  <p className="text-2xl font-bold text-orange-900">$0.000001</p>
                  <p className="text-xs text-orange-600">~80 tokens average</p>
                </div>

                <div className="text-center p-4 bg-orange-50 rounded-lg">
                  <p className="text-sm text-orange-700 font-medium mb-1">100 Queries</p>
                  <p className="text-2xl font-bold text-orange-900">$0.0001</p>
                  <p className="text-xs text-orange-600">~8k tokens</p>
                </div>

                <div className="text-center p-4 bg-orange-50 rounded-lg">
                  <p className="text-sm text-orange-700 font-medium mb-1">10k Queries</p>
                  <p className="text-2xl font-bold text-orange-900">$0.01</p>
                  <p className="text-xs text-orange-600">~800k tokens</p>
                </div>
              </div>

              <p className="text-sm text-gray-600 mt-4">
                Costs are based on GPT-4o pricing: <strong>$5 per 1M prompt tokens, $15 per 1M completion tokens</strong>
              </p>
            </div>
          </div>

          {/* Future Features */}
          <div className="mt-6 bg-gradient-to-r from-purple-50 to-blue-50 border border-purple-200 rounded-lg p-6">
            <div className="flex items-start space-x-3">
              <Sparkles className="w-5 h-5 text-purple-600 flex-shrink-0 mt-0.5" />
              <div>
                <h3 className="text-sm font-semibold text-purple-900 mb-2">Coming Soon</h3>
                <ul className="text-sm text-purple-800 space-y-1">
                  <li>• Multi-tenant support (organization-level isolation & access control)</li>
                  <li>• Support for Azure OpenAI</li>
                  <li>• Support for Anthropic Claude</li>
                  <li>• Support for local LLMs (Llama, Mistral)</li>
                  <li>• Support for AWS Bedrock</li>
                  <li>• Multi-model routing based on query complexity</li>
                </ul>
              </div>
            </div>
          </div>

          {/* Security Notice */}
          <div className="mt-6 bg-gray-50 border border-gray-200 rounded-lg p-4">
            <p className="text-xs text-gray-600">
              <strong>Security Note:</strong> Your API key is stored locally in your browser (localStorage)
              and sent directly to OpenAI servers. It is never stored on our backend servers.
              For production deployments, we recommend using environment variables or a secrets manager.
            </p>
          </div>

        </div>
      </div>
    </div>
  );
}
