import React from 'react';
import { Camera, Shirt, Calendar, Users, Sparkles, TrendingUp, Award } from 'lucide-react';

export default function DashboardPage({ setActiveTab }) {
  const stats = [
    { label: 'Analyses Run', value: '1,240+', icon: Camera, color: 'from-pink-500 to-rose-500' },
    { label: 'Wardrobe Items', value: '85', icon: Shirt, color: 'from-purple-500 to-indigo-500' },
    { label: 'Outfits Planned', value: '14', icon: Calendar, color: 'from-blue-500 to-cyan-500' },
    { label: 'Community Posts', value: '342', icon: Users, color: 'from-emerald-500 to-teal-500' },
  ];

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      {/* Hero Banner */}
      <div className="bg-gradient-to-r from-purple-900/60 via-slate-800 to-pink-900/60 border border-purple-500/30 rounded-3xl p-8 sm:p-10 shadow-2xl relative overflow-hidden">
        <div className="max-w-xl space-y-4">
          <div className="inline-flex items-center gap-2 px-3 py-1 bg-pink-500/20 text-pink-300 border border-pink-500/30 rounded-full text-xs font-semibold">
            <Award className="w-3.5 h-3.5" />
            <span>CSE Minor Project — StyleAI</span>
          </div>
          <h2 className="text-4xl font-extrabold text-white tracking-tight">
            Personalized Outfit Recommendation Powered by Computer Vision
          </h2>
          <p className="text-slate-300 text-sm leading-relaxed">
            StyleAI extracts your skin tone (CIE Lab) and body shape ratios (MediaPipe Pose) to recommend outfits tailored for any occasion.
          </p>
          <button
            onClick={() => setActiveTab('analyze')}
            className="py-3 px-6 bg-purple-600 hover:bg-purple-500 text-white font-semibold rounded-xl text-sm shadow-lg shadow-purple-600/30 transition-all flex items-center gap-2 cursor-pointer"
          >
            <Sparkles className="w-4 h-4" /> Start AI Analysis
          </button>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        {stats.map((st, idx) => {
          const Icon = st.icon;
          return (
            <div key={idx} className="bg-slate-800/80 border border-slate-700/60 rounded-2xl p-5 shadow-lg space-y-3">
              <div className={`w-10 h-10 rounded-xl bg-gradient-to-tr ${st.color} flex items-center justify-center text-white shadow-md`}>
                <Icon className="w-5 h-5" />
              </div>
              <div>
                <p className="text-2xl font-bold text-slate-100 font-mono">{st.value}</p>
                <p className="text-xs text-slate-400 font-medium">{st.label}</p>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
