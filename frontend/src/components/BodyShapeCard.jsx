import React from 'react';
import { UserCheck, Activity } from 'lucide-react';

export default function BodyShapeCard({ body }) {
  if (!body) return null;

  const { shape, confidence, ratios } = body;

  const shapeDescriptions = {
    Hourglass: 'Shoulders ≈ Hips with a well-defined waist (S2H ≈ 1.0, H2W > 1.25)',
    Pear: 'Hips wider than shoulders (S2H < 0.88)',
    InvertedTriangle: 'Shoulders broader than hips (S2H > 1.15)',
    Rectangle: 'Shoulders, waist, and hips aligned in balanced proportion',
    Apple: 'Fullness around midsection with waist ≈ hips',
    Unknown: 'Body shape estimated from available upper body features',
  };

  return (
    <div className="bg-slate-800/90 border border-slate-700/70 rounded-2xl p-5 shadow-xl">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <UserCheck className="w-5 h-5 text-purple-400" />
          <h3 className="font-semibold text-slate-200">Body Shape Detection</h3>
        </div>
        <span className="text-xs text-slate-400 font-mono">MediaPipe Pose</span>
      </div>

      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <div className="inline-flex items-center gap-2 px-3 py-1 bg-purple-500/20 text-purple-300 border border-purple-500/40 rounded-xl text-sm font-semibold">
            {shape}
          </div>
          <span className="text-xs text-purple-300/80 font-mono">
            {Math.round((confidence || 0.75) * 100)}% Confidence
          </span>
        </div>

        <p className="text-xs text-slate-300 leading-relaxed">
          {shapeDescriptions[shape] || shapeDescriptions.Rectangle}
        </p>

        {ratios && (
          <div className="grid grid-cols-3 gap-2 pt-2 border-t border-slate-700/50 text-center text-xs font-mono">
            <div className="bg-slate-900/60 p-2 rounded-xl border border-slate-700/40">
              <span className="text-slate-400 block text-[10px]">Shoulder/Hip</span>
              <span className="text-slate-200 font-bold">{ratios.shoulder_to_hip || '1.00'}</span>
            </div>
            <div className="bg-slate-900/60 p-2 rounded-xl border border-slate-700/40">
              <span className="text-slate-400 block text-[10px]">Shoulder/Waist</span>
              <span className="text-slate-200 font-bold">{ratios.shoulder_to_waist || '1.15'}</span>
            </div>
            <div className="bg-slate-900/60 p-2 rounded-xl border border-slate-700/40">
              <span className="text-slate-400 block text-[10px]">Hip/Waist</span>
              <span className="text-slate-200 font-bold">{ratios.hip_to_waist || '1.20'}</span>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
