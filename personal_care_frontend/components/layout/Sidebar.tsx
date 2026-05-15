"use client";

import React from "react";
import { motion } from "framer-motion";
import {
  Plus, MessageSquare, Trash2,
  Home, ShoppingBag, Droplets, Hexagon,
  ChevronDown, Leaf
} from "lucide-react";
import { format } from "date-fns";
import { useChatStore } from "@/store/chatStore";
import Link from "next/link";
import { usePathname } from "next/navigation";

export default function Sidebar() {
  const [hasMounted, setHasMounted] = React.useState(false);
  const {
    sessions, activeSessionId, createSession, setActiveSession,
    deleteSession
  } = useChatStore();
  const pathname = usePathname();

  React.useEffect(() => {
    setHasMounted(true);
  }, []);

  const navItems = [
    { icon: <Home size={20} />, label: "Home", href: "/chat" },
    { icon: <MessageSquare size={20} />, label: "Conversations", href: "/chat" },
    { icon: <ShoppingBag size={20} />, label: "Products", href: "/products" },
    { icon: <Droplets size={20} />, label: "Ingredients", href: "/ingredients" },
    { icon: <Hexagon size={20} />, label: "Skin Concerns", href: "/concerns" },
  ];

  return (
    <div className="flex flex-col h-full bg-white border-r border-slate-100 p-6">
      {/* Brand Header */}
      <div className="flex items-center gap-4 mb-12 px-2">
        <div className="w-14 h-14 rounded-[1.5rem] bg-white flex items-center justify-center text-[#10B981] shadow-sm border border-slate-100 flex-shrink-0">
          <Leaf size={32} fill="currentColor" className="opacity-80" />
        </div>
        <div>
          <h1 className="text-xl font-bold text-[#1a2b3b]">Lumina AI</h1>
          <p className="text-[11px] text-slate-400 font-semibold leading-tight mt-0.5">Your Personal Skincare Assistant</p>
        </div>
      </div>

      {/* New Chat Button */}
      <button
        onClick={() => createSession()}
        className="w-full h-11 flex items-center justify-center gap-2 bg-[#10B981] hover:bg-emerald-600 text-white text-sm font-bold rounded-xl transition-all shadow-md shadow-emerald-100 mb-8"
      >
        <Plus size={18} /> New Chat
      </button>

      {/* Main Navigation */}
      <div className="space-y-3 mb-12">
        {navItems.map((item) => (
          <NavItem 
            key={item.label} 
            icon={item.icon} 
            label={item.label} 
            href={item.href} 
            active={pathname === item.href}
          />
        ))}
      </div>

      {/* Recent Conversations */}
      <div className="flex-1 overflow-y-auto scrollbar-none mb-6">
        <p className="text-[12px] font-bold text-slate-800 mb-6 px-4">Recent Conversations</p>
        <div className="space-y-1">
          {hasMounted && sessions.slice(0, 4).map((sess) => (
            <div
              key={sess.id}
              onClick={() => setActiveSession(sess.id)}
              className={`
                group flex items-center justify-between px-4 py-3 rounded-xl cursor-pointer transition-all no-underline
                ${sess.id === activeSessionId ? "bg-slate-100 text-[#1a2b3b]" : "text-[#1a2b3b] hover:bg-slate-50"}
              `}
            >
              <span className="text-xs font-bold truncate flex-1 mr-2 no-underline">{sess.title}</span>
              <span className="text-[10px] text-slate-400 font-medium shrink-0 group-hover:hidden no-underline">{format(new Date(sess.updatedAt ?? sess.createdAt), "h:mm a")}</span>
              <button
                onClick={(e) => { e.stopPropagation(); deleteSession(sess.id); }}
                className="hidden group-hover:block p-1 hover:text-red-500 no-underline"
              >
                <Trash2 size={12} />
              </button>
            </div>
          ))}
        </div>
      </div>

      {/* User Profile Card */}
      <div className="mt-auto">
        <div className="p-4 bg-white rounded-[2rem] flex items-center gap-3 group cursor-pointer hover:bg-slate-50 transition-all border border-slate-100 shadow-sm no-underline">
          <div className="w-10 h-10 rounded-full bg-[#e8f4f1] flex items-center justify-center text-xs font-bold text-[#10B981] flex-shrink-0 no-underline">
             NS
          </div>
          <div className="flex-1 min-w-0 no-underline">
            <p className="text-sm font-bold text-[#1a2b3b] truncate no-underline">Arin Ray</p>
            <p className="text-[11px] text-slate-400 font-medium no-underline">View Profile</p>
          </div>
          <ChevronDown size={16} className="text-slate-400 no-underline" />
        </div>
      </div>
    </div>
  );
}

function NavItem({ icon, label, href, active }: { icon: React.ReactNode; label: string; href: string; active?: boolean }) {
  return (
    <Link href={href} className="no-underline">
      <div className={`
        flex items-center gap-4 px-4 py-3 rounded-2xl transition-all cursor-pointer font-bold text-[14px] no-underline
        ${active ? "bg-[#e8f4f1] text-[#1a2b3b]" : "text-[#1a2b3b] hover:bg-slate-50"}
      `}>
        <span className={`${active ? "text-[#10B981]" : "text-[#5b6b7a]"} flex-shrink-0 no-underline`}>{icon}</span>
        <span className="no-underline">{label}</span>
      </div>
    </Link>
  );
}
