'use client';

import { useState } from 'react';
import QueryInput from './QueryInput';
import ResultsDisplay from './ResultsDisplay';
import TelemetryPanel from './TelemetryPanel';
import { apiClient, QueryResponse } from '@/lib/api';
import { Loader2, AlertCircle, Sparkles, ChevronDown, ChevronUp } from 'lucide-react';

interface QueryInterfaceProps {
  onQueryComplete: (question: string, response: QueryResponse) => void;
}

export default function QueryInterface({ onQueryComplete }: QueryInterfaceProps) {
  const [response, setResponse] = useState<QueryResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [telemetry, setTelemetry] = useState<any>(null);
  const [showTelemetry, setShowTelemetry] = useState(true);
  const [currentQuestion, setCurrentQuestion] = useState('');

  const handleQuery = async (question: string) => {
    setCurrentQuestion(question);
    setIsLoading(true);
    setError(null);
    setResponse(null);

    const startTime = Date.now();

    // Initialize telemetry - show as running
    const telemetryData = {
      phases: [
        { name: 'AI Processing', status: 'running', startTime: Date.now() },
      ],
      metrics: {
        totalTime: 0,
        aiProcessingTime: 0,
      },
    };
    setTelemetry(telemetryData);

    try {
      // Make API call (includes intent extraction, SQL generation, execution)
      const result = await apiClient.query({ question });

      // Calculate real total time
      const totalTime = Date.now() - startTime;

      telemetryData.phases[0].status = 'completed';
      telemetryData.phases[0].duration = totalTime;
      telemetryData.metrics.totalTime = totalTime;
      telemetryData.metrics.aiProcessingTime = totalTime;

      setTelemetry({ ...telemetryData });
      setResponse(result);
      onQueryComplete(question, result);
    } catch (err) {
      const errorPhase = telemetryData.phases.find(p => p.status === 'running');
      if (errorPhase) {
        errorPhase.status = 'error';
      }
      setTelemetry({ ...telemetryData });

      const errorMessage = err instanceof Error ? err.message : 'An error occurred';

      // Check if error is API key related
      if (errorMessage.includes('API') || errorMessage.includes('authentication') || errorMessage.includes('key')) {
        setError('OpenAI API key error. Please add your API key in Settings or during onboarding.');
      } else {
        setError(errorMessage);
      }
    } finally {
      setIsLoading(false);
    }
  };

  const sampleQueries = [
    'Show top 10 suppliers by region',
    'Total spend by supplier for last quarter',
    'List open POs with delivery delays',
    'Calculate average payment cycle time',
    'Show suppliers with high rejection rates',
    'Find invoices pending approval over 50000',
  ];

  return (
    <div className="h-full flex flex-col bg-gray-50">
      {/* Header */}
      <div className="bg-gradient-to-r from-gray-900 to-gray-800 text-white px-8 py-6 border-b border-gray-700">
        <div className="max-w-7xl mx-auto">
          <div className="flex items-center space-x-3 mb-2">
            <Sparkles className="w-6 h-6 text-orange-400" />
            <h1 className="text-2xl font-bold">Query Interface</h1>
          </div>
          <p className="text-gray-300">Ask questions about your procurement data in natural language</p>
        </div>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-auto">
        <div className="max-w-7xl mx-auto px-8 py-6">
          {/* Query Input */}
          <div className="mb-6">
            <QueryInput onSubmit={handleQuery} isLoading={isLoading} />
          </div>

          {/* Sample Queries */}
          {!response && !isLoading && !error && (
            <div className="mb-8">
              <h3 className="text-sm font-semibold text-gray-700 mb-3">Try these examples:</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {sampleQueries.map((query, index) => (
                  <button
                    key={index}
                    onClick={() => handleQuery(query)}
                    className="text-left p-4 bg-white hover:bg-gray-50 border border-gray-200 rounded-lg transition-colors group"
                  >
                    <span className="text-gray-700 group-hover:text-orange-600 transition-colors">
                      {query}
                    </span>
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Telemetry Panel */}
          {(telemetry || response) && (
            <div className="mb-6">
              <button
                onClick={() => setShowTelemetry(!showTelemetry)}
                className="w-full flex items-center justify-between bg-gray-900 text-white px-6 py-3 rounded-lg hover:bg-gray-800 transition-colors"
              >
                <span className="font-semibold">Debug & Telemetry</span>
                {showTelemetry ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
              </button>
              {showTelemetry && (
                <TelemetryPanel
                  telemetry={telemetry}
                  response={response}
                  question={currentQuestion}
                />
              )}
            </div>
          )}

          {/* Loading State */}
          {isLoading && (
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-12">
              <div className="flex flex-col items-center justify-center">
                <Loader2 className="w-12 h-12 text-orange-600 animate-spin mb-4" />
                <p className="text-gray-700 font-medium mb-2">Processing your query...</p>
                <p className="text-sm text-gray-500">
                  {telemetry?.phases.find((p: any) => p.status === 'running')?.name || 'Initializing...'}
                </p>
              </div>
            </div>
          )}

          {/* Error State */}
          {error && (
            <div className="bg-red-50 border border-red-200 rounded-lg p-6">
              <div className="flex items-start space-x-3">
                <AlertCircle className="w-6 h-6 text-red-600 flex-shrink-0 mt-0.5" />
                <div className="flex-1">
                  <h3 className="text-lg font-semibold text-red-800 mb-2">Query Failed</h3>
                  <p className="text-red-700 mb-3">{error}</p>
                  <div className="bg-red-100 rounded p-3">
                    <p className="text-sm text-red-800 font-medium mb-1">Troubleshooting:</p>
                    <ul className="text-sm text-red-700 space-y-1 list-disc list-inside">
                      <li>Ensure backend is running on http://localhost:8000</li>
                      <li>Check Snowflake connection status</li>
                      <li>Verify query syntax and table names</li>
                    </ul>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Results */}
          {response && !isLoading && (
            <ResultsDisplay response={response} />
          )}
        </div>
      </div>
    </div>
  );
}
