'use client';

import { useState } from 'react';
import {
  ChevronDown,
  ChevronUp,
  Search,
  Calendar,
  Clock,
  DollarSign,
  Zap,
  Database,
  Code,
  Filter,
  X
} from 'lucide-react';
import { QueryResponse } from '@/lib/api';

interface HistoryPanelProps {
  queryHistory: Array<{
    question: string;
    response: QueryResponse;
    timestamp: Date;
  }>;
}

export default function HistoryPanel({ queryHistory }: HistoryPanelProps) {
  const [expandedIndex, setExpandedIndex] = useState<number | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [dateFilter, setDateFilter] = useState('');

  // Filter history
  const filteredHistory = queryHistory.filter(item => {
    const matchesSearch = item.question.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesDate = dateFilter ? item.timestamp.toLocaleDateString() === new Date(dateFilter).toLocaleDateString() : true;
    return matchesSearch && matchesDate;
  });

  const toggleExpand = (index: number) => {
    setExpandedIndex(expandedIndex === index ? null : index);
  };

  return (
    <div className="p-8">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Query History</h1>
        <div className="text-sm text-gray-600">
          <span className="font-medium">{queryHistory.length}</span> queries • Last 10 saved locally
        </div>
      </div>

      {/* Search & Filter Bar */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4 mb-6">
        <div className="flex flex-col md:flex-row gap-4">
          {/* Search */}
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              placeholder="Search queries..."
              className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent"
            />
            {searchTerm && (
              <button
                onClick={() => setSearchTerm('')}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600"
              >
                <X className="w-4 h-4" />
              </button>
            )}
          </div>

          {/* Date Filter */}
          <div className="relative">
            <Calendar className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="date"
              value={dateFilter}
              onChange={(e) => setDateFilter(e.target.value)}
              className="pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent"
            />
          </div>

          {/* Clear Filters */}
          {(searchTerm || dateFilter) && (
            <button
              onClick={() => {
                setSearchTerm('');
                setDateFilter('');
              }}
              className="px-4 py-2 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-lg transition-colors flex items-center gap-2"
            >
              <X className="w-4 h-4" />
              Clear
            </button>
          )}
        </div>

        {/* Results count */}
        {(searchTerm || dateFilter) && (
          <div className="mt-3 text-sm text-gray-600">
            Showing {filteredHistory.length} of {queryHistory.length} queries
          </div>
        )}
      </div>


      {/* Query List */}
      {filteredHistory.length === 0 ? (
        <div className="text-center py-12 bg-white rounded-lg border border-gray-200">
          <p className="text-gray-500">
            {queryHistory.length === 0 ? 'No queries yet. Start by asking a question!' : 'No queries match your search.'}
          </p>
        </div>
      ) : (
        <div className="space-y-2">
          {filteredHistory.map((item, index) => {
            const isExpanded = expandedIndex === index;
            const hasResults = item.response.results && item.response.results.length > 0;

            return (
              <div
                key={index}
                className="bg-white rounded-lg border border-gray-200 hover:border-orange-300 transition-colors overflow-hidden"
              >
                {/* Collapsed View - Clickable */}
                <button
                  onClick={() => toggleExpand(index)}
                  className="w-full px-6 py-4 flex items-center gap-4 hover:bg-gray-50 transition-colors text-left"
                >
                  {/* Query Number */}
                  <div className="flex-shrink-0 w-12 h-12 rounded-full bg-orange-100 flex items-center justify-center">
                    <span className="text-sm font-bold text-orange-600">#{queryHistory.length - index}</span>
                  </div>

                  {/* Question */}
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-semibold text-gray-900 truncate">
                      {item.question}
                    </p>
                    <p className="text-xs text-gray-500 mt-1">
                      {item.timestamp.toLocaleString()}
                    </p>
                  </div>

                  {/* Quick Metrics */}
                  <div className="hidden md:flex items-center gap-6">
                    <div className="text-center">
                      <p className="text-xs text-gray-500">Rows</p>
                      <p className="text-sm font-bold text-gray-900">{item.response.row_count}</p>
                    </div>
                    <div className="text-center">
                      <p className="text-xs text-gray-500">Time</p>
                      <p className="text-sm font-bold text-blue-600">{item.response.execution_time_ms.toFixed(0)}ms</p>
                    </div>
                    <div className="text-center">
                      <p className="text-xs text-gray-500">Tokens</p>
                      <p className="text-sm font-bold text-orange-600">{item.response.total_tokens || '-'}</p>
                    </div>
                    <div className="text-center">
                      <p className="text-xs text-gray-500">Cost</p>
                      <p className="text-sm font-bold text-green-600">
                        ${item.response.cost_usd ? item.response.cost_usd.toFixed(6) : '0'}
                      </p>
                    </div>
                  </div>

                  {/* Expand Icon */}
                  <div className="flex-shrink-0">
                    {isExpanded ? (
                      <ChevronUp className="w-5 h-5 text-gray-400" />
                    ) : (
                      <ChevronDown className="w-5 h-5 text-gray-400" />
                    )}
                  </div>
                </button>

                {/* Expanded View */}
                {isExpanded && (
                  <div className="border-t border-gray-200">
                    {/* Detailed Metrics */}
                    <div className="px-6 py-4 bg-gray-50 border-b border-gray-200">
                      <h4 className="text-xs font-semibold text-gray-700 uppercase mb-3">Performance Metrics</h4>
                      <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
                        <div className="bg-white p-3 rounded-lg border border-gray-200">
                          <p className="text-xs text-gray-500 mb-1">Rows Returned</p>
                          <p className="text-xl font-bold text-gray-900">{item.response.row_count}</p>
                        </div>
                        <div className="bg-white p-3 rounded-lg border border-gray-200">
                          <p className="text-xs text-gray-500 mb-1">Execution Time</p>
                          <p className="text-xl font-bold text-blue-600">{item.response.execution_time_ms.toFixed(0)}ms</p>
                        </div>
                        <div className="bg-white p-3 rounded-lg border border-gray-200">
                          <p className="text-xs text-gray-500 mb-1">Confidence</p>
                          <p className="text-xl font-bold text-purple-600">{(item.response.confidence * 100).toFixed(0)}%</p>
                        </div>
                        <div className="bg-white p-3 rounded-lg border border-gray-200">
                          <p className="text-xs text-gray-500 mb-1">Total Tokens</p>
                          <p className="text-xl font-bold text-orange-600">{item.response.total_tokens || 'N/A'}</p>
                          {item.response.prompt_tokens && (
                            <p className="text-xs text-gray-500 mt-1">
                              {item.response.prompt_tokens} + {item.response.completion_tokens}
                            </p>
                          )}
                        </div>
                        <div className="bg-white p-3 rounded-lg border border-gray-200">
                          <p className="text-xs text-gray-500 mb-1">Cost (USD)</p>
                          <p className="text-xl font-bold text-green-600">
                            ${item.response.cost_usd ? item.response.cost_usd.toFixed(6) : '0'}
                          </p>
                        </div>
                      </div>
                    </div>

                    {/* Intent */}
                    {item.response.intent && (
                      <div className="px-6 py-4 border-b border-gray-200">
                        <h4 className="text-xs font-semibold text-gray-700 uppercase mb-2 flex items-center gap-2">
                          <Filter className="w-4 h-4" />
                          Extracted Intent
                        </h4>
                        <div className="flex flex-wrap gap-2">
                          {item.response.intent.entities?.length > 0 && (
                            <span className="px-3 py-1 bg-blue-50 text-blue-700 text-sm rounded-full border border-blue-200">
                              Entities: {item.response.intent.entities.join(', ')}
                            </span>
                          )}
                          {item.response.intent.metric && (
                            <span className="px-3 py-1 bg-purple-50 text-purple-700 text-sm rounded-full border border-purple-200">
                              Metric: {item.response.intent.metric}
                            </span>
                          )}
                          {item.response.intent.aggregation && (
                            <span className="px-3 py-1 bg-green-50 text-green-700 text-sm rounded-full border border-green-200">
                              Aggregation: {item.response.intent.aggregation}
                            </span>
                          )}
                          {item.response.intent.limit && (
                            <span className="px-3 py-1 bg-orange-50 text-orange-700 text-sm rounded-full border border-orange-200">
                              Limit: {item.response.intent.limit}
                            </span>
                          )}
                        </div>
                      </div>
                    )}

                    {/* SQL */}
                    <div className="px-6 py-4 bg-gray-900 border-b border-gray-700">
                      <h4 className="text-xs font-semibold text-gray-300 uppercase mb-2 flex items-center gap-2">
                        <Code className="w-4 h-4" />
                        Generated SQL
                      </h4>
                      <pre className="text-sm text-green-400 font-mono overflow-x-auto">
                        {item.response.sql}
                      </pre>
                    </div>

                    {/* Results Table */}
                    {hasResults && (
                      <div className="px-6 py-4 border-b border-gray-200">
                        <h4 className="text-xs font-semibold text-gray-700 uppercase mb-3 flex items-center gap-2">
                          <Database className="w-4 h-4" />
                          Query Results ({item.response.row_count} rows)
                        </h4>
                        <div className="overflow-x-auto max-h-96 overflow-y-auto">
                          <table className="min-w-full border border-gray-300">
                            <thead className="bg-gray-100 sticky top-0">
                              <tr>
                                {Object.keys(item.response.results[0]).map((key) => (
                                  <th
                                    key={key}
                                    className="px-4 py-2 text-left text-xs font-semibold text-gray-700 uppercase border-b border-gray-300"
                                  >
                                    {key}
                                  </th>
                                ))}
                              </tr>
                            </thead>
                            <tbody>
                              {item.response.results.map((row, rowIndex) => (
                                <tr
                                  key={rowIndex}
                                  className={rowIndex % 2 === 0 ? 'bg-white' : 'bg-gray-50'}
                                >
                                  {Object.values(row).map((value, cellIndex) => (
                                    <td
                                      key={cellIndex}
                                      className="px-4 py-2 text-sm text-gray-900 border-b border-gray-200"
                                    >
                                      {value !== null && value !== undefined ? String(value) : '-'}
                                    </td>
                                  ))}
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </div>
                      </div>
                    )}

                    {/* Explanation */}
                    {item.response.explanation && (
                      <div className="px-6 py-3 bg-blue-50">
                        <p className="text-sm text-blue-800">
                          <span className="font-medium">💡 Explanation:</span> {item.response.explanation}
                        </p>
                      </div>
                    )}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
