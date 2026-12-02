import React from 'react';
import { Sparkles, Shirt, Calendar, Users, MessageSquare, Camera } from 'lucide-react';

export default function Navbar({ activeTab, setActiveTab }) {
  const navItems = [
    { id: 'analyze', label: 'AI Analyzer', icon: Camera },
    { id: 'wardrobe', label: 'Digital Wardrobe', icon: Shirt },
    { id: 'calendar', label: 'Outfit Planner', icon: Calendar },
    { id: 'community', label: 'OOTD Feed', icon: Users },
    { id: 'chatbot', label: 'StyleAI Chat', icon: MessageSquare },
  ];

  return (
    <header className="bg-slate-800/80 backdrop-blur border-b border-slate-700/60 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        {/* Logo */}
        <div className="flex items-center gap-3 cursor-pointer" onClick={() => setActiveTab('analyze')}>
          <div className="p-2 bg-gradient-to-tr from-pink-500 to-violet-600 rounded-xl shadow-lg shadow-pink-500/20">
            <Sparkles className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="font-bold text-lg bg-gradient-to-r from-pink-400 via-purple-300 to-indigo-400 bg-clip-text text-transparent">
              StyleAI Pro
            </h1>
            <p className="text-[10px] text-slate-400 -mt-1 font-mono">B.Tech Minor Project</p>
          </div>
        </div>

        {/* Navigation Tabs */}
        <nav className="flex items-center gap-1 sm:gap-2">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setActiveTab(item.id)}
                className={`flex items-center gap-2 px-3.5 py-2 rounded-xl text-sm font-medium transition-all ${
                  isActive
                    ? 'bg-purple-600/30 text-purple-300 border border-purple-500/40 shadow-sm'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-slate-700/40'
                }`}
              >
                <Icon className={`w-4 h-4 ${isActive ? 'text-purple-400' : 'text-slate-400'}`} />
                <span className="hidden md:inline">{item.label}</span>
              </button>
            );
          })}
        </nav>
      </div>
    </header>
  );
}
