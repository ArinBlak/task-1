"use client";

import { motion } from "framer-motion";
import { Sparkle, ShieldCheck, Zap, Heart, ArrowRight } from "lucide-react";

const WELCOME_PROMPTS = [
  {
    title: "Build My Routine",
    desc: "Create a personalised AM/PM skincare sequence.",
    prompt: "Build a complete morning skincare routine for combination skin.",
    icon: <ShieldCheck className="text-sage-500" size={20} />,
  },
  {
    title: "Ingredient Deep Dive",
    desc: "Explain the science behind active ingredients.",
    prompt: "What are the long-term benefits of using Retinol 0.5%?",
    icon: <Zap className="text-amber-500" size={20} />,
  },
  {
    title: "Product Search",
    desc: "Find products targeting specific skin concerns.",
    prompt: "Recommend moisturizers without fragrances for sensitive skin.",
    icon: <Heart className="text-rose-500" size={20} />,
  },
];

interface Props {
  onSelect: (prompt: string) => void;
  show: boolean;
}

export default function SuggestedPrompts({ onSelect, show }: Props) {
  if (!show) return null;

  return (
    <motion.div
      initial={{ opacity: 0, y: 30 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, scale: 0.95 }}
      transition={{ duration: 0.8, ease: "easeOut" as const }}
      className="flex flex-col items-center justify-center min-h-[60vh] max-w-4xl mx-auto px-6"
    >
      {/* Hero Section */}
      <div className="text-center mb-16 space-y-6">
        <motion.div 
          initial={{ scale: 0.8, rotate: -10 }}
          animate={{ scale: 1, rotate: 0 }}
          className="inline-flex items-center justify-center w-20 h-20 rounded-[2rem] bg-gradient-to-br from-sage-500 to-sage-700 shadow-elevated mb-4 glow-sage"
        >
          <Sparkle size={32} className="text-white" />
        </motion.div>
        
        <h1 className="display-large text-slate-900">
          How can I help your <span className="gradient-text">skin today?</span>
        </h1>
        <p className="text-lg text-slate-500 max-w-lg mx-auto font-medium">
          Dermatological intelligence at your fingertips. Ask about routines, ingredients, or specific concerns.
        </p>
      </div>

      {/* Suggestion Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 w-full">
        {WELCOME_PROMPTS.map((p, i) => (
          <motion.button
            key={p.title}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 + i * 0.1 }}
            onClick={() => onSelect(p.prompt)}
            whileHover={{ y: -8, scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            className="group flex flex-col text-left p-8 premium-glass rounded-[2rem] card-hover"
          >
            <div className="w-12 h-12 rounded-2xl bg-white shadow-sm flex items-center justify-center mb-6 group-hover:scale-110 transition-transform duration-500">
              {p.icon}
            </div>
            <h3 className="text-lg font-semibold text-slate-800 mb-2">{p.title}</h3>
            <p className="text-sm text-slate-500 leading-relaxed mb-6">{p.desc}</p>
            <div className="mt-auto flex items-center gap-2 text-sage-600 font-bold text-xs uppercase tracking-widest opacity-0 group-hover:opacity-100 transition-all duration-300 transform translate-x-[-10px] group-hover:translate-x-0">
              Try this <ArrowRight size={14} />
            </div>
          </motion.button>
        ))}
      </div>
    </motion.div>
  );
}
