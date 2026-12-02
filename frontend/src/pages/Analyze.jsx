import React, { useState } from 'react';
import { Upload, Camera, Sparkles, Filter, AlertCircle, RefreshCw, Layers, CheckCircle2 } from 'lucide-react';
import { analyzePhoto } from '../api/client';
import SkinToneCard from '../components/SkinToneCard';
import BodyShapeCard from '../components/BodyShapeCard';
import ColorPalette from '../components/ColorPalette';
import OutfitGrid from '../components/OutfitGrid';

const OCCASIONS = [
  'Casual', 'Wedding', 'Interview', 'Party',
  'Formal', 'Date', 'Travel', 'Gym'
];

export default function AnalyzePage() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [occasion, setOccasion] = useState('Casual');
  const [budgetMax, setBudgetMax] = useState(10000);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      setSelectedFile(file);
      setPreviewUrl(URL.createObjectURL(file));
      setError(null);
    }
  };

  const handleAnalyze = async (e) => {
    e.preventDefault();
    if (!selectedFile) {
      setError('Please upload a front-facing photo first.');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const data = await analyzePhoto(selectedFile, occasion, 0, budgetMax);
      setResult(data);
    } catch (err) {
      console.error('Analysis error:', err);
      const detail = err.response?.data?.detail;
      const msg = typeof detail === 'string' ? detail : (err.message || 'Analysis failed. Please check your photo and try again.');
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      {/* Page Header */}
      <div className="text-center space-y-2 max-w-2xl mx-auto">
        <div className="inline-flex items-center gap-2 px-3 py-1 bg-purple-500/10 text-purple-300 border border-purple-500/30 rounded-full text-xs font-semibold">
          <Sparkles className="w-3.5 h-3.5 text-pink-400" />
          <span>AI Computer Vision Engine</span>
        </div>
        <h2 className="text-3xl font-extrabold text-slate-100">
          AI Styling & Fit Recommendation
        </h2>
        <p className="text-sm text-slate-400">
          Upload a clear front-facing photo to detect skin tone (CIE Lab), undertone (ITA°), and body shape ratios (MediaPipe Pose).
        </p>
      </div>

      {/* Input Section / Form */}
      <div className="bg-slate-800/80 border border-slate-700/60 rounded-3xl p-6 sm:p-8 shadow-2xl">
        <form onSubmit={handleAnalyze} className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* File Upload Dropzone */}
          <div className="lg:col-span-5 space-y-3">
            <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider">
              1. Upload Photo
            </label>
            <div className="relative border-2 border-dashed border-slate-700 hover:border-purple-500/60 rounded-2xl p-4 text-center cursor-pointer transition-colors bg-slate-900/50 min-h-[220px] flex flex-col items-center justify-center group">
              <input
                type="file"
                accept="image/jpeg,image/png,image/webp"
                onChange={handleFileChange}
                className="absolute inset-0 opacity-0 cursor-pointer z-10"
              />
              {previewUrl ? (
                <div className="relative w-full h-48 rounded-xl overflow-hidden">
                  <img src={previewUrl} alt="Preview" className="w-full h-full object-cover" />
                  <div className="absolute inset-0 bg-black/40 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center text-white text-xs font-semibold gap-1">
                    <Camera className="w-4 h-4" /> Change Photo
                  </div>
                </div>
              ) : (
                <div className="space-y-2">
                  <div className="w-12 h-12 rounded-2xl bg-purple-600/20 text-purple-400 flex items-center justify-center mx-auto group-hover:scale-110 transition-transform">
                    <Upload className="w-6 h-6" />
                  </div>
                  <p className="text-sm font-medium text-slate-200">Click or drag photo here</p>
                  <p className="text-xs text-slate-500">Supports JPG, PNG, WebP (Max 10MB)</p>
                </div>
              )}
            </div>
          </div>

          {/* Configuration Controls */}
          <div className="lg:col-span-7 space-y-6 flex flex-col justify-between">
            <div className="space-y-5">
              {/* Occasion Selector */}
              <div>
                <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-2">
                  2. Select Occasion
                </label>
                <div className="grid grid-cols-4 gap-2">
                  {OCCASIONS.map((occ) => (
                    <button
                      key={occ}
                      type="button"
                      onClick={() => setOccasion(occ)}
                      className={`py-2 px-3 rounded-xl text-xs font-medium border transition-all ${
                        occasion === occ
                          ? 'bg-purple-600 text-white border-purple-500 shadow-md shadow-purple-600/30'
                          : 'bg-slate-900/60 text-slate-400 border-slate-700/60 hover:border-slate-600'
                      }`}
                    >
                      {occ}
                    </button>
                  ))}
                </div>
              </div>

              {/* Budget Filter Slider */}
              <div>
                <div className="flex justify-between items-center mb-2">
                  <label className="text-xs font-semibold text-slate-300 uppercase tracking-wider">
                    3. Max Price Filter (₹)
                  </label>
                  <span className="text-xs font-mono font-bold text-purple-400">
                    ₹{budgetMax.toLocaleString('en-IN')}
                  </span>
                </div>
                <input
                  type="range"
                  min="1000"
                  max="20000"
                  step="500"
                  value={budgetMax}
                  onChange={(e) => setBudgetMax(Number(e.target.value))}
                  className="w-full accent-purple-500 bg-slate-900 h-2 rounded-lg cursor-pointer"
                />
              </div>
            </div>

            {/* Error Message */}
            {error && (
              <div className="p-3 bg-rose-500/10 border border-rose-500/30 text-rose-300 rounded-xl text-xs flex items-center gap-2">
                <AlertCircle className="w-4 h-4 shrink-0" />
                <span>{error}</span>
              </div>
            )}

            {/* Submit Button */}
            <button
              type="submit"
              disabled={loading || !selectedFile}
              className="w-full py-3.5 px-6 bg-gradient-to-r from-pink-500 to-purple-600 hover:from-pink-600 hover:to-purple-700 disabled:opacity-50 text-white rounded-xl font-semibold shadow-lg shadow-purple-600/25 transition-all flex items-center justify-center gap-2 cursor-pointer"
            >
              {loading ? (
                <>
                  <RefreshCw className="w-4 h-4 animate-spin" />
                  <span>Processing Vision Pipeline...</span>
                </>
              ) : (
                <>
                  <Sparkles className="w-4 h-4" />
                  <span>Analyze & Stylize</span>
                </>
              )}
            </button>
          </div>
        </form>
      </div>

      {/* Results View */}
      {result && (
        <div className="space-y-8 animate-fade-in">
          {/* Analysis Cards Grid */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <SkinToneCard skin={result.analysis?.skin} />
            <BodyShapeCard body={result.analysis?.body} />
            <ColorPalette palette={result.recommendation?.palette} />
          </div>

          {/* Styling Tip Banner */}
          {result.recommendation?.styling_tip && (
            <div className="bg-gradient-to-r from-purple-900/40 via-slate-800 to-pink-900/40 border border-purple-500/30 rounded-2xl p-5 text-slate-200 text-sm flex items-start gap-3 shadow-xl">
              <Sparkles className="w-5 h-5 text-purple-400 shrink-0 mt-0.5" />
              <div>
                <span className="font-semibold text-purple-300 block mb-1">Stylist Recommendation Tip</span>
                <p className="text-slate-300 text-xs leading-relaxed">{result.recommendation.styling_tip}</p>
              </div>
            </div>
          )}

          {/* Products Grid */}
          <OutfitGrid products={result.products} />
        </div>
      )}
    </div>
  );
}
