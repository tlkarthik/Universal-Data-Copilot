'use client';

import { useState } from 'react';
import QueryInput from '@/components/QueryInput';
import ResultsDisplay from '@/components/ResultsDisplay';
import { apiClient, QueryResponse } from '@/lib/api';
import { Loader2, AlertCircle, Database } from 'lucide-react';

export default function Home() {
  const [response, setResponse] = useState<QueryResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleQuery = async (question: string) => {
    setIsLoading(true);
    setError(null);
    setResponse(null);

    try {
      const result = await apiClient.query({ question });
      setResponse(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <main className="min-h-screen bg-gradient-to-b from-gray-50 to-gray-100 py-8 px-4">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="text-center mb-12">
          <div className="flex items-center justify-center mb-4">
            <Database className="w-12 h-12 text-primary-600" />
          </div>
          <h1 className="text-4xl font-bold text-gray-900 mb-2">
            Universal Data Copilot
          </h1>
          <p className="text-lg text-gray-600">
            Ask questions about your procurement data in natural language
          </p>
        </div>

        {/* Query Input */}
        <div className="mb-8">
          <QueryInput onSubmit={handleQuery} isLoading={isLoading} />
        </div>

        {/* Loading State */}
        {isLoading && (
          <div className="flex flex-col items-center justify-center py-12">
            <Loader2 className="w-12 h-12 text-primary-600 animate-spin mb-4" />
            <p className="text-gray-600">Processing your query...</p>
            <p className="text-sm text-gray-500 mt-2">
              Extracting intent → Planning query → Generating SQL → Executing
            </p>
          </div>
        )}

        {/* Error State */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-6 flex items-start space-x-3">
            <AlertCircle className="w-6 h-6 text-red-600 flex-shrink-0 mt-0.5" />
            <div>
              <h3 className="text-lg font-semibold text-red-800 mb-1">Error</h3>
              <p className="text-red-700">{error}</p>
              <p className="text-sm text-red-600 mt-2">
                Make sure the backend is running on http://localhost:8000
              </p>
            </div>
          </div>
        )}

        {/* Results */}
        {response && !isLoading && (
          <ResultsDisplay response={response} />
        )}

        {/* Welcome Message */}
        {!response && !isLoading && !error && (
          <div className="text-center py-12 text-gray-500">
            <p className="text-lg mb-4">Ask a question to get started!</p>
            <p className="text-sm">
              Try: "Show top 10 suppliers by region" or "Count employees by department"
            </p>
          </div>
        )}
      </div>
    </main>
  );
}
