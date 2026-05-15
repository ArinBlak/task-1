"use client";

import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ShoppingBag, Search, Star, Zap, ChevronDown, ChevronUp, ArrowLeft } from "lucide-react";
import Link from "next/link";
import Sidebar from "@/components/layout/Sidebar";

interface Product {
  id: string;
  name: string;
  brand: string;
  category: string;
  description: string;
  key_ingredients: string[];
  benefits: string[];
  concerns_targeted: string[];
  skin_types: string[];
  price_inr: number;
  rating: number;
  review_count: number;
  stock_status: string;
}

const BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8001";

const CATEGORIES = ["All", "Cleanser", "Moisturizer", "Serum", "Sunscreen", "Toner", "Shampoo", "Conditioner", "Hair Oil", "Body Lotion"];

function ProductCard({ product }: { product: Product }) {
  const [expanded, setExpanded] = useState(false);
  const stockColor = product.stock_status === "in_stock"
    ? "bg-emerald-50 text-emerald-600"
    : product.stock_status === "limited"
    ? "bg-amber-50 text-amber-600"
    : "bg-red-50 text-red-500";

  return (
    <motion.div
      layout
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      className="group flex flex-col bg-white rounded-[2.5rem] shadow-sm hover:shadow-xl transition-all duration-500 border border-slate-100 overflow-hidden"
      style={{ padding: '32px', boxSizing: 'border-box' }}
    >
      <div className="flex items-start justify-between mb-4">
        <span className="text-[11px] font-black text-[#466b59] uppercase tracking-[0.2em]">{product.brand}</span>
        <div className="flex items-center gap-1.5 px-3 py-1 bg-amber-50 text-amber-600 rounded-lg text-[10px] font-black shrink-0 shadow-sm">
          <Star size={10} fill="currentColor" /> {product.rating?.toFixed(1)}
        </div>
      </div>

      <div className="mb-6" style={{ paddingLeft: '2px' }}>
        <h3 className="text-lg font-black text-slate-800 leading-snug mb-2 line-clamp-2 min-h-[3.5rem]" style={{ wordBreak: 'break-word' }}>{product.name}</h3>
        <p className="text-xl font-black text-slate-900">₹{product.price_inr?.toLocaleString("en-IN")}</p>
      </div>

      <div className="flex flex-wrap gap-2 mb-6" style={{ paddingLeft: '2px' }}>
        {product.key_ingredients.slice(0, 3).map((ing) => (
          <span key={ing} className="flex items-center gap-2 px-3 py-1.5 bg-slate-50 text-slate-600 rounded-xl text-[11px] font-bold border border-slate-100 shadow-sm">
            <Zap size={10} className="text-amber-500" /> {ing}
          </span>
        ))}
      </div>

      <div className="flex items-center gap-3 mb-6" style={{ paddingLeft: '2px' }}>
        <span className={`px-3 py-1 rounded-lg text-[10px] font-black uppercase tracking-wider ${stockColor}`}>
          {product.stock_status?.replace(/_/g, " ")}
        </span>
        <span className="text-[11px] font-bold text-slate-400">{product.review_count?.toLocaleString()} reviews</span>
      </div>

      <AnimatePresence>
        {expanded && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
            className="border-t border-slate-100 pt-6 mb-6 space-y-4 overflow-hidden"
            style={{ paddingLeft: '2px', paddingRight: '2px' }}
          >
            {product.description && (
              <p className="text-[13px] text-slate-500 font-medium leading-relaxed">{product.description}</p>
            )}
            {product.concerns_targeted.length > 0 && (
              <div>
                <p className="text-[10px] font-black text-slate-300 uppercase tracking-[0.15em] mb-2.5">Targets</p>
                <div className="flex flex-wrap gap-2">
                  {product.concerns_targeted.map((c) => (
                    <span key={c} className="px-2.5 py-1 bg-emerald-50 text-emerald-700 rounded-lg text-[10px] font-bold border border-emerald-100">{c.replace(/_/g, " ")}</span>
                  ))}
                </div>
              </div>
            )}
          </motion.div>
        )}
      </AnimatePresence>

      <div className="mt-auto flex gap-3 pt-6 border-t border-slate-50">
        <button className="flex-1 h-12 flex items-center justify-center gap-2 bg-slate-900 hover:bg-slate-800 text-white text-[12px] font-black rounded-2xl transition-all shadow-lg active:scale-95">
          <ShoppingBag size={14} /> Add to Ritual
        </button>
        <button
          onClick={() => setExpanded(!expanded)}
          className={`w-12 h-12 flex items-center justify-center rounded-2xl border transition-all ${expanded ? "bg-emerald-50 border-emerald-200 text-emerald-600 shadow-inner" : "bg-white border-slate-200 text-slate-400 hover:border-emerald-300 shadow-sm"}`}
        >
          {expanded ? <ChevronUp size={20} /> : <ChevronDown size={20} />}
        </button>
      </div>
    </motion.div>
  );
}

