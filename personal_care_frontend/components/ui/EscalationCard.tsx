"use client";

import { motion } from "framer-motion";
import { Phone, MessageCircle, Clock, ShieldCheck, ArrowRight } from "lucide-react";

const SUPPORT_CATEGORIES = [
  { icon: "📦", label: "Order Returns" },
  { icon: "💰", label: "Refunds" },
  { icon: "🎁", label: "Offers & Coupons" },
  { icon: "⚠️", label: "Complaints" },
  { icon: "🔄", label: "Exchanges" },
];

export default function EscalationCard() {
  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.96, y: 8 }}
      animate={{ opacity: 1, scale: 1, y: 0 }}
      transition={{ duration: 0.35, ease: "easeOut" as const }}
      className="w-full max-w-md"
    >
      <div className="rounded-2xl overflow-hidden border border-amber-200/70 shadow-card">
        {/* Header */}
        <div className="bg-gradient-to-r from-amber-50 to-orange-50 px-4 py-3 border-b border-amber-200/50 flex items-center gap-2">
          <div className="w-8 h-8 rounded-full bg-amber-100 flex items-center justify-center">
            <ShieldCheck size={16} className="text-amber-600" />
          </div>
          <div>
            <p className="font-semibold text-amber-900 text-sm">Human Support Required</p>
            <p className="text-[11px] text-amber-700">This needs personal attention</p>
          </div>
        </div>

        <div className="bg-white px-4 py-4 space-y-4">
          {/* Contact CTA */}
          <div className="flex items-center justify-between bg-sage-50 rounded-xl p-3 border border-sage-200/50">
            <div className="flex items-center gap-2">
              <div className="w-9 h-9 rounded-xl bg-sage-600 flex items-center justify-center shadow-sm">
                <Phone size={14} className="text-white" />
              </div>
              <div>
                <p className="text-[10px] text-slate-500 font-medium">CALL US AT</p>
                <p className="font-bold text-slate-800 text-base tracking-wide">+91 7908821522</p>
              </div>
            </div>
            <motion.button
              whileHover={{ scale: 1.04 }}
              whileTap={{ scale: 0.96 }}
              className="flex items-center gap-1 px-3 py-2 bg-sage-600 hover:bg-sage-700 text-white text-xs font-medium rounded-lg transition-colors"
            >
              Call <ArrowRight size={10} />
            </motion.button>
          </div>

          {/* Availability */}
          <div className="flex items-center gap-2 text-xs text-slate-500">
            <Clock size={12} className="text-sage-500" />
            <span>Mon – Sat, 10 AM – 7 PM IST</span>
          </div>

          {/* Categories */}
          <div>
            <p className="text-[10px] font-semibold text-slate-400 uppercase tracking-wide mb-2">
              We handle
            </p>
            <div className="flex flex-wrap gap-1.5">
              {SUPPORT_CATEGORIES.map((cat) => (
                <span
                  key={cat.label}
                  className="flex items-center gap-1 px-2 py-0.5 bg-slate-50 border border-slate-200 rounded-full text-[11px] text-slate-600"
                >
                  {cat.icon} {cat.label}
                </span>
              ))}
            </div>
          </div>

          {/* WhatsApp alt */}
          <button className="w-full flex items-center justify-center gap-2 py-2 border border-green-200 text-green-700 bg-green-50 hover:bg-green-100 rounded-xl text-xs font-medium transition-colors">
            <MessageCircle size={12} />
            Chat on WhatsApp instead
          </button>
        </div>
      </div>
    </motion.div>
  );
}
