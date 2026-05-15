"use client";

import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Hexagon, ArrowLeft, ArrowRight, Sparkles } from "lucide-react";
import Link from "next/link";
import Sidebar from "@/components/layout/Sidebar";

interface Concern {
  id: string;
  name: string;
  category: string;
  description: string | null;
}

const BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8001";

const TABS = [
  { label: "All", value: null },
  { label: "Skin", value: "skin" },
  { label: "Hair", value: "hair" },
  { label: "General", value: "general" },
];

const CATEGORY_COLORS: Record<string, { bg: string; text: string; dot: string; shadow: string }> = {
  skin:    { bg: "bg-rose-50",    text: "text-rose-600",   dot: "bg-rose-400",   shadow: "shadow-rose-100" },
  hair:    { bg: "bg-amber-50",   text: "text-amber-600",  dot: "bg-amber-400",  shadow: "shadow-amber-100" },
  general: { bg: "bg-slate-100",  text: "text-slate-500",  dot: "bg-slate-400",  shadow: "shadow-slate-100" },
};

function ConcernCard({ concern }: { concern: Concern }) {
  const color = CATEGORY_COLORS[concern.category] ?? CATEGORY_COLORS.general;

  return (
    <motion.div
      layout
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, scale: 0.95 }}
      className="flex flex-col bg-white rounded-[2rem] border border-slate-100 shadow-sm hover:shadow-xl transition-all duration-500 hover:-translate-y-2 group"
      style={{ padding: '32px', boxSizing: 'border-box' }}
    >
      <div className="flex items-center gap-3 mb-5" style={{ paddingLeft: '2px' }}>
        <span className={`w-2.5 h-2.5 rounded-full ${color.dot} shadow-sm animate-pulse`} />
        <span className={`text-[11px] font-black uppercase tracking-[0.2em] px-3 py-1.5 rounded-xl ${color.bg} ${color.text} border border-white/50 shadow-sm`}>
          {concern.category}
        </span>
      </div>

      <h3 className="text-lg font-black text-slate-800 mb-3 group-hover:text-emerald-600 transition-colors" style={{ paddingLeft: '2px', wordBreak: 'break-word' }}>
        {concern.name}
      </h3>

      {concern.description && (
        <p className="text-[13px] text-slate-500 font-medium leading-relaxed line-clamp-3 mb-6" style={{ paddingLeft: '2px' }}>
          {concern.description}
        </p>
      )}

      <div className="mt-auto pt-6 border-t border-slate-50 flex items-center justify-between group-hover:border-emerald-100 transition-colors">
        <Link href={`/chat?q=What products help with ${encodeURIComponent(concern.name)}?`}>
          <button className="flex items-center gap-2 text-[12px] font-black text-slate-400 group-hover:text-emerald-500 transition-all uppercase tracking-widest">
            <Sparkles size={14} className="opacity-0 group-hover:opacity-100 transition-opacity" />
            Analyze in AI
            <ArrowRight size={14} className="group-hover:translate-x-1 transition-transform" />
          </button>
        </Link>
      </div>
    </motion.div>
  );
}

export default function ConcernsPage() {
  const [concerns, setConcerns] = useState<Concern[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<string | null>(null);

  useEffect(() => {
    setLoading(true);
    const params = new URLSearchParams();
    if (activeTab) params.set("category", activeTab);

    fetch(`${BASE_URL}/concerns?${params}`)
      .then((r) => r.json())
      .then((data) => { setConcerns(data); setLoading(false); })
      .catch(() => setLoading(false));
  }, [activeTab]);

  const skinCount    = concerns.filter((c) => c.category === "skin").length;
  const hairCount    = concerns.filter((c) => c.category === "hair").length;
  const generalCount = concerns.filter((c) => c.category === "general").length;

  return (
    <div className="flex h-screen w-full bg-[#FBFDFB] overflow-hidden">
      <aside className="w-60 h-full flex-shrink-0">
        <Sidebar />
      </aside>

      <main className="flex-1 flex flex-col min-w-0 h-full overflow-hidden">
        <header className="px-12 pt-12 pb-8 flex-shrink-0">
          <div className="flex items-center gap-6 mb-6">
            <Link href="/chat">
              <button className="w-12 h-12 flex items-center justify-center rounded-2xl bg-white border border-slate-200 hover:border-emerald-200 hover:shadow-lg transition-all">
                <ArrowLeft size={20} className="text-slate-500" />
              </button>
            </Link>
            <div>
              <h1 className="text-3xl font-black text-slate-800 tracking-tight">Skin & Hair Library</h1>
              <p className="text-slate-400 text-sm font-bold mt-1">Global database of dermatological conditions</p>
            </div>
          </div>

          {/* Summary chips */}
          {!loading && (
            <div className="flex gap-4">
              <div className="px-5 py-2.5 bg-rose-50 rounded-2xl border border-rose-100 shadow-sm">
                <span className="text-xs font-black text-rose-500 uppercase tracking-wider">{skinCount} skin concerns</span>
              </div>
              <div className="px-5 py-2.5 bg-amber-50 rounded-2xl border border-amber-100 shadow-sm">
                <span className="text-xs font-black text-amber-600 uppercase tracking-wider">{hairCount} hair concerns</span>
              </div>
              {generalCount > 0 && (
                <div className="px-5 py-2.5 bg-slate-100 rounded-2xl border border-slate-200 shadow-sm">
                  <span className="text-xs font-black text-slate-500 uppercase tracking-wider">{generalCount} general</span>
                </div>
              )}
            </div>
          )}
        </header>

        {/* Tabs */}
        <div className="px-12 pb-8 flex-shrink-0 flex gap-3">
          {TABS.map((tab) => (
            <button
              key={tab.label}
              onClick={() => setActiveTab(tab.value)}
              className={`h-11 px-6 rounded-2xl text-xs font-black transition-all shadow-sm tracking-widest uppercase ${
                activeTab === tab.value
                  ? "bg-emerald-500 text-white shadow-emerald-200 shadow-lg"
                  : "bg-white border border-slate-200 text-slate-400 hover:border-emerald-300 hover:text-emerald-600"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        <div className="flex-1 overflow-y-auto px-12 pb-12 scrollbar-none custom-scrollbar">
          {loading ? (
            <div className="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-8">
              {Array.from({ length: 8 }).map((_, i) => (
                <div key={i} className="h-64 bg-white rounded-[2rem] border border-slate-100 animate-pulse shadow-sm" />
              ))}
            </div>
          ) : concerns.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-64 text-slate-400">
              <Hexagon size={48} className="mb-4 opacity-20" />
              <p className="text-base font-bold">No conditions found</p>
            </div>
          ) : (
            <div className="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-8">
              <AnimatePresence mode="popLayout">
                {concerns.map((c) => (
                  <ConcernCard key={c.id} concern={c} />
                ))}
              </AnimatePresence>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
