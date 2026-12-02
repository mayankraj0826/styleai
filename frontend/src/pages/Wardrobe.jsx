import React, { useState } from 'react';
import { Shirt, Plus, Tag, Trash2, Filter } from 'lucide-react';

const INITIAL_ITEMS = [
  { id: 1, title: 'Rust Linen Shirt', category: 'Tops', color: 'Rust', hex: '#C8813A', occasion: 'Casual', image: 'https://images.unsplash.com/photo-1598033129183-c4f50c736f10?w=400' },
  { id: 2, title: 'High-Waist Dark Denim Jeans', category: 'Bottoms', color: 'Blue', hex: '#2B4C7E', occasion: 'Casual', image: 'https://images.unsplash.com/photo-1541099649105-f69ad21f3246?w=400' },
  { id: 3, title: 'Navy Tailored Blazer', category: 'Outerwear', color: 'Navy', hex: '#191970', occasion: 'Interview', image: 'https://images.unsplash.com/photo-1548883354-7622d03aca27?w=400' },
  { id: 4, title: 'Silk A-Line Kurta Set', category: 'Ethnic', color: 'Mustard', hex: '#D4AF37', occasion: 'Wedding', image: 'https://images.unsplash.com/photo-1610030469983-98e550d6193c?w=400' },
];

export default function WardrobePage() {
  const [items, setItems] = useState(INITIAL_ITEMS);
  const [categoryFilter, setCategoryFilter] = useState('All');

  const filteredItems = categoryFilter === 'All'
    ? items
    : items.filter(it => it.category === categoryFilter);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-slate-100 flex items-center gap-2">
            <Shirt className="w-6 h-6 text-purple-400" /> Digital Wardrobe Manager
          </h2>
          <p className="text-xs text-slate-400 mt-1">Upload, tag, and organize your clothing collection by category & color.</p>
        </div>

        {/* Filter Pills */}
        <div className="flex items-center gap-2 overflow-x-auto pb-2 sm:pb-0">
          {['All', 'Tops', 'Bottoms', 'Outerwear', 'Ethnic'].map((cat) => (
            <button
              key={cat}
              onClick={() => setCategoryFilter(cat)}
              className={`px-3 py-1.5 rounded-xl text-xs font-medium border transition-all ${
                categoryFilter === cat
                  ? 'bg-purple-600 text-white border-purple-500'
                  : 'bg-slate-800 text-slate-400 border-slate-700/60 hover:text-slate-200'
              }`}
            >
              {cat}
            </button>
          ))}
        </div>
      </div>

      {/* Wardrobe Grid */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
        {filteredItems.map((item) => (
          <div key={item.id} className="bg-slate-800/90 border border-slate-700/60 rounded-2xl overflow-hidden shadow-lg group">
            <div className="relative h-44 bg-slate-900 overflow-hidden">
              <img src={item.image} alt={item.title} className="w-full h-full object-cover group-hover:scale-105 transition-transform" />
              <div className="absolute top-2 right-2 w-4 h-4 rounded-full border border-white/40 shadow" style={{ backgroundColor: item.hex }} title={item.color} />
            </div>
            <div className="p-3.5 space-y-1">
              <span className="text-[10px] font-bold uppercase tracking-wider text-purple-400">{item.category} • {item.occasion}</span>
              <h4 className="font-medium text-slate-200 text-xs line-clamp-1">{item.title}</h4>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
