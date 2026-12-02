import React, { useState } from 'react';
import Navbar from './components/Navbar';
import DashboardPage from './pages/Dashboard';
import AnalyzePage from './pages/Analyze';
import WardrobePage from './pages/Wardrobe';
import CalendarPage from './pages/Calendar';
import CommunityPage from './pages/Community';
import ChatbotPage from './pages/Chatbot';

export default function App() {
  const [activeTab, setActiveTab] = useState('analyze');

  const renderTab = () => {
    switch (activeTab) {
      case 'dashboard':
        return <DashboardPage setActiveTab={setActiveTab} />;
      case 'analyze':
        return <AnalyzePage />;
      case 'wardrobe':
        return <WardrobePage />;
      case 'calendar':
        return <CalendarPage />;
      case 'community':
        return <CommunityPage />;
      case 'chatbot':
        return <ChatbotPage />;
      default:
        return <AnalyzePage />;
    }
  };

  return (
    <div className="min-h-screen bg-slate-900 text-slate-100 flex flex-col justify-between">
      <div>
        <Navbar activeTab={activeTab} setActiveTab={setActiveTab} />
        <main>{renderTab()}</main>
      </div>

      <footer className="border-t border-slate-800 py-6 text-center text-xs text-slate-500 font-mono">
        StyleAI Pro • B.Tech 7th Semester CSE Minor Project • OpenCV + MediaPipe + FastAPI + React
      </footer>
    </div>
  );
}
