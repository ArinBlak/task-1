"use client";

import { motion } from "framer-motion";
import { 
  Sun, Moon, Clock, ChevronRight, 
  Sparkles, ArrowLeft, Droplets, ShieldCheck 
} from "lucide-react";
import Link from "next/link";
import { useChatStore } from "@/store/chatStore";
import Sidebar from "@/components/layout/Sidebar";

export default function RoutinesPage() {
  const { generatedRoutines, isSidebarOpen } = useChatStore();

  // Sample data if none generated yet
  const displayRoutines = generatedRoutines.length > 0 ? generatedRoutines : [
    {
      id: "1",
      name: "Morning Vitality Ritual",
      type: "morning",
      steps: [
        {
          step: 1,
          name: "Gentle Hydrating Cleanser",
          product_type: "Cleanser",
          instructions: "Apply to damp skin, massage for 60 seconds, and rinse with lukewarm water.",
          why: "Removes overnight buildup without stripping the moisture barrier."
        },
        {
          step: 2,
          name: "Vitamin C Serum",
          product_type: "Serum",
          instructions: "Apply 3-4 drops to dry face and neck. Allow 2 minutes to absorb.",
          why: "Neutralizes free radicals and brightens skin tone."
        },
        {
          step: 3,
          name: "Broad Spectrum SPF 50",
          product_type: "Sunscreen",
          instructions: "Apply generously as the final step. Reapply if outdoors.",
          why: "Prevents UV-induced aging and hyperpigmentation."
        }
      ]
    },
    {
       id: "2",
       name: "Evening Recovery Ritual",
       type: "night",
       steps: [
         {
           step: 1,
           name: "Cleansing Balm",
           product_type: "Double Cleanse",
           instructions: "Massage onto dry skin to break down SPF and impurities.",
           why: "Ensures a deep clean while maintaining skin lipids."
         },
         {
           step: 2,
           name: "Advanced Retinol 0.2%",
           product_type: "Treatment",
           instructions: "Apply pea-sized amount to completely dry skin. Avoid eye area.",
           why: "Accelerates cell turnover and targets fine lines."
         }
       ]
    }
  ];

  return (
    <div className="flex h-screen w-full p-4 gap-4 overflow-hidden">
      {/* Sidebar */}
      <motion.aside
        initial={{ x: -300, opacity: 0 }}
        animate={{ x: 0, opacity: 1 }}
        className="hidden lg:flex flex-shrink-0 w-60 h-full premium-glass rounded-[2.5rem] overflow-hidden"
      >
        <Sidebar />
      </motion.aside>

      {/* Main Content */}
      <main className="flex-1 flex flex-col min-w-0 h-full overflow-y-auto scrollbar-none px-8 py-10">
        <header className="flex items-center justify-between mb-12">
          <div className="flex items-center gap-4">
            <Link href="/chat">
              <button className="w-11 h-11 flex items-center justify-center rounded-2xl premium-glass hover:scale-105 transition-all">
                <ArrowLeft size={18} className="text-slate-600" />
              </button>
            </Link>
            <div>
              <h1 className="display-medium text-slate-900">Your Skincare <span className="gradient-text">Rituals</span></h1>
              <p className="text-sm text-slate-500 font-medium">AI-optimised sequences based on your skin profile.</p>
            </div>
          </div>
          
          <div className="flex items-center gap-2 px-4 py-2 premium-glass rounded-full text-[11px] font-bold text-sage-600 uppercase tracking-widest">
            <Sparkles size={12} /> Regenerate All
          </div>
        </header>

        <div className="max-w-5xl mx-auto w-full space-y-16 pb-20">
          {displayRoutines.map((routine) => (
            <section key={routine.id} className="space-y-8">
              <div className="flex items-center gap-4">
                <div className={`w-12 h-12 rounded-2xl flex items-center justify-center shadow-lg ${
                  routine.type === 'morning' ? 'bg-amber-50 text-amber-600' : 'bg-slate-900 text-white'
                }`}>
                  {routine.type === 'morning' ? <Sun size={24} /> : <Moon size={24} />}
                </div>
                <div>
                  <h2 className="text-xl font-bold text-slate-800">{routine.name}</h2>
                  <div className="flex items-center gap-3 mt-1">
                    <span className="flex items-center gap-1 text-[11px] font-bold text-slate-400 uppercase tracking-widest">
                      <Clock size={12} /> 15 Mins
                    </span>
                    <span className="flex items-center gap-1 text-[11px] font-bold text-slate-400 uppercase tracking-widest">
                      <Droplets size={12} /> 5 Products
                    </span>
                  </div>
                </div>
              </div>

              {/* Timeline */}
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {routine.steps.map((step, idx) => (
                  <motion.div
                    key={idx}
                    initial={{ opacity: 0, y: 20 }}
                    whileInView={{ opacity: 1, y: 0 }}
                    transition={{ delay: idx * 0.1 }}
                    className="group relative flex flex-col p-8 premium-glass rounded-[2rem] card-hover"
                  >
                    <div className="absolute -top-4 -left-4 w-10 h-10 rounded-full bg-white shadow-lg flex items-center justify-center text-sm font-bold text-slate-900 border border-slate-100">
                      {step.step}
                    </div>
                    
                    <div className="mb-4">
                      <span className="text-[10px] font-bold text-sage-600 uppercase tracking-widest bg-sage-50 px-2 py-1 rounded">
                        {step.product_type}
                      </span>
                    </div>

                    <h3 className="text-lg font-bold text-slate-800 mb-3 leading-tight group-hover:text-sage-700 transition-colors">
                      {step.name}
                    </h3>
                    
                    <p className="text-sm text-slate-600 leading-relaxed mb-6">
                      {step.instructions}
                    </p>

                    <div className="mt-auto pt-6 border-t border-slate-100 flex items-start gap-3">
                      <div className="w-8 h-8 rounded-lg bg-sage-50 flex items-center justify-center text-sage-500 shrink-0">
                        <ShieldCheck size={16} />
                      </div>
                      <div>
                        <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest mb-0.5">Scientific Rationale</p>
                        <p className="text-[11px] text-slate-500 italic leading-relaxed">{step.why}</p>
                      </div>
                    </div>
                  </motion.div>
                ))}
              </div>
            </section>
          ))}
        </div>
      </main>
    </div>
  );
}
