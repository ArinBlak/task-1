"use client";

import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Droplets, Search, ChevronDown, ChevronUp, ArrowLeft, ShieldCheck, Baby } from "lucide-react";
import Link from "next/link";
import Sidebar from "@/components/layout/Sidebar";

interface Ingredient {
  id: string;
  name: string;
  inci_name: string | null;
  benefits: string[];
  concerns_addressed: string[];
  skin_types: string[];
  hair_types: string[];
  safe_for_pregnancy: boolean | null;
  comedogenic_rating: number | null;
}

const BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8001";

const BENEFIT_COLORS: Record<string, string> = {
  hydration: "bg-blue-50 text-blue-600 border-blue-100",
  brightening: "bg-yellow-50 text-yellow-600 border-yellow-100",
  anti_aging: "bg-purple-50 text-purple-600 border-purple-100",
  acne_fighting: "bg-red-50 text-red-500 border-red-100",
  exfoliation: "bg-orange-50 text-orange-500 border-orange-100",
  pore_minimizing: "bg-teal-50 text-teal-600 border-teal-100",
  anti_inflammatory: "bg-green-50 text-green-600 border-green-100",
  default: "bg-[#f4f8f6] text-[#466b59] border-emerald-100",
};

function benefitColor(b: string) {
  return BENEFIT_COLORS[b] ?? BENEFIT_COLORS.default;
}

function IngredientCard({ ingredient }: { ingredient: Ingredient }) {
  const [expanded, setExpanded] = useState(false);

  return (
    <motion.div
      layout
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      className="flex flex-col bg-white rounded-[2rem] border border-slate-100 shadow-sm hover:shadow-xl transition-all duration-300 group"
      style={{ padding: '32px', boxSizing: 'border-box' }}
    >
      <div className="flex items-start justify-between mb-4">
        <div className="flex-1 min-w-0" style={{ paddingLeft: '2px' }}>
          <h3 className="text-[15px] font-extrabold text-slate-800 leading-snug group-hover:text-emerald-600 transition-colors" style={{ wordBreak: 'break-word' }}>{ingredient.name}</h3>
          {ingredient.inci_name && (
            <p className="text-[11px] text-slate-400 font-bold mt-1.5 truncate">{ingredient.inci_name}</p>
          )}
        </div>
        <div className="flex items-center gap-2 ml-4 shrink-0">
          {ingredient.safe_for_pregnancy === true && (
            <div title="Safe for pregnancy" className="w-8 h-8 flex items-center justify-center bg-pink-50 rounded-xl text-pink-400 shadow-sm">
              <Baby size={14} />
            </div>
          )}
          {ingredient.comedogenic_rating !== null && (
            <div title={`Comedogenic rating: ${ingredient.comedogenic_rating}/5`} className="px-2.5 py-1 bg-slate-50 text-slate-500 rounded-lg text-[10px] font-black border border-slate-100">
              C{ingredient.comedogenic_rating}
            </div>
          )}
        </div>
      </div>

      <div className="flex flex-wrap gap-2 mb-6" style={{ paddingLeft: '2px' }}>
        {ingredient.benefits.slice(0, 3).map((b) => (
          <span key={b} className={`px-3 py-1.5 rounded-lg text-[11px] font-bold border ${benefitColor(b)} shadow-sm`}>
            {b.replace(/_/g, " ")}
          </span>
        ))}
      </div>

      <AnimatePresence>
        {expanded && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
            className="border-t border-slate-100 pt-5 mb-5 space-y-4 overflow-hidden"
            style={{ paddingLeft: '2px', paddingRight: '2px' }}
          >
            {ingredient.concerns_addressed.length > 0 && (
              <div>
                <p className="text-[10px] font-black text-slate-300 uppercase tracking-[0.15em] mb-2.5">Addresses</p>
                <div className="flex flex-wrap gap-2">
                  {ingredient.concerns_addressed.map((c) => (
                    <span key={c} className="px-2.5 py-1 bg-rose-50 text-rose-500 rounded-lg text-[10px] font-bold border border-rose-100">{c.replace(/_/g, " ")}</span>
                  ))}
                </div>
              </div>
            )}
            {ingredient.skin_types.length > 0 && (
              <div>
                <p className="text-[10px] font-black text-slate-300 uppercase tracking-[0.15em] mb-2.5">Skin Types</p>
                <div className="flex flex-wrap gap-2">
                  {ingredient.skin_types.map((s) => (
                    <span key={s} className="px-2.5 py-1 bg-blue-50 text-blue-600 rounded-lg text-[10px] font-bold border border-blue-100">{s}</span>
                  ))}
                </div>
              </div>
            )}
          </motion.div>
        )}
      </AnimatePresence>

      <button
        onClick={() => setExpanded(!expanded)}
        className={`mt-auto flex items-center gap-2 h-10 px-4 rounded-xl text-[12px] font-bold transition-all self-start ${expanded ? 'bg-emerald-50 text-emerald-600' : 'bg-slate-50 text-slate-400 hover:text-slate-600 hover:bg-slate-100'}`}
      >
        {expanded ? <><ChevronUp size={14} /> Show Less</> : <><ChevronDown size={14} /> Full Details</>}
      </button>
    </motion.div>
  );
}

