import React from 'react';
import { ShoppingBag, Star, Tag, ExternalLink } from 'lucide-react';

export default function ProductCard({ product }) {
  if (!product) return null;

  const {
    title,
    brand,
    price_inr,
    original_price_inr,
    discount_pct,
    color,
    color_hex,
    image_url,
    product_url,
    match_score,
    rating = 4.7
  } = product;

  return (
    <div className="bg-slate-800/90 border border-slate-700/60 rounded-2xl overflow-hidden shadow-xl hover:border-purple-500/50 transition-all group flex flex-col justify-between">
      <div>
        {/* Product Image */}
        <div className="relative h-56 overflow-hidden bg-slate-900">
          <img
            src={image_url}
            alt={title}
            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
          />
          <div className="absolute top-2 left-2 flex gap-1.5 flex-wrap">
            <span className="px-2 py-1 bg-purple-600/90 text-white text-[11px] font-bold rounded-lg backdrop-blur">
              {Math.round(match_score * 100)}% Match
            </span>
            {discount_pct && (
              <span className="px-2 py-1 bg-emerald-600/90 text-white text-[11px] font-bold rounded-lg backdrop-blur flex items-center gap-1">
                <Tag className="w-3 h-3" /> {discount_pct}% OFF
              </span>
            )}
          </div>
          {color_hex && (
            <div className="absolute bottom-2 right-2 w-5 h-5 rounded-full border border-white/40 shadow" style={{ backgroundColor: color_hex }} title={color} />
          )}
        </div>

        {/* Info */}
        <div className="p-4 space-y-2">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span className="font-semibold text-purple-400 uppercase tracking-wider">{brand}</span>
            <div className="flex items-center gap-1 text-amber-400">
              <Star className="w-3.5 h-3.5 fill-amber-400" />
              <span className="font-mono">{rating}</span>
            </div>
          </div>

          <h4 className="font-medium text-slate-100 text-sm line-clamp-2 group-hover:text-purple-300 transition-colors">
            {title}
          </h4>
        </div>
      </div>

      {/* Pricing & CTA */}
      <div className="p-4 pt-0 space-y-3">
        <div className="flex items-baseline gap-2">
          <span className="text-lg font-bold text-slate-100 font-mono">₹{price_inr.toLocaleString('en-IN')}</span>
          {original_price_inr && (
            <span className="text-xs text-slate-500 line-through font-mono">₹{original_price_inr.toLocaleString('en-IN')}</span>
          )}
        </div>

        <a
          href={product_url}
          target="_blank"
          rel="noopener noreferrer"
          className="w-full py-2.5 px-3 bg-purple-600 hover:bg-purple-500 text-white rounded-xl text-xs font-semibold flex items-center justify-center gap-2 transition-all shadow-md shadow-purple-600/20"
        >
          <ShoppingBag className="w-4 h-4" />
          <span>View Product</span>
          <ExternalLink className="w-3 h-3 opacity-70" />
        </a>
      </div>
    </div>
  );
}
