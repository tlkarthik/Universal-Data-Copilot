'use client';

import {
  Home,
  History,
  BarChart3,
  Settings,
  Database,
  RefreshCw,
  ChevronLeft,
  ChevronRight,
  Layers
} from 'lucide-react';
import { useState } from 'react';

interface SidebarProps {
  currentView: string;
  onViewChange: (view: string) => void;
  onResetOnboarding: () => void;
  queryHistory: Array<any>;
}

export default function Sidebar({
  currentView,
  onViewChange,
  onResetOnboarding,
  queryHistory
}: SidebarProps) {
  const [isCollapsed, setIsCollapsed] = useState(false);

  const menuItems = [
    { id: 'query', icon: Home, label: 'Query Interface', badge: null },
    { id: 'history', icon: History, label: 'History', badge: queryHistory.length > 0 ? queryHistory.length : null },
    { id: 'integrations', icon: Layers, label: 'Integrations', badge: null },
    { id: 'analytics', icon: BarChart3, label: 'Analytics', wip: true },
    { id: 'settings', icon: Settings, label: 'Settings', badge: null },
  ];

  return (
    <div
      className={`bg-gradient-to-b from-gray-900 to-gray-800 text-white transition-all duration-300 ${
        isCollapsed ? 'w-20' : 'w-64'
      } flex flex-col border-r border-gray-700`}
    >
      {/* Header */}
      <div className="p-6 border-b border-gray-700">
        <div className="flex items-center justify-between">
          {!isCollapsed && (
            <div className="flex items-center space-x-3">
              <Database className="w-8 h-8 text-orange-400" />
              <div>
                <h1 className="font-bold text-lg">Data Copilot</h1>
                <p className="text-xs text-gray-400">Procurement AI</p>
              </div>
            </div>
          )}
          {isCollapsed && <Database className="w-8 h-8 text-orange-400 mx-auto" />}
        </div>
      </div>

      {/* Menu */}
      <nav className="flex-1 p-4 space-y-2">
        {menuItems.map((item) => {
          const Icon = item.icon;
          const isActive = currentView === item.id;

          return (
            <button
              key={item.id}
              onClick={() => onViewChange(item.id)}
              className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg transition-all ${
                isActive
                  ? 'bg-orange-600 text-white shadow-lg'
                  : 'text-gray-300 hover:bg-gray-700 hover:text-white'
              }`}
              title={isCollapsed ? item.label : undefined}
            >
              <Icon className="w-5 h-5 flex-shrink-0" />
              {!isCollapsed && (
                <>
                  <span className="flex-1 text-left font-medium">{item.label}</span>
                  {item.wip && (
                    <span className="text-[10px] bg-yellow-600 text-white px-2 py-0.5 rounded-full font-semibold">
                      WIP
                    </span>
                  )}
                  {item.badge !== null && item.badge > 0 && (
                    <span className="text-xs bg-orange-500 text-white px-2 py-0.5 rounded-full font-semibold">
                      {item.badge}
                    </span>
                  )}
                </>
              )}
            </button>
          );
        })}
      </nav>

      {/* Footer */}
      <div className="p-4 border-t border-gray-700 space-y-2">
        <button
          onClick={onResetOnboarding}
          className="w-full flex items-center space-x-3 px-4 py-3 rounded-lg text-gray-300 hover:bg-gray-700 hover:text-white transition-all"
          title={isCollapsed ? 'Reset Onboarding' : undefined}
        >
          <RefreshCw className="w-5 h-5 flex-shrink-0" />
          {!isCollapsed && <span className="flex-1 text-left font-medium">Reset Onboarding</span>}
        </button>

        <button
          onClick={() => setIsCollapsed(!isCollapsed)}
          className="w-full flex items-center justify-center px-4 py-2 rounded-lg text-gray-400 hover:bg-gray-700 hover:text-white transition-all"
        >
          {isCollapsed ? (
            <ChevronRight className="w-5 h-5" />
          ) : (
            <>
              <ChevronLeft className="w-5 h-5 mr-2" />
              <span className="text-sm">Collapse</span>
            </>
          )}
        </button>
      </div>
    </div>
  );
}
