import React from 'react';
import ProductCard from './ProductCard';
import { ShoppingBag } from 'lucide-react';

export default function OutfitGrid({ products }) {
  if (!products || products.length === 0) {
    return (
      <div className="bg-slate-800/50 border border-slate-700/50 rounded-2xl p-8 text-center text-slate-400">
        <ShoppingBag className="w-10 h-10 mx-auto text-slate-600 mb-2" />
        <p className="text-sm font-medium">No matching products found within the selected price range.</p>
        <p className="text-xs text-slate-500 mt-1">Try expanding your budget filter sliders.</p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h3 className="font-semibold text-slate-200 text-lg">Recommended Products & Best Pricing</h3>
        <span className="text-xs text-slate-400 font-mono">{products.length} Products Matched</span>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {products.map((product) => (
          <ProductCard key={product.product_id} product={product} />
        ))}
      </div>
    </div>
  );
}
