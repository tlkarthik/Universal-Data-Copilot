'use client';

import { CheckCircle, Clock, AlertCircle, Loader2, Code, Database, Zap } from 'lucide-react';
import { QueryResponse } from '@/lib/api';

interface TelemetryPanelProps {
  telemetry: any;
  response: QueryResponse | null;
  question: string;
}

export default function TelemetryPanel({ telemetry, response, question }: TelemetryPanelProps) {
  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="w-5 h-5 text-green-500" />;
      case 'running':
        return <Loader2 className="w-5 h-5 text-orange-500 animate-spin" />;
      case 'error':
        return <AlertCircle className="w-5 h-5 text-red-500" />;
      default:
        return <Clock className="w-5 h-5 text-gray-400" />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'bg-green-50 border-green-200';
      case 'running':
        return 'bg-orange-50 border-blue-200';
      case 'error':
        return 'bg-red-50 border-red-200';
      default:
        return 'bg-gray-50 border-gray-200';
    }
  };

  return (
    <div className="bg-white border border-gray-200 rounded-lg mt-2 overflow-hidden">
      {/* Execution Timeline */}
      <div className="p-6 border-b border-gray-200">
        <h3 className="text-sm font-semibold text-gray-700 mb-4 flex items-center">
          <Zap className="w-4 h-4 mr-2 text-orange-600" />
          Execution Timeline
        </h3>
        <div className="space-y-3">
          {telemetry?.phases.map((phase: any, index: number) => (
            <div
              key={index}
              className={`flex items-center justify-between p-4 rounded-lg border ${getStatusColor(
                phase.status
              )}`}
            >
              <div className="flex items-center space-x-3">
                {getStatusIcon(phase.status)}
                <div>
                  <p className="font-medium text-gray-900">{phase.name}</p>
                  {phase.duration && (
                    <p className="text-sm text-gray-600">{phase.duration}ms</p>
                  )}
                </div>
              </div>
              {phase.status === 'completed' && (
                <span className="text-xs font-semibold text-green-700 bg-green-100 px-2 py-1 rounded">
                  COMPLETED
                </span>
              )}
              {phase.status === 'running' && (
                <span className="text-xs font-semibold text-orange-700 bg-orange-100 px-2 py-1 rounded">
                  IN PROGRESS
                </span>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Performance Metrics */}
      {telemetry?.metrics && (
        <div className="p-6 border-b border-gray-200 bg-gray-50">
          <h3 className="text-sm font-semibold text-gray-700 mb-4 flex items-center">
            <Clock className="w-4 h-4 mr-2 text-purple-600" />
            Performance Metrics
          </h3>
          <div className="bg-white p-6 rounded-lg border border-gray-200">
            <div className="text-center">
              <p className="text-sm text-gray-500 uppercase mb-2">Total Response Time</p>
              <p className="text-5xl font-bold text-orange-600">
                {(telemetry.metrics.totalTime / 1000).toFixed(2)}
              </p>
              <p className="text-lg text-gray-600 mt-1">seconds</p>
              <p className="text-xs text-gray-400 mt-2">
                ({telemetry.metrics.totalTime.toFixed(0)}ms)
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Intent Details */}
      {response?.intent && (
        <div className="p-6 border-b border-gray-200">
          <h3 className="text-sm font-semibold text-gray-700 mb-4 flex items-center">
            <Database className="w-4 h-4 mr-2 text-green-600" />
            Extracted Intent
          </h3>
          <div className="bg-gray-50 rounded-lg p-4 font-mono text-sm">
            <pre className="text-gray-800 whitespace-pre-wrap">
              {JSON.stringify(response.intent, null, 2)}
            </pre>
          </div>
        </div>
      )}

      {/* Generated SQL */}
      {response?.sql && (
        <div className="p-6 border-b border-gray-200">
          <h3 className="text-sm font-semibold text-gray-700 mb-4 flex items-center">
            <Code className="w-4 h-4 mr-2 text-orange-600" />
            Generated SQL
          </h3>
          <div className="bg-gray-900 rounded-lg p-4 overflow-x-auto">
            <code className="text-sm text-green-400 font-mono whitespace-pre">
              {response.sql}
            </code>
          </div>
        </div>
      )}

      {/* Query Results Summary */}
      {response && (
        <div className="p-6 bg-gray-50">
          <h3 className="text-sm font-semibold text-gray-700 mb-4">Results Summary</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div>
              <p className="text-xs text-gray-500 uppercase mb-1">Rows Returned</p>
              <p className="text-lg font-bold text-gray-900">{response.row_count}</p>
            </div>
            <div>
              <p className="text-xs text-gray-500 uppercase mb-1">Execution Time</p>
              <p className="text-lg font-bold text-gray-900">{response.execution_time_ms.toFixed(2)}ms</p>
            </div>
            <div>
              <p className="text-xs text-gray-500 uppercase mb-1">Total Tokens</p>
              <p className="text-lg font-bold text-orange-600">{response.total_tokens || 'N/A'}</p>
            </div>
            <div>
              <p className="text-xs text-gray-500 uppercase mb-1">Cost (USD)</p>
              <p className="text-lg font-bold text-green-600">
                ${response.cost_usd ? response.cost_usd.toFixed(6) : '0.000000'}
              </p>
            </div>
            <div>
              <p className="text-xs text-gray-500 uppercase mb-1">Confidence</p>
              <p className="text-lg font-bold text-gray-900">{(response.confidence * 100).toFixed(0)}%</p>
            </div>
          </div>

          {/* Token Usage Breakdown */}
          {(response.prompt_tokens || response.completion_tokens) && (
            <div className="mt-4 p-4 bg-orange-50 border border-orange-200 rounded-lg">
              <h4 className="text-sm font-semibold text-orange-900 mb-2">Token Usage Breakdown</h4>
              <div className="grid grid-cols-3 gap-3 text-sm">
                <div>
                  <span className="text-orange-700">Prompt:</span>
                  <span className="ml-2 font-bold text-orange-900">{response.prompt_tokens || 0}</span>
                </div>
                <div>
                  <span className="text-orange-700">Completion:</span>
                  <span className="ml-2 font-bold text-orange-900">{response.completion_tokens || 0}</span>
                </div>
                <div>
                  <span className="text-orange-700">Model:</span>
                  <span className="ml-2 font-bold text-orange-900">GPT-4o</span>
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
