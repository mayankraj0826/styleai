import React, { useState } from 'react';
import { Send, Sparkles, Bot, User } from 'lucide-react';

export default function ChatbotPage() {
  const [messages, setMessages] = useState([
    { role: 'assistant', text: 'Hello! I am StyleAI Bot. Ask me anything about outfit combinations, color theory, or styling advice!' }
  ]);
  const [input, setInput] = useState('');

  const handleSend = (e) => {
    e.preventDefault();
    if (!input.trim()) return;

    const newMsgs = [...messages, { role: 'user', text: input }];
    setMessages(newMsgs);
    setInput('');

    // Simulate AI response
    setTimeout(() => {
      setMessages([...newMsgs, {
        role: 'assistant',
        text: 'For warm skin undertones with an Hourglass body shape, warm golden or terracotta wrap dresses combined with gold accessories create a stunning, balanced look!'
      }]);
    }, 600);
  };

  return (
    <div className="max-w-3xl mx-auto px-4 py-8 space-y-4">
      <div className="text-center space-y-1">
        <h2 className="text-2xl font-bold text-slate-100 flex items-center justify-center gap-2">
          <Bot className="w-6 h-6 text-purple-400" /> StyleAI Assistant
        </h2>
        <p className="text-xs text-slate-400">Interactive fashion & color theory assistant.</p>
      </div>

      <div className="bg-slate-800/90 border border-slate-700/60 rounded-3xl p-4 sm:p-6 shadow-2xl h-[450px] flex flex-col justify-between">
        {/* Messages */}
        <div className="overflow-y-auto space-y-3 pr-2 flex-1">
          {messages.map((m, idx) => (
            <div key={idx} className={`flex items-start gap-2.5 ${m.role === 'user' ? 'flex-row-reverse' : ''}`}>
              <div className={`w-7 h-7 rounded-xl flex items-center justify-center shrink-0 ${
                m.role === 'user' ? 'bg-purple-600 text-white' : 'bg-pink-600 text-white'
              }`}>
                {m.role === 'user' ? <User className="w-4 h-4" /> : <Bot className="w-4 h-4" />}
              </div>
              <div className={`p-3 rounded-2xl text-xs max-w-[80%] leading-relaxed ${
                m.role === 'user' ? 'bg-purple-600 text-white' : 'bg-slate-900 text-slate-200 border border-slate-700/50'
              }`}>
                {m.text}
              </div>
            </div>
          ))}
        </div>

        {/* Input */}
        <form onSubmit={handleSend} className="pt-3 border-t border-slate-700/50 flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask StyleAI for fashion advice..."
            className="flex-1 bg-slate-900 border border-slate-700 rounded-xl px-4 py-2.5 text-xs text-slate-100 focus:outline-none focus:border-purple-500"
          />
          <button type="submit" className="p-2.5 bg-purple-600 hover:bg-purple-500 text-white rounded-xl shadow cursor-pointer">
            <Send className="w-4 h-4" />
          </button>
        </form>
      </div>
    </div>
  );
}
