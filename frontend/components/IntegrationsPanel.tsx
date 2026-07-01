'use client';

import { useState } from 'react';
import { Code, Terminal, Box, Layers, Copy, CheckCircle, ExternalLink } from 'lucide-react';

export default function IntegrationsPanel() {
  const [copiedIndex, setCopiedIndex] = useState<number | null>(null);

  const copyToClipboard = (text: string, index: number) => {
    navigator.clipboard.writeText(text);
    setCopiedIndex(index);
    setTimeout(() => setCopiedIndex(null), 2000);
  };

  const integrations = [
    {
      id: 'api',
      name: 'REST API',
      icon: Layers,
      description: 'Direct HTTP access to query endpoint',
      color: 'orange',
      endpoint: 'POST http://localhost:8000/api/query/',
      code: `curl -X POST http://localhost:8000/api/query/ \\
  -H "Content-Type: application/json" \\
  -d '{"question": "Show top 10 suppliers"}'`,
      docs: 'http://localhost:8000/docs',
    },
    {
      id: 'python',
      name: 'Python SDK',
      icon: Code,
      description: 'Pythonic interface for data queries',
      color: 'blue',
      endpoint: 'pip install -e sdk/python',
      code: `from data_copilot import DataCopilot

copilot = DataCopilot()
result = copilot.query("Show top 10 suppliers")
print(result['sql'])
print(result['results'])`,
      docs: null,
    },
    {
      id: 'javascript',
      name: 'JavaScript SDK',
      icon: Terminal,
      description: 'Node.js and browser compatible',
      color: 'yellow',
      endpoint: 'npm install @universal/data-copilot',
      code: `const DataCopilot = require('@universal/data-copilot');

const copilot = new DataCopilot();
const result = await copilot.query("Show top 10 suppliers");
console.log(result.sql);
console.log(result.results);`,
      docs: null,
    },
    {
      id: 'mcp',
      name: 'MCP Server',
      icon: Box,
      description: 'Claude Desktop integration via Model Context Protocol',
      color: 'purple',
      endpoint: 'Add to Claude Desktop config',
      code: `{
  "mcpServers": {
    "data-copilot": {
      "command": "python",
      "args": ["E:\\\\Universal-Data-Copilot\\\\run_mcp_server.py"]
    }
  }
}`,
      docs: null,
      configPath: '%APPDATA%\\Claude\\claude_desktop_config.json',
    },
  ];

  return (
    <div className="h-full flex flex-col bg-gray-50">
      {/* Header */}
      <div className="bg-gradient-to-r from-gray-900 to-gray-800 text-white px-8 py-6 border-b border-gray-700">
        <div className="max-w-7xl mx-auto">
          <div className="flex items-center space-x-3 mb-2">
            <Layers className="w-6 h-6 text-orange-400" />
            <h1 className="text-2xl font-bold">Integrations</h1>
          </div>
          <p className="text-gray-300">Access Data Copilot via API, SDKs, or MCP Server</p>
        </div>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-auto">
        <div className="max-w-7xl mx-auto px-8 py-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {integrations.map((integration, index) => {
              const Icon = integration.icon;
              const colorClasses = {
                orange: 'bg-orange-100 text-orange-600 border-orange-200',
                blue: 'bg-blue-100 text-blue-600 border-blue-200',
                yellow: 'bg-yellow-100 text-yellow-600 border-yellow-200',
                purple: 'bg-purple-100 text-purple-600 border-purple-200',
              }[integration.color];

              return (
                <div
                  key={integration.id}
                  className="bg-white rounded-lg border border-gray-200 shadow-sm hover:shadow-md transition-shadow"
                >
                  {/* Header */}
                  <div className="p-6 border-b border-gray-200">
                    <div className="flex items-start justify-between mb-3">
                      <div className={`p-3 rounded-lg ${colorClasses}`}>
                        <Icon className="w-6 h-6" />
                      </div>
                      {integration.docs && (
                        <a
                          href={integration.docs}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-sm text-orange-600 hover:text-orange-700 flex items-center gap-1"
                        >
                          <span>Docs</span>
                          <ExternalLink className="w-4 h-4" />
                        </a>
                      )}
                    </div>
                    <h3 className="text-xl font-bold text-gray-900 mb-2">
                      {integration.name}
                    </h3>
                    <p className="text-gray-600 text-sm">{integration.description}</p>
                  </div>

                  {/* Installation/Setup */}
                  <div className="px-6 py-4 bg-gray-50">
                    <div className="flex items-center justify-between">
                      <div className="flex-1">
                        <p className="text-xs text-gray-500 mb-1">
                          {integration.id === 'mcp' ? 'Configuration' : 'Installation'}
                        </p>
                        <code className="text-sm text-gray-700 font-mono">
                          {integration.endpoint}
                        </code>
                        {integration.configPath && (
                          <p className="text-xs text-gray-500 mt-1">
                            Config: <code className="text-gray-700">{integration.configPath}</code>
                          </p>
                        )}
                      </div>
                    </div>
                  </div>

                  {/* Code Example */}
                  <div className="p-6">
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-xs font-semibold text-gray-500 uppercase">
                        Example Usage
                      </span>
                      <button
                        onClick={() => copyToClipboard(integration.code, index)}
                        className="text-xs text-gray-500 hover:text-orange-600 flex items-center gap-1 transition-colors"
                      >
                        {copiedIndex === index ? (
                          <>
                            <CheckCircle className="w-4 h-4 text-green-600" />
                            <span className="text-green-600">Copied!</span>
                          </>
                        ) : (
                          <>
                            <Copy className="w-4 h-4" />
                            <span>Copy</span>
                          </>
                        )}
                      </button>
                    </div>
                    <div className="bg-gray-900 rounded-lg p-4 overflow-x-auto">
                      <pre className="text-sm text-gray-100 font-mono whitespace-pre">
                        {integration.code}
                      </pre>
                    </div>
                  </div>

                  {/* Status Badge */}
                  <div className="px-6 pb-6">
                    <div className="flex items-center gap-2">
                      <div className="w-2 h-2 rounded-full bg-green-500"></div>
                      <span className="text-xs text-gray-600">Available</span>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>

          {/* Additional Info */}
          <div className="mt-8 bg-blue-50 border border-blue-200 rounded-lg p-6">
            <h3 className="text-lg font-semibold text-blue-900 mb-3">
              Need Help Getting Started?
            </h3>
            <div className="space-y-2 text-sm text-blue-800">
              <p>
                <strong>REST API:</strong> Fastest way to integrate - just make HTTP requests
              </p>
              <p>
                <strong>Python SDK:</strong> Install from <code className="bg-blue-100 px-2 py-0.5 rounded">sdk/python/</code> directory
              </p>
              <p>
                <strong>JavaScript SDK:</strong> Works in Node.js and browsers - install from <code className="bg-blue-100 px-2 py-0.5 rounded">sdk/javascript/</code>
              </p>
              <p>
                <strong>MCP Server:</strong> Use with Claude Desktop - add config and restart Claude
              </p>
            </div>
          </div>

          {/* Token Usage Info */}
          <div className="mt-6 bg-orange-50 border border-orange-200 rounded-lg p-6">
            <h3 className="text-lg font-semibold text-orange-900 mb-3">
              Token Usage & Costs
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
              <div>
                <p className="text-orange-700 font-medium">Average Cost</p>
                <p className="text-2xl font-bold text-orange-900">$0.000001</p>
                <p className="text-xs text-orange-600">per query</p>
              </div>
              <div>
                <p className="text-orange-700 font-medium">Average Tokens</p>
                <p className="text-2xl font-bold text-orange-900">80-160</p>
                <p className="text-xs text-orange-600">per query</p>
              </div>
              <div>
                <p className="text-orange-700 font-medium">Model</p>
                <p className="text-2xl font-bold text-orange-900">GPT-4o</p>
                <p className="text-xs text-orange-600">$5/$15 per 1M tokens</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
