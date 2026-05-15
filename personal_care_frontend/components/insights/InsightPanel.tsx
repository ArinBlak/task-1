"use client";

import { motion } from "framer-motion";
import { Sparkles, CheckCircle2, Phone } from "lucide-react";

interface Props {
  intent: string | null;
  concerns: string[];
  ingredients: string[];
  connections: any[];
  reasoning?: string;
  isVisible: boolean;
}

export default function InsightPanel({
  concerns, ingredients, reasoning, isVisible
}: Props) {
  if (!isVisible) return null;

  const mainConcern = concerns[0] || "General Health";

  return (
    <div className="flex flex-col h-full bg-white p-10 space-y-12 overflow-y-auto custom-scrollbar" style={{ boxSizing: 'border-box' }}>

      {/* 1. Detected Concern */}
      <section className="space-y-5 px-6">
        <p className="text-[11px] font-extrabold text-slate-400 uppercase tracking-[0.2em]">Detected Concern</p>
        <div className="flex items-start justify-between gap-6">
          <div className="space-y-3">
            <h2 className="text-3xl font-bold text-slate-800 capitalize leading-tight">
              {mainConcern.replace(/_/g, " ")}
            </h2>
            <p className="text-[14px] text-slate-500 leading-relaxed font-medium">
              AI has identified {mainConcern.replace(/_/g, " ")} as the primary focus for your personalised routine.
            </p>
          </div>
          <div className="w-16 h-16 shrink-0 rounded-2xl bg-emerald-50 flex items-center justify-center shadow-inner">
            <Sparkles size={28} className="text-emerald-500 opacity-60 animate-pulse" />
          </div>
        </div>
      </section>

      {/* 2. Key Ingredients */}
      {ingredients.length > 0 && (
        <section className="space-y-5 px-6">
          <p className="text-[11px] font-extrabold text-slate-400 uppercase tracking-[0.2em]">Key Active Ingredients</p>
          <div className="flex flex-wrap gap-2.5">
            {ingredients.map((ing, i) => (
              <motion.span
                key={ing}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.05 }}
                className="px-4 py-2 bg-emerald-50 text-emerald-700 text-[12px] font-bold rounded-xl border border-emerald-100 shadow-sm"
              >
                {ing}
              </motion.span>
            ))}
          </div>
        </section>
      )}

      {/* 3. Related Concerns */}
      {concerns.length > 1 && (
        <section className="space-y-5 px-6">
          <p className="text-[11px] font-extrabold text-slate-400 uppercase tracking-[0.2em]">Related Concerns</p>
          <div className="flex flex-wrap gap-2.5">
            {concerns.slice(1).map((c, i) => (
              <motion.span
                key={c}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.05 }}
                className="px-4 py-2 bg-slate-50 text-slate-600 text-[12px] font-bold rounded-xl border border-slate-100 shadow-sm"
              >
                {c.replace(/_/g, " ")}
              </motion.span>
            ))}
          </div>
        </section>
      )}

      {/* 4. Scientific Rationale */}
      <section className="space-y-6 px-6">
        <p className="text-[11px] font-extrabold text-slate-400 uppercase tracking-[0.2em]">Scientific Rationale</p>
        <div className="space-y-5">
          {(reasoning
            ? reasoning.split(". ").filter(s => s.trim().length > 10)
            : [
                "Formulations selected based on your specific concern profile",
                "Active ingredients clinically validated for dermatological efficacy",
                "Routine complexity matched to your lifestyle and skin type",
              ]
          ).slice(0, 3).map((item, i) => (
            <div key={i} className="flex items-start gap-4 group">
              <div className="mt-1">
                <CheckCircle2 size={18} className="text-emerald-500 shrink-0 group-hover:scale-110 transition-transform" />
              </div>
              <p className="text-[13px] text-slate-600 font-semibold leading-relaxed">{item.trim()}.</p>
            </div>
          ))}
        </div>
      </section>

      {/* 5. Human Expert Access (Simplified to match Scientific Rationale style) */}
      <section className="space-y-6 px-6 pt-4">
        <p className="text-[11px] font-extrabold text-slate-400 uppercase tracking-[0.2em]">Human Expert Access</p>
        <div className="space-y-5">
          <div className="flex items-start gap-4">
            <div className="mt-1">
              <Sparkles size={18} className="text-amber-500 shrink-0" />
            </div>
            <p className="text-[13px] text-slate-600 font-semibold leading-relaxed">
              For personalised guidance or specific questions, connect with a skin specialist.
            </p>
          </div>
          <div className="flex items-center gap-4 bg-slate-50 px-6 py-4 rounded-2xl border border-slate-100 w-fit hover:border-emerald-200 transition-all cursor-pointer group ml-1">
            <Phone size={16} className="text-amber-500" fill="currentColor" />
            <span className="text-[15px] font-extrabold text-slate-800 tracking-tight">+91 7908821522</span>
          </div>
        </div>
      </section>

    </div>
  );
}
