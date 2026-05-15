"use client";

import { useEffect, useRef, useCallback, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { Sun, Moon, Maximize2 } from "lucide-react";
import { useChatStore } from "@/store/chatStore";
import { useChat } from "@/hooks/useChat";
import ChatMessage from "@/components/chat/ChatMessage";
import ChatInput from "@/components/chat/ChatInput";
import Sidebar from "@/components/layout/Sidebar";
import InsightPanel from "@/components/insights/InsightPanel";

const SUGGESTION_CHIPS = [
  { label: "Acne", icon: "✨" },
  { label: "Oily Skin", icon: "🫧" },
  { label: "Dark Spots", icon: "👁️" },
  { label: "Dandruff", icon: "❄️" },
  { label: "Hair Fall", icon: "💆" },
  { label: "Sensitive Skin", icon: "🛡️" },
];

export default function ChatPage() {
  const [hasMounted, setHasMounted] = useState(false);
  const {
    getActiveMessages,
    isSidebarOpen, setSidebarOpen,
    isInsightPanelOpen, setInsightPanelOpen,
    lastIntent,
  } = useChatStore();

  useEffect(() => {
    setHasMounted(true);
  }, []);

  const { sendChatMessage, stopGeneration, isLoading, insights } = useChat();
  const messages = getActiveMessages();
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSend = useCallback(
    (text: string) => sendChatMessage(text),
    [sendChatMessage]
  );

  return (
    <div className="flex h-screen w-full bg-[#FBFDFB] overflow-hidden">
      {/* ── Left Sidebar ─────────────────────────────────────────── */}
      <aside className="w-60 h-full flex-shrink-0">
        <Sidebar />
      </aside>

      {/* ── Main Column ──────────────────────────────────────────── */}
      <main className="flex-1 flex flex-col min-w-0 h-full">
        {/* Simplified Clinical Header */}
        <header className="px-10 pt-10 pb-6 flex items-start justify-between">
           <div>
              <h1 className="text-3xl font-bold text-slate-800 mb-2 flex items-center gap-2">
                Hi Arin! 👋
              </h1>
              <p className="text-slate-400 text-sm font-semibold">
                Ask me anything about skincare, ingredients or products.
              </p>
           </div>
           <div className="flex items-center gap-3">
              <button className="p-2 text-slate-400 hover:text-slate-600 transition-colors">
                <Sun size={20} />
              </button>
              <button className="p-2 text-slate-400 hover:text-slate-600 transition-colors">
                <Maximize2 size={20} />
              </button>
           </div>
        </header>

        {/* Suggestion Chips */}
        <div className="px-10 mb-8 flex flex-wrap gap-3">
          {SUGGESTION_CHIPS.map((chip) => (
            <button 
              key={chip.label}
              onClick={() => handleSend(`Tell me more about ${chip.label}`)}
              className="flex items-center gap-2 px-4 py-2 bg-white border border-slate-100 rounded-full text-xs font-bold text-slate-500 shadow-sm hover:border-emerald-200 hover:text-emerald-600 transition-all"
            >
              <span className="text-emerald-500 opacity-60">{chip.icon}</span>
              {chip.label}
            </button>
          ))}
        </div>

        {/* Chat Area */}
        <div className="flex-1 overflow-y-auto px-10 scrollbar-none">
          <div className="max-w-4xl mx-auto pb-10">
            <AnimatePresence initial={false}>
              {hasMounted && messages.map((msg) => (
                <ChatMessage key={msg.id} message={msg} />
              ))}
            </AnimatePresence>
            <div ref={bottomRef} className="h-4" />
          </div>
        </div>

        {/* Input Area */}
        <div className="px-10 pb-10">
          <div className="max-w-4xl mx-auto">
            <ChatInput
              onSend={handleSend}
              onStop={stopGeneration}
              isLoading={isLoading}
            />
          </div>
        </div>
      </main>

      {/* ── Right Panel ─────────────────────────────────────────── */}
      <aside className="w-[400px] h-full flex flex-col bg-white border-l border-slate-100 overflow-y-auto scrollbar-none">
        <InsightPanel
          intent={lastIntent}
          concerns={insights.concerns}
          ingredients={insights.ingredients}
          connections={insights.connections}
          reasoning={insights.reasoning}
          isVisible
        />
      </aside>
    </div>
  );
}
