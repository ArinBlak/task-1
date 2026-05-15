"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Star, ChevronDown, ChevronUp, ShoppingBag, Zap, ShieldCheck } from "lucide-react";
import type { Product } from "@/types";

interface Props {
  product: Partial<Product> & { name: string; brand: string; price_inr: number; rating: number };
  compact?: boolean;
}

export default function ProductCard({ product, compact = false }: Props) {
  const [expanded, setExpanded] = useState(false);

  return (
    <motion.div
      layout
      initial={{ opacity: 0, y: 15 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ y: -8 }}
      className="group relative flex flex-col bg-white rounded-[2.5rem] shadow-premium hover:shadow-elevated transition-all duration-500 overflow-hidden"
      style={{ padding: '32px', boxSizing: 'border-box' }}
    >
      {/* Visual Accent */}
      <div className="absolute top-0 right-0 w-32 h-32 bg-sage-50 rounded-bl-[5rem] -mr-12 -mt-12 group-hover:scale-110 transition-transform duration-700" />

      {/* Brand & Badge */}
      <div className="flex items-center justify-between mb-5 relative z-10">
        <span className="text-[10px] font-bold text-sage-600 uppercase tracking-[0.2em]">{product.brand}</span>
        <div className="flex items-center gap-1.5 px-3 py-1 bg-amber-50 text-amber-600 rounded-lg text-[10px] font-bold shadow-sm">
          <Star size={10} fill="currentColor" /> {product.rating}
        </div>
      </div>

      {/* Title & Price */}
      <div className="mb-6 relative z-10" style={{ paddingLeft: '4px' }}>
        <h3 className="text-lg font-bold text-slate-800 leading-snug mb-2 line-clamp-2 min-h-[3.5rem]" style={{ wordBreak: 'break-word' }}>
          {product.name}
        </h3>
        <p className="text-xl font-black text-slate-900">₹{product.price_inr?.toLocaleString("en-IN")}</p>
      </div>

      {/* Core Chips */}
      <div className="flex flex-wrap gap-2.5 mb-8 relative z-10" style={{ paddingLeft: '4px' }}>
        {product.key_ingredients?.slice(0, 2).map((ing) => (
          <span key={ing} className="flex items-center gap-2 px-4 py-2 bg-slate-50 text-slate-600 rounded-xl text-[11px] font-bold border border-slate-100 shadow-sm">
            <Zap size={10} className="text-amber-500" /> {ing}
          </span>
        ))}
      </div>

      {/* Expandable Section */}
      <AnimatePresence>
        {expanded && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
            className="border-t border-slate-100 pt-6 mt-2 space-y-5"
            style={{ paddingLeft: '4px', paddingRight: '4px' }}
          >
            <div>
              <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest mb-3">Primary Action</p>
              <div className="flex flex-wrap gap-2">
                {product.concerns_targeted?.map((c) => (
                  <span key={c} className="px-3 py-1.5 bg-sage-50 text-sage-700 rounded-lg text-[10px] font-bold uppercase shadow-sm border border-sage-100/50">{c.replace(/_/g, " ")}</span>
                ))}
              </div>
            </div>
            {product.description && (
              <p className="text-[13px] text-slate-500 leading-relaxed italic font-medium">&ldquo;{product.description}&rdquo;</p>
            )}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Actions */}
      <div className="mt-auto flex items-center gap-3 pt-6 border-t border-slate-50 relative z-10">
        <button className="flex-1 h-14 flex items-center justify-center gap-2 bg-slate-900 hover:bg-slate-800 text-white text-xs font-bold rounded-[1.25rem] transition-all shadow-xl active:scale-95">
          <ShoppingBag size={16} /> Add to Ritual
        </button>
        <button
          onClick={() => setExpanded(!expanded)}
          className={`w-14 h-14 flex items-center justify-center rounded-[1.25rem] border transition-all ${expanded ? 'bg-sage-50 border-sage-200 text-sage-600' : 'bg-white border-slate-200 text-slate-400 hover:border-sage-300 shadow-sm'}`}
        >
          {expanded ? <ChevronUp size={20} /> : <ChevronDown size={20} />}
        </button>
      </div>
    </motion.div>
  );
}
