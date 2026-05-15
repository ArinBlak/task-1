"use client";

import React, { memo } from "react";
import { motion } from "framer-motion";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { 
  Sparkles, User, AlertCircle, RefreshCw, 
  Sun, Moon, Star, Droplets, Beaker, ShieldCheck
} from "lucide-react";
import { format } from "date-fns";
import type { ChatMessage as ChatMessageType } from "@/types";
import TypingIndicator from "./TypingIndicator";

interface Props {
  message: ChatMessageType;
}

const containerVariants = {
  hidden: { opacity: 0, y: 10 },
  visible: { 
    opacity: 1, 
    y: 0,
    transition: { duration: 0.4, ease: "easeOut" as const } 
  },
};

function ChatMessage({ message }: Props) {
  const isUser = message.role === "user";
  const isError = message.status === "error";
  const isStreaming = message.status === "streaming";

  const isRoutineResponse = !isUser && (message.content.toLowerCase().includes("acne") || message.content.toLowerCase().includes("routine"));

  return (
    <motion.div
      variants={containerVariants}
      initial="hidden"
      animate="visible"
      className={`flex gap-5 mb-10 ${isUser ? "flex-row-reverse" : ""}`}
      style={{ width: '100%', maxWidth: '1000px', margin: '0 auto 40px auto' }}
    >
      <div className="flex-shrink-0 mt-1">
        <Avatar role={message.role} />
      </div>

      <div className={`flex flex-col ${isUser ? "items-end" : "items-start"}`} style={{ flex: 1, minWidth: 0 }}>
        <div className={`
          ${isUser 
            ? "bg-[#E6F4F1] text-slate-700 rounded-[2rem] rounded-tr-sm" 
            : "bg-white border border-slate-100 shadow-sm rounded-[2rem] rounded-tl-sm"}
          relative
        `} style={{ 
          padding: '48px', 
          width: '100%', 
          overflow: 'hidden', 
          wordBreak: 'break-word',
          boxSizing: 'border-box'
        }}>
          {isStreaming && message.content === "" && <TypingIndicator />}
          
          {!isError && (
            <div className={`prose-chat ${isUser ? "text-slate-700" : "text-slate-700"}`}>
              {isUser ? (
                <p className="text-[14px] font-semibold leading-relaxed" style={{ margin: 0 }}>{message.content}</p>
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '28px' }}>
                  <div className="markdown-content" style={{ overflow: 'hidden', padding: '0 12px' }}>
                    <ReactMarkdown remarkPlugins={[remarkGfm]}>{message.content}</ReactMarkdown>
                  </div>
                  
                  {isRoutineResponse && (
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '48px', marginTop: '24px', padding: '0 12px' }}>
                      <RoutineBoard />
                      <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
                        <h4 className="text-[12px] font-bold text-slate-400 uppercase tracking-[0.15em] px-8">Top Product Recommendations</h4>
                        <ProductGrid />
                      </div>
                      <p className="text-[11px] text-slate-400 italic flex items-center gap-3 px-8 bg-slate-50 py-5 rounded-2xl border border-slate-100 mx-4" style={{ display: 'flex', gap: '16px' }}>
                        <AlertCircle size={14} className="text-emerald-500" /> These are general recommendations. Patch test new products and consult a dermatologist if needed.
                      </p>
                    </div>
                  )}
                </div>
              )}
            </div>
          )}
        </div>
        
        <div className="flex items-center gap-3 mt-3 px-4 text-[10px] font-bold text-slate-300 uppercase tracking-widest">
           {isUser && <span className="text-emerald-500/50">{format(new Date(message.timestamp), "h:mm a")}</span>}
           {!isUser && <span>Lumina AI Intelligence • Clinical Analysis</span>}
        </div>
      </div>
    </motion.div>
  );
}

