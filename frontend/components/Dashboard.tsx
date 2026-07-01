'use client';

import { useState, useEffect } from 'react';
import Sidebar from './Sidebar';
import QueryInterface from './QueryInterface';
import IntegrationsPanel from './IntegrationsPanel';
import SettingsPanel from './SettingsPanel';
import HistoryPanel from './HistoryPanel';
import { QueryResponse } from '@/lib/api';
import { BarChart3 } from 'lucide-react';

interface DashboardProps {
  onResetOnboarding: () => void;
}

interface QueryHistoryItem {
  question: string;
  response: QueryResponse;
  timestamp: string; // Store as string for localStorage
}

export default function Dashboard({ onResetOnboarding }: DashboardProps) {
  const [currentView, setCurrentView] = useState('query');
  const [queryHistory, setQueryHistory] = useState<Array<{ question: string; response: QueryResponse; timestamp: Date }>>([]);

  // Load history from localStorage on mount
  useEffect(() => {
    const stored = localStorage.getItem('query_history');
    if (stored) {
      try {
        const parsed: QueryHistoryItem[] = JSON.parse(stored);
        const history = parsed.map(item => ({
          ...item,
          timestamp: new Date(item.timestamp)
        }));
        setQueryHistory(history);
      } catch (e) {
        console.error('Failed to parse query history:', e);
      }
    }
  }, []);

  const handleQueryComplete = (question: string, response: QueryResponse) => {
    const newHistory = [{
      question,
      response,
      timestamp: new Date()
    }, ...queryHistory].slice(0, 10); // Keep last 10 queries

    setQueryHistory(newHistory);

    // Save to localStorage
    const toStore = newHistory.map(item => ({
      ...item,
      timestamp: item.timestamp.toISOString()
    }));
    localStorage.setItem('query_history', JSON.stringify(toStore));
  };

  return (
    <div className="flex h-screen bg-gray-50">
      {/* Sidebar */}
      <Sidebar
        currentView={currentView}
        onViewChange={setCurrentView}
        onResetOnboarding={onResetOnboarding}
        queryHistory={queryHistory}
      />

      {/* Main Content */}
      <div className="flex-1 overflow-auto">
        {currentView === 'query' && (
          <QueryInterface onQueryComplete={handleQueryComplete} />
        )}
        {currentView === 'history' && (
          <HistoryPanel queryHistory={queryHistory} />
        )}
        {currentView === 'history_old' && (
          <div className="p-8">
            <div className="flex items-center justify-between mb-6">
              <h1 className="text-2xl font-bold text-gray-900">Query History</h1>
              <div className="text-sm text-gray-600">
                <span className="font-medium">Local Storage:</span> Last 10 queries saved in browser
              </div>
            </div>

            {/* Server Logs Info */}
            <div className="mb-6 bg-blue-50 border border-blue-200 rounded-lg p-4">
              <h3 className="text-sm font-semibold text-blue-900 mb-2">📝 Server Logs Available</h3>
              <p className="text-sm text-blue-800 mb-3">
                Complete query history and token usage logs are persisted on the server for audit and analytics.
              </p>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                <div className="bg-white p-3 rounded border border-blue-200">
                  <p className="text-xs text-blue-700 font-medium mb-1">📄 queries.log</p>
                  <p className="text-xs text-gray-600">All queries with metadata</p>
                  <code className="text-xs text-gray-500 block mt-1">backend/logs/queries.log</code>
                </div>
                <div className="bg-white p-3 rounded border border-blue-200">
                  <p className="text-xs text-blue-700 font-medium mb-1">💰 tokens.log</p>
                  <p className="text-xs text-gray-600">Token usage & costs</p>
                  <code className="text-xs text-gray-500 block mt-1">backend/logs/tokens.log</code>
                </div>
                <div className="bg-white p-3 rounded border border-blue-200">
                  <p className="text-xs text-blue-700 font-medium mb-1">📊 telemetry.log</p>
                  <p className="text-xs text-gray-600">Performance metrics</p>
                  <code className="text-xs text-gray-500 block mt-1">backend/logs/telemetry.log</code>
                </div>
              </div>
              <p className="text-xs text-blue-700 mt-3">
                💡 <strong>Tip:</strong> Use <code className="bg-blue-100 px-1 py-0.5 rounded">cat backend/logs/tokens.log | jq</code> to analyze costs
              </p>
            </div>

            {queryHistory.length === 0 ? (
              <p className="text-gray-500">No queries yet. Start by asking a question!</p>
            ) : (
              <div className="space-y-6">
                {queryHistory.map((item, index) => (
                  <div key={index} className="bg-white rounded-lg shadow-md border border-gray-200 overflow-hidden">
                    {/* Header */}
                    <div className="bg-gradient-to-r from-orange-50 to-amber-50 px-6 py-4 border-b border-gray-200">
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <div className="flex items-center space-x-2 mb-2">
                            <span className="text-xs font-semibold text-orange-700 bg-orange-100 px-2 py-1 rounded">
                              #{queryHistory.length - index}
                            </span>
                            <span className="text-xs text-gray-500">
                              {item.timestamp.toLocaleString()}
                            </span>
                          </div>
                          <h3 className="text-lg font-semibold text-gray-900 mb-1">
                            💬 "{item.question}"
                          </h3>
                        </div>
                      </div>
                    </div>

                    {/* Metrics Grid */}
                    <div className="px-6 py-4 bg-gray-50 border-b border-gray-200">
                      <div className="grid grid-cols-2 md:grid-cols-6 gap-4">
                        <div className="text-center">
                          <p className="text-xs text-gray-500 uppercase mb-1">Rows</p>
                          <p className="text-xl font-bold text-gray-900">{item.response.row_count}</p>
                        </div>
                        <div className="text-center">
                          <p className="text-xs text-gray-500 uppercase mb-1">Exec Time</p>
                          <p className="text-xl font-bold text-blue-600">{item.response.execution_time_ms.toFixed(0)}ms</p>
                        </div>
                        <div className="text-center">
                          <p className="text-xs text-gray-500 uppercase mb-1">Confidence</p>
                          <p className="text-xl font-bold text-purple-600">{(item.response.confidence * 100).toFixed(0)}%</p>
                        </div>
                        <div className="text-center">
                          <p className="text-xs text-gray-500 uppercase mb-1">Total Tokens</p>
                          <p className="text-xl font-bold text-orange-600">
                            {item.response.total_tokens || 'N/A'}
                          </p>
                        </div>
                        <div className="text-center">
                          <p className="text-xs text-gray-500 uppercase mb-1">Prompt</p>
                          <p className="text-lg font-medium text-orange-500">
                            {item.response.prompt_tokens || 'N/A'}
                          </p>
                        </div>
                        <div className="text-center">
                          <p className="text-xs text-gray-500 uppercase mb-1">Completion</p>
                          <p className="text-lg font-medium text-orange-500">
                            {item.response.completion_tokens || 'N/A'}
                          </p>
                        </div>
                      </div>

                      {/* Cost Display */}
                      {item.response.cost_usd && (
                        <div className="mt-3 text-center">
                          <span className="inline-flex items-center px-4 py-2 bg-green-50 border border-green-200 rounded-lg">
                            <span className="text-sm text-green-700 font-medium mr-2">💰 Cost:</span>
                            <span className="text-lg font-bold text-green-600">
                              ${item.response.cost_usd.toFixed(6)}
                            </span>
                          </span>
                        </div>
                      )}
                    </div>

                    {/* Intent Details */}
                    {item.response.intent && (
                      <div className="px-6 py-4 border-b border-gray-200">
                        <h4 className="text-xs font-semibold text-gray-700 uppercase mb-2">📊 Extracted Intent</h4>
                        <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-sm">
                          {item.response.intent.entities && item.response.intent.entities.length > 0 && (
                            <div>
                              <span className="text-gray-500">Entities:</span>{' '}
                              <span className="font-medium text-gray-900">
                                {item.response.intent.entities.join(', ')}
                              </span>
                            </div>
                          )}
                          {item.response.intent.metric && (
                            <div>
                              <span className="text-gray-500">Metric:</span>{' '}
                              <span className="font-medium text-gray-900">{item.response.intent.metric}</span>
                            </div>
                          )}
                          {item.response.intent.aggregation && (
                            <div>
                              <span className="text-gray-500">Aggregation:</span>{' '}
                              <span className="font-medium text-gray-900">{item.response.intent.aggregation}</span>
                            </div>
                          )}
                          {item.response.intent.limit && (
                            <div>
                              <span className="text-gray-500">Limit:</span>{' '}
                              <span className="font-medium text-gray-900">{item.response.intent.limit}</span>
                            </div>
                          )}
                        </div>
                      </div>
                    )}

                    {/* SQL Code */}
                    <div className="px-6 py-4 border-b border-gray-200 bg-gray-900">
                      <h4 className="text-xs font-semibold text-gray-300 uppercase mb-2">🔍 Generated SQL</h4>
                      <code className="text-sm text-green-400 font-mono block overflow-x-auto whitespace-pre">
                        {item.response.sql}
                      </code>
                    </div>

                    {/* Explanation */}
                    {item.response.explanation && (
                      <div className="px-6 py-3 bg-blue-50">
                        <p className="text-sm text-blue-800">
                          <span className="font-medium">💡 Explanation:</span> {item.response.explanation}
                        </p>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
        {currentView === 'analytics' && (
          <div className="p-8">
            <h1 className="text-2xl font-bold text-gray-900 mb-4">Analytics Dashboard</h1>
            <div className="bg-gradient-to-r from-orange-50 to-indigo-50 border border-blue-200 rounded-lg p-8">
              <div className="flex items-start space-x-4">
                <div className="flex-shrink-0">
                  <div className="w-12 h-12 rounded-full bg-orange-100 flex items-center justify-center">
                    <BarChart3 className="w-6 h-6 text-orange-600" />
                  </div>
                </div>
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">Feature In Development</h3>
                  <p className="text-gray-700 mb-3">
                    Analytics visualizations and dashboards are currently being developed.
                  </p>
                  <span className="inline-block text-xs font-semibold bg-orange-100 text-orange-700 px-3 py-1 rounded-full">
                    WORK IN PROGRESS
                  </span>
                </div>
              </div>
            </div>
          </div>
        )}
        {currentView === 'integrations' && (
          <IntegrationsPanel />
        )}
        {currentView === 'settings' && (
          <SettingsPanel />
        )}
      </div>
    </div>
  );
}
