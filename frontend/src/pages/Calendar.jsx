import React from 'react';
import { Calendar as CalendarIcon, Clock, Plus } from 'lucide-react';

export default function CalendarPage() {
  const days = [
    { day: 'Mon', date: '28 Sep', outfit: 'Navy Tailored Blazer & Trousers', occasion: 'Interview' },
    { day: 'Tue', date: '29 Sep', outfit: 'Rust Linen Shirt & High-Waist Jeans', occasion: 'Casual' },
    { day: 'Wed', date: '30 Sep', outfit: 'Silk A-Line Kurta Set', occasion: 'Wedding' },
    { day: 'Thu', date: '01 Oct', outfit: 'White V-Neck Top & Wide-Leg Pants', occasion: 'Casual' },
    { day: 'Fri', date: '02 Oct', outfit: 'Emerald Green Velvet Silk Lehenga', occasion: 'Party' },
  ];

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-100 flex items-center gap-2">
          <CalendarIcon className="w-6 h-6 text-purple-400" /> Weekly Outfit Planner
        </h2>
        <p className="text-xs text-slate-400 mt-1">Schedule and assign personalized outfits to upcoming events & days.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
        {days.map((item, idx) => (
          <div key={idx} className="bg-slate-800/90 border border-slate-700/60 rounded-2xl p-4 shadow-lg space-y-3">
            <div className="flex justify-between items-center pb-2 border-b border-slate-700/40">
              <span className="font-bold text-slate-200 text-sm">{item.day}</span>
              <span className="text-xs text-purple-400 font-mono">{item.date}</span>
            </div>
            <div className="space-y-1">
              <span className="text-[10px] font-semibold text-emerald-400 uppercase tracking-wider">{item.occasion}</span>
              <p className="text-xs font-medium text-slate-300 leading-snug">{item.outfit}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