function RoutineBoard() {
  return (
    <div className="bg-[#FAFAFA] rounded-[3rem] border border-slate-100 shadow-inner overflow-hidden" style={{ width: '96%', margin: '0 auto', padding: '60px 48px' }}>
       <h3 className="text-lg font-bold text-slate-800" style={{ marginBottom: '60px', paddingLeft: '24px' }}>Recommended Routine for Acne-Prone Skin</h3>
       <div className="grid grid-cols-1 md:grid-cols-2 gap-20">
          {/* Morning Routine */}
          <div style={{ paddingLeft: '24px' }}>
             <div className="flex items-center text-amber-600" style={{ marginBottom: '44px', display: 'flex', gap: '20px' }}>
                <div className="w-12 h-12 bg-amber-50 rounded-2xl flex items-center justify-center shadow-sm">
                  <Sun size={24} />
                </div>
                <span className="text-[13px] font-extrabold uppercase tracking-[0.25em]">Morning Routine</span>
             </div>
             <div style={{ display: 'flex', flexDirection: 'column', gap: '36px' }}>
                <RoutineStep num={1} icon={<Droplets size={16}/>} title="Cleanser" desc="Use a gentle salicylic acid face wash" />
                <RoutineStep num={2} icon={<Beaker size={16}/>} title="Niacinamide Serum" desc="Helps control oil and reduces blemishes" />
                <RoutineStep num={3} icon={<Droplets size={16}/>} title="Lightweight Moisturizer" desc="Keeps skin hydrated without clogging pores" />
                <RoutineStep num={4} icon={<Sun size={16}/>} title="Sunscreen (SPF 50)" desc="Protects skin and prevents dark spots" />
             </div>
          </div>

          {/* Night Routine */}
          <div style={{ paddingLeft: '24px' }}>
             <div className="flex items-center text-indigo-600" style={{ marginBottom: '44px', display: 'flex', gap: '20px' }}>
                <div className="w-12 h-12 bg-indigo-50 rounded-2xl flex items-center justify-center shadow-sm">
                  <Moon size={24} />
                </div>
                <span className="text-[13px] font-extrabold uppercase tracking-[0.25em]">Night Routine</span>
             </div>
             <div style={{ display: 'flex', flexDirection: 'column', gap: '36px' }}>
                <RoutineStep num={1} icon={<Droplets size={16}/>} title="Cleanser" desc="Remove dirt, oil and impurities" />
                <RoutineStep num={2} icon={<Beaker size={16}/>} title="Treatment (BHA / Retinol)" desc="Helps reduce acne and unclog pores" />
                <RoutineStep num={3} icon={<Beaker size={16}/>} title="Niacinamide Serum" desc="Soothes inflammation and reduces redness" />
                <RoutineStep num={4} icon={<Droplets size={16}/>} title="Moisturizer" desc="Repairs and strengthens skin barrier" />
             </div>
          </div>
       </div>
    </div>
  );
}

function RoutineStep({ num, icon, title, desc }: any) {
  return (
    <div className="flex items-start group" style={{ paddingLeft: '4px', display: 'flex', gap: '24px' }}>
       <div className="w-14 h-14 rounded-[1.25rem] bg-white border border-slate-100 flex items-center justify-center text-slate-500 shrink-0 shadow-sm transition-all group-hover:scale-105 group-hover:border-emerald-200">
          {icon}
       </div>
       <div className="flex flex-col gap-2 pt-1.5">
          <p className="text-[15px] font-bold text-slate-800" style={{ lineHeight: '1.2' }}>{num}. {title}</p>
          <p className="text-[12px] text-slate-500 font-medium leading-relaxed" style={{ maxWidth: '240px' }}>{desc}</p>
       </div>
    </div>
  );
}

function ProductGrid() {
  const products = [
    { name: "Salicylic Acid Face Wash", price: "349", rating: "4.6", type: "Cleanser" },
    { name: "Niacinamide 10% Serum", price: "499", rating: "4.7", type: "Serum" },
    { name: "Oil Free Moisturizer", price: "399", rating: "4.5", type: "Moisturizer" },
    { name: "Broad Spectrum Sunscreen SPF 50", price: "349", rating: "4.6", type: "Sunscreen" },
  ];

  return (
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-8 px-8">
       {products.map((p) => (
         <div key={p.name} className="p-6 bg-white border border-slate-100 rounded-[2.5rem] flex flex-col items-center text-center gap-5 hover:border-emerald-200 hover:shadow-2xl hover:shadow-emerald-500/5 transition-all cursor-pointer group">
            <div className="w-24 h-24 bg-slate-50 rounded-[1.5rem] flex items-center justify-center text-slate-300 group-hover:bg-emerald-50 group-hover:text-emerald-500 transition-colors">
               <Beaker size={36} />
            </div>
            <div>
               <p className="text-[12px] font-bold text-slate-800 leading-tight mb-2 group-hover:text-emerald-600 transition-colors px-1">{p.name}</p>
               <div className="flex items-center justify-center gap-3">
                  <span className="flex items-center gap-1 text-[11px] font-bold text-amber-500"><Star size={10} fill="currentColor" /> {p.rating}</span>
                  <span className="text-[11px] font-bold text-slate-900">₹{p.price}</span>
               </div>
            </div>
         </div>
       ))}
    </div>
  );
}

function Avatar({ role }: { role: string }) {
  const isAssistant = role === "assistant";
  if (isAssistant) {
    return (
      <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-emerald-400 to-emerald-600 flex items-center justify-center text-white shadow-lg">
        <Sparkles size={20} />
      </div>
    );
  }
  return (
    <div className="w-10 h-10 rounded-full overflow-hidden border-2 border-white shadow-md">
       <div className="w-full h-full bg-slate-100 flex items-center justify-center text-xs font-bold text-slate-400">NS</div>
    </div>
  );
}

export default memo(ChatMessage);
