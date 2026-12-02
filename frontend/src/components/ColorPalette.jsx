import React from 'react';
import { Palette, XCircle, CheckCircle2 } from 'lucide-react';

export default function ColorPalette({ palette }) {
  if (!palette) return null;

  const { primary = [], secondary = [], avoid = [] } = palette;

  return (
    <div className="bg-slate-800/90 border border-slate-700/70 rounded-2xl p-5 shadow-xl space-y-4">
      <div className="flex items-center gap-2">
        <Palette className="w-5 h-5 text-indigo-400" />
        <h3 className="font-semibold text-slate-200">Personal Color Palette</h3>
      </div>

      {/* Recommended Primary */}
      <div>
        <div className="flex items-center gap-1.5 text-xs text-emerald-400 font-medium mb-2">
          <CheckCircle2 className="w-3.5 h-3.5" />
          <span>Recommended Primary Tones</span>
        </div>
        <div className="flex flex-wrap gap-2">
          {primary.map((hex, idx) => (
            <div key={idx} className="flex items-center gap-2 bg-slate-900/60 px-2.5 py-1.5 rounded-xl border border-slate-700/50">
              <span className="w-4 h-4 rounded-full border border-white/20 shadow-sm" style={{ backgroundColor: hex }} />
              <span className="text-xs font-mono text-slate-300">{hex}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Secondary Accents */}
      {secondary.length > 0 && (
        <div>
          <div className="text-xs text-slate-400 font-medium mb-2">Secondary / Neutral Accents</div>
          <div className="flex flex-wrap gap-2">
            {secondary.map((hex, idx) => (
              <div key={idx} className="flex items-center gap-2 bg-slate-900/40 px-2.5 py-1.5 rounded-xl border border-slate-700/30">
                <span className="w-4 h-4 rounded-full border border-white/20 shadow-sm" style={{ backgroundColor: hex }} />
                <span className="text-xs font-mono text-slate-400">{hex}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Colors to Avoid */}
      {avoid.length > 0 && (
        <div className="pt-2 border-t border-slate-700/40">
          <div className="flex items-center gap-1.5 text-xs text-rose-400 font-medium mb-2">
            <XCircle className="w-3.5 h-3.5" />
            <span>Colors to Avoid</span>
          </div>
          <div className="flex flex-wrap gap-2">
            {avoid.map((hex, idx) => (
              <div key={idx} className="flex items-center gap-2 bg-rose-950/20 px-2.5 py-1.5 rounded-xl border border-rose-800/30">
                <span className="w-4 h-4 rounded-full border border-white/20 opacity-70" style={{ backgroundColor: hex }} />
                <span className="text-xs font-mono text-rose-300/80">{hex}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
