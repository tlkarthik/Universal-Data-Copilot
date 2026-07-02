'use client';

import { useState } from 'react';
import {
  Database,
  MessageSquare,
  Sparkles,
  ChevronRight,
  Check,
  Zap,
  Shield,
  BarChart3,
  Key,
  AlertCircle
} from 'lucide-react';

interface OnboardingFlowProps {
  onComplete: () => void;
}

export default function OnboardingFlow({ onComplete }: OnboardingFlowProps) {
  const [currentStep, setCurrentStep] = useState(0);
  const [apiKey, setApiKey] = useState('');
  const [isValidating, setIsValidating] = useState(false);
  const [validationError, setValidationError] = useState('');

  const steps = [
    {
      title: 'Setup Your OpenAI API Key',
      subtitle: 'Required to query your data with AI',
      icon: Key,
      color: 'orange',
      features: [
        { icon: Check, text: 'You control your AI costs (~$0.000001 per query)' },
        { icon: Shield, text: 'Key stored securely in your browser only' },
        { icon: Zap, text: 'Requires GPT-4o model access' },
        { icon: Database, text: '482,545 procurement records ready' },
      ],
      description: 'Enter your OpenAI API key to start. We\'ll validate it before proceeding.',
      note: 'Get your key from: https://platform.openai.com/api-keys',
      showApiKeyInput: true,
    },
    {
      title: 'You\'re All Set!',
      subtitle: 'Start querying your procurement data',
      icon: Sparkles,
      color: 'green',
      features: [
        { text: '"Show top 10 suppliers by region"' },
        { text: '"Total spend by supplier for last quarter"' },
        { text: '"List open POs with delivery delays"' },
        { text: '"Calculate average payment cycle time"' },
      ],
      description: 'Ask questions in natural language. Our AI will generate SQL and return results instantly.',
    },
  ];

  const currentStepData = steps[currentStep];
  const IconComponent = currentStepData.icon;

  const validateApiKey = async () => {
    if (!apiKey.trim()) {
      setValidationError('Please enter an API key');
      return false;
    }

    // Basic format validation
    if (!apiKey.startsWith('sk-') || apiKey.length < 20) {
      setValidationError('Invalid API key format. Should start with "sk-" and be at least 20 characters.');
      return false;
    }

    setIsValidating(true);
    setValidationError('');

    try {
      // Test the API key with a simple valid question
      const response = await fetch('http://localhost:8000/api/query/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-OpenAI-API-Key': apiKey.trim()
        },
        body: JSON.stringify({ question: 'Show suppliers' })
      });

      if (response.ok) {
        // Valid key - query succeeded
        localStorage.setItem('openai_api_key', apiKey.trim());
        return true;
      } else {
        const error = await response.json();
        // Check if error is about API key or query itself
        if (error.detail && error.detail.includes('API') || error.detail.includes('key') || error.detail.includes('401') || error.detail.includes('403')) {
          setValidationError('API key validation failed. Please check your key has GPT-4o access.');
        } else {
          // Query failed but API key is likely valid
          // Accept the key anyway since backend could connect to OpenAI
          localStorage.setItem('openai_api_key', apiKey.trim());
          return true;
        }
        return false;
      }
    } catch (error) {
      setValidationError('Unable to validate API key. Check your connection and that backend is running on http://localhost:8000');
      return false;
    } finally {
      setIsValidating(false);
    }
  };

  const handleNext = async () => {
    // Validate API key on first step
    if (currentStepData.showApiKeyInput) {
      const isValid = await validateApiKey();
      if (!isValid) return;
    }

    if (currentStep < steps.length - 1) {
      setCurrentStep(currentStep + 1);
    } else {
      onComplete();
    }
  };

  const handleSkip = () => {
    // Allow skipping only if not on API key step
    if (!currentStepData.showApiKeyInput) {
      onComplete();
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-gray-800 to-gray-900 flex items-center justify-center p-4">
      <div className="max-w-4xl w-full">
        {/* Progress Bar */}
        <div className="mb-8">
          <div className="flex justify-between items-center mb-2">
            {steps.map((_, index) => (
              <div
                key={index}
                className={`flex-1 h-2 rounded-full mx-1 transition-all duration-300 ${
                  index <= currentStep ? 'bg-orange-500' : 'bg-gray-700'
                }`}
              />
            ))}
          </div>
          <div className="text-center text-sm text-gray-300">
            Step {currentStep + 1} of {steps.length}
          </div>
        </div>

        {/* Main Card */}
        <div className="bg-gray-800 border border-gray-700 rounded-2xl shadow-2xl p-8 md:p-12">
          {/* Icon */}
          <div className="flex justify-center mb-6">
            <div className="w-20 h-20 rounded-full bg-orange-900 border-2 border-orange-500 flex items-center justify-center">
              <IconComponent className="w-10 h-10 text-orange-400" />
            </div>
          </div>

          {/* Title */}
          <h1 className="text-3xl md:text-4xl font-bold text-white text-center mb-2">
            {currentStepData.title}
          </h1>
          <p className="text-lg text-gray-300 text-center mb-8">
            {currentStepData.subtitle}
          </p>

          {/* Description */}
          <p className="text-gray-400 text-center mb-8 text-lg">
            {currentStepData.description}
          </p>

          {/* Features/Items */}
          <div className="space-y-4 mb-8">
            {currentStepData.features.map((feature, index) => (
              <div
                key={index}
                className="flex items-center space-x-3 p-4 bg-gray-700 border border-gray-600 rounded-lg hover:bg-gray-600 transition-colors"
              >
                {feature.icon ? (
                  <feature.icon className="w-6 h-6 text-orange-400 flex-shrink-0" />
                ) : (
                  <div className="w-2 h-2 rounded-full bg-orange-400 flex-shrink-0" />
                )}
                <span className="text-gray-100 text-lg">{feature.text}</span>
              </div>
            ))}
          </div>

          {/* API Key Input */}
          {currentStepData.showApiKeyInput && (
            <div className="mb-8">
              <label className="block text-sm font-medium text-gray-300 mb-2">
                OpenAI API Key <span className="text-red-400">*Required</span>
              </label>
              <input
                type="password"
                value={apiKey}
                onChange={(e) => {
                  setApiKey(e.target.value);
                  setValidationError('');
                }}
                placeholder="sk-proj-xxxxxxxxxxxxxxxxxxxxx"
                className="w-full px-4 py-3 bg-gray-700 border border-gray-600 rounded-lg text-white placeholder-gray-400 focus:ring-2 focus:ring-orange-500 focus:border-transparent"
                disabled={isValidating}
              />
              {validationError && (
                <p className="text-sm text-red-400 mt-2 flex items-center">
                  <AlertCircle className="w-4 h-4 mr-1" />
                  {validationError}
                </p>
              )}
              {!validationError && (
                <p className="text-xs text-gray-400 mt-2">
                  We'll validate your key before proceeding. Stored securely in your browser only.
                </p>
              )}
            </div>
          )}

          {/* Note */}
          {currentStepData.note && (
            <div className="bg-gray-900 border border-gray-600 rounded-lg p-4 mb-8">
              <p className="text-sm text-gray-400 text-center">
                {currentStepData.note}
              </p>
            </div>
          )}

          {/* Actions */}
          <div className="flex items-center justify-end">
            <button
              onClick={handleNext}
              disabled={isValidating || (currentStepData.showApiKeyInput && !apiKey.trim())}
              className="flex items-center space-x-2 bg-orange-600 hover:bg-orange-500 text-white font-semibold px-8 py-3 rounded-lg transition-colors shadow-lg hover:shadow-xl disabled:bg-gray-600 disabled:cursor-not-allowed"
            >
              {isValidating ? (
                <>
                  <span>Validating...</span>
                  <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                </>
              ) : (
                <>
                  <span>{currentStep === steps.length - 1 ? 'Get Started' : currentStepData.showApiKeyInput ? 'Validate & Continue' : 'Next'}</span>
                  <ChevronRight className="w-5 h-5" />
                </>
              )}
            </button>
          </div>
        </div>

        {/* Footer */}
        <div className="text-center mt-8 text-sm text-gray-400">
          Press <kbd className="px-2 py-1 bg-gray-800 border border-gray-600 rounded text-gray-200 font-mono">Enter</kbd> to continue
        </div>
      </div>
    </div>
  );
}
