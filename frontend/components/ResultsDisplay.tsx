'use client';

import { QueryResponse } from '@/lib/api';
import { Clock, Database, TrendingUp } from 'lucide-react';

interface ResultsDisplayProps {
  response: QueryResponse;
}

export default function ResultsDisplay({ response }: ResultsDisplayProps) {
  const { question, sql, explanation, results, row_count, execution_time_ms, confidence } = response;

  return (
    <div className="w-full max-w-6xl mx-auto space-y-6">
      {/* Question */}
      <div className="bg-white rounded-lg shadow-sm p-6">
        <h3 className="text-lg font-semibold text-gray-800 mb-2">Question</h3>
        <p className="text-gray-600">{question}</p>
      </div>

      {/* Metadata */}
      <div className="grid grid-cols-3 gap-4">
        <div className="bg-white rounded-lg shadow-sm p-4 flex items-center space-x-3">
          <Database className="w-5 h-5 text-primary-600" />
          <div>
            <p className="text-sm text-gray-500">Rows</p>
            <p className="text-xl font-semibold">{row_count}</p>
          </div>
        </div>
        <div className="bg-white rounded-lg shadow-sm p-4 flex items-center space-x-3">
          <Clock className="w-5 h-5 text-primary-600" />
          <div>
            <p className="text-sm text-gray-500">Time</p>
            <p className="text-xl font-semibold">{execution_time_ms.toFixed(0)}ms</p>
          </div>
        </div>
        <div className="bg-white rounded-lg shadow-sm p-4 flex items-center space-x-3">
          <TrendingUp className="w-5 h-5 text-primary-600" />
          <div>
            <p className="text-sm text-gray-500">Confidence</p>
            <p className="text-xl font-semibold">{(confidence * 100).toFixed(0)}%</p>
          </div>
        </div>
      </div>

      {/* Explanation */}
      <div className="bg-orange-50 rounded-lg p-4">
        <p className="text-sm text-orange-800">{explanation}</p>
      </div>

      {/* SQL */}
      <div className="bg-white rounded-lg shadow-sm p-6">
        <h3 className="text-lg font-semibold text-gray-800 mb-3">Generated SQL</h3>
        <pre className="bg-gray-50 p-4 rounded-lg overflow-x-auto text-sm">
          <code className="text-gray-800">{sql}</code>
        </pre>
      </div>

      {/* Results Table */}
      <div className="bg-white rounded-lg shadow-sm p-6">
        <h3 className="text-lg font-semibold text-gray-800 mb-3">Results</h3>
        {results.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  {Object.keys(results[0]).map((key) => (
                    <th
                      key={key}
                      className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
                    >
                      {key}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {results.map((row, rowIndex) => (
                  <tr key={rowIndex} className="hover:bg-gray-50">
                    {Object.values(row).map((value, colIndex) => (
                      <td key={colIndex} className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                        {value !== null ? String(value) : 'NULL'}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="text-gray-500 text-center py-4">No results found</p>
        )}
      </div>
    </div>
  );
}