export default function ProductsPage() {
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [activeCategory, setActiveCategory] = useState("All");
  const [debouncedSearch, setDebouncedSearch] = useState("");

  useEffect(() => {
    const t = setTimeout(() => setDebouncedSearch(search), 300);
    return () => clearTimeout(t);
  }, [search]);

  useEffect(() => {
    setLoading(true);
    const params = new URLSearchParams({ limit: "280" });
    if (activeCategory !== "All") params.set("category", activeCategory);
    if (debouncedSearch) params.set("search", debouncedSearch);

    fetch(`${BASE_URL}/products?${params}`)
      .then((r) => r.json())
      .then((data) => { setProducts(data); setLoading(false); })
      .catch(() => setLoading(false));
  }, [activeCategory, debouncedSearch]);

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
              <h1 className="text-3xl font-black text-slate-800 tracking-tight">Products</h1>
              <p className="text-slate-400 text-sm font-bold mt-1">{products.length} clinical formulations discovered</p>
            </div>
          </div>
        </header>

        {/* Filters */}
        <div className="px-12 pb-8 flex-shrink-0 space-y-6">
          <div className="relative max-w-md">
            <Search size={18} className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-400" />
            <input
              type="text"
              placeholder="Search by name, brand or ingredient..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full h-12 pl-12 pr-6 rounded-2xl bg-white border border-slate-200 text-sm font-bold text-slate-700 placeholder-slate-400 focus:outline-none focus:border-emerald-400 focus:ring-4 focus:ring-emerald-50 transition-all shadow-sm"
            />
          </div>
          <div className="flex flex-wrap gap-3">
            {CATEGORIES.map((cat) => (
              <button
                key={cat}
                onClick={() => setActiveCategory(cat)}
                className={`h-10 px-5 rounded-full text-xs font-black uppercase tracking-wider transition-all shadow-sm ${
                  activeCategory === cat
                    ? "bg-emerald-500 text-white shadow-emerald-200 shadow-lg"
                    : "bg-white border border-slate-200 text-slate-400 hover:border-emerald-300 hover:text-emerald-600"
                }`}
              >
                {cat}
              </button>
            ))}
          </div>
        </div>

        {/* Grid */}
        <div className="flex-1 overflow-y-auto px-12 pb-12 scrollbar-none custom-scrollbar">
          {loading ? (
            <div className="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-8">
              {Array.from({ length: 8 }).map((_, i) => (
                <div key={i} className="h-72 bg-white rounded-[2.5rem] border border-slate-100 animate-pulse shadow-sm" />
              ))}
            </div>
          ) : products.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-64 text-slate-400">
              <ShoppingBag size={48} className="mb-4 opacity-20" />
              <p className="text-base font-bold">No formulations found</p>
            </div>
          ) : (
            <div className="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-8">
              <AnimatePresence>
                {products.map((p) => (
                  <ProductCard key={p.id} product={p} />
                ))}
              </AnimatePresence>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