export default function IngredientsPage() {
  const [ingredients, setIngredients] = useState<Ingredient[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [debouncedSearch, setDebouncedSearch] = useState("");

  useEffect(() => {
    const t = setTimeout(() => setDebouncedSearch(search), 300);
    return () => clearTimeout(t);
  }, [search]);

  useEffect(() => {
    setLoading(true);
    const params = new URLSearchParams({ limit: "200" });
    if (debouncedSearch) params.set("search", debouncedSearch);

    fetch(`${BASE_URL}/ingredients?${params}`)
      .then((r) => r.json())
      .then((data) => { setIngredients(data); setLoading(false); })
      .catch(() => setLoading(false));
  }, [debouncedSearch]);

  return (
    <div className="flex h-screen w-full bg-[#FBFDFB] overflow-hidden">
      <aside className="w-60 h-full flex-shrink-0">
        <Sidebar />
      </aside>

      <main className="flex-1 flex flex-col min-w-0 h-full overflow-hidden">
        <header className="px-12 pt-12 pb-8 flex-shrink-0">
          <div className="flex items-center gap-6 mb-2">
            <Link href="/chat">
              <button className="w-12 h-12 flex items-center justify-center rounded-2xl bg-white border border-slate-200 hover:border-emerald-200 hover:shadow-lg transition-all">
                <ArrowLeft size={20} className="text-slate-500" />
              </button>
            </Link>
            <div>
              <h1 className="text-3xl font-black text-slate-800 tracking-tight">Ingredients</h1>
              <p className="text-slate-400 text-sm font-bold mt-1">{ingredients.length} scientific ingredients analyzed</p>
            </div>
          </div>
        </header>

        <div className="px-12 pb-8 flex-shrink-0">
          <div className="relative max-w-md">
            <Search size={18} className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-400" />
            <input
              type="text"
              placeholder="Search by name or benefit..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full h-12 pl-12 pr-6 rounded-2xl bg-white border border-slate-200 text-sm font-bold text-slate-700 placeholder-slate-400 focus:outline-none focus:border-emerald-400 focus:ring-4 focus:ring-emerald-50 transition-all shadow-sm"
            />
          </div>

          <div className="flex items-center gap-6 mt-4 text-[11px] font-black text-slate-300 uppercase tracking-widest">
            <span className="flex items-center gap-2"><Baby size={14} className="text-pink-400" /> Pregnancy safe</span>
            <span className="flex items-center gap-2"><Droplets size={14} className="text-emerald-400" /> Bio-active</span>
            <span>C0–C5 = comedogenic rating</span>
          </div>
        </div>

        <div className="flex-1 overflow-y-auto px-12 pb-12 scrollbar-none custom-scrollbar">
          {loading ? (
            <div className="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-8">
              {Array.from({ length: 12 }).map((_, i) => (
                <div key={i} className="h-56 bg-white rounded-[2rem] border border-slate-100 animate-pulse shadow-sm" />
              ))}
            </div>
          ) : ingredients.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-64 text-slate-400">
              <Droplets size={48} className="mb-4 opacity-20 animate-bounce" />
              <p className="text-base font-bold">No scientific data found</p>
            </div>
          ) : (
            <div className="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-8">
              <AnimatePresence>
                {ingredients.map((ing) => (
                  <IngredientCard key={ing.id} ingredient={ing} />
                ))}
              </AnimatePresence>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
