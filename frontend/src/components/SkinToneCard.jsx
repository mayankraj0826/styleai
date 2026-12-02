import React from 'react';
import { Palette, Flame, Snowflake, Scale } from 'lucide-react';

export default function SkinToneCard({ skin }) {
  if (!skin) return null;

  const { dominant_hex, undertone, undertone_confidence, ita_angle, skin_tone_label } = skin;

  const getUndertoneBadge = () => {
    switch (undertone) {
      case 'Warm':
        return {
          icon: Flame,
          bg: 'bg-amber-500/20 text-amber-300 border-amber-500/40',
          label: 'Warm Undertone (Golden/Yellow)',
        };
      case 'Cool':
        return {
          icon: Snowflake,
          bg: 'bg-sky-500/20 text-sky-300 border-sky-500/40',
          label: 'Cool Undertone (Rosy/Pink)',
        };
      default:
        return {
          icon: Scale,
          bg: 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40',
          label: 'Neutral Undertone (Balanced)',
        };
    }
  };

  const badge = getUndertoneBadge();
  const BadgeIcon = badge.icon;

  return (
    <div className="bg-slate-800/90 border border-slate-700/70 rounded-2xl p-5 shadow-xl">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <Palette className="w-5 h-5 text-pink-400" />
          <h3 className="font-semibold text-slate-200">Skin Tone Analysis</h3>
        </div>
        <span className="text-xs text-slate-400 font-mono">CIE Lab K-Means</span>
      </div>

      <div className="flex items-center gap-4">
        {/* Dominant Color Swatch */}
        <div className="relative">
          <div
            className="w-16 h-16 rounded-2xl shadow-inner border-2 border-white/20"
            style={{ backgroundColor: dominant_hex || '#C49A6C' }}
          />
          <div className="absolute -bottom-1 -right-1 px-1.5 py-0.5 bg-slate-900/90 text-[10px] font-mono rounded text-slate-300 border border-slate-700">
            {dominant_hex}
          </div>
        </div>

        {/* Details */}
        <div className="space-y-1.5 flex-1">
          <div className="flex items-center gap-2">
            <span className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-medium border ${badge.bg}`}>
              <BadgeIcon className="w-3.5 h-3.5" />
              {undertone} ({Math.round(undertone_confidence * 100)}%)
            </span>
          </div>
          <p className="text-sm font-medium text-slate-200">{skin_tone_label}</p>
          <div className="flex items-center gap-3 text-xs text-slate-400 font-mono">
            <span>ITA°: {ita_angle}°</span>
          </div>
        </div>
      </div>
    </div>
  );
}
