import React, { useState } from 'react';
import { Heart, MessageCircle, Share2, Sparkles, Send } from 'lucide-react';

const POSTS = [
  {
    id: 1,
    author: 'Priya Sharma',
    avatar: 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=150',
    time: '2h ago',
    image: 'https://images.unsplash.com/photo-1515886657613-9f3515b0c78f?w=600',
    caption: 'Styled this terracotta wrap top for a brunch date! StyleAI matched it with my warm skin undertone. ✨',
    likes: 42,
    tags: ['#Terracotta', '#WarmUndertone', '#StyleAI'],
  },
  {
    id: 2,
    author: 'Rohan Mehta',
    avatar: 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150',
    time: '5h ago',
    image: 'https://images.unsplash.com/photo-1548883354-7622d03aca27?w=600',
    caption: 'Navy blazer for my tech interview today. Fitted perfectly according to the Inverted Triangle shape tip.',
    likes: 89,
    tags: ['#InterviewOutfit', '#FormalStyle'],
  }
];

export default function CommunityPage() {
  const [liked, setLiked] = useState({});

  const toggleLike = (id) => {
    setLiked(prev => ({ ...prev, [id]: !prev[id] }));
  };

  return (
    <div className="max-w-3xl mx-auto px-4 py-8 space-y-6">
      <div className="text-center space-y-1">
        <h2 className="text-2xl font-bold text-slate-100">OOTD Community Feed</h2>
        <p className="text-xs text-slate-400">Discover outfit inspirations from other fashion enthusiasts.</p>
      </div>

      <div className="space-y-6">
        {POSTS.map((post) => (
          <div key={post.id} className="bg-slate-800/90 border border-slate-700/60 rounded-3xl overflow-hidden shadow-xl space-y-4 p-5">
            <div className="flex items-center gap-3">
              <img src={post.avatar} alt={post.author} className="w-10 h-10 rounded-full object-cover border border-purple-500/40" />
              <div>
                <h4 className="font-semibold text-slate-200 text-sm">{post.author}</h4>
                <p className="text-[10px] text-slate-500 font-mono">{post.time}</p>
              </div>
            </div>

            <div className="rounded-2xl overflow-hidden bg-slate-900 max-h-[400px]">
              <img src={post.image} alt="OOTD" className="w-full h-full object-cover" />
            </div>

            <p className="text-xs text-slate-300 leading-relaxed">{post.caption}</p>

            <div className="flex items-center gap-4 pt-2 border-t border-slate-700/40 text-xs text-slate-400">
              <button
                onClick={() => toggleLike(post.id)}
                className={`flex items-center gap-1.5 font-medium transition-colors ${
                  liked[post.id] ? 'text-rose-400' : 'hover:text-slate-200'
                }`}
              >
                <Heart className={`w-4 h-4 ${liked[post.id] ? 'fill-rose-400' : ''}`} />
                <span>{post.likes + (liked[post.id] ? 1 : 0)}</span>
              </button>
              <button className="flex items-center gap-1.5 hover:text-slate-200">
                <MessageCircle className="w-4 h-4" /> 8
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
