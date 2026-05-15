"use client";

import { useState, useRef, useCallback, KeyboardEvent } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Send, Square, Mic, Paperclip, Sparkles } from "lucide-react";

interface Props {
  onSend: (message: string) => void;
  onStop?: () => void;
  isLoading?: boolean;
  disabled?: boolean;
  placeholder?: string;
}

export default function ChatInput({
  onSend,
  onStop,
  isLoading = false,
  disabled = false,
  placeholder = "Ask anything about skincare, ingredients, routines...",
}: Props) {
  const [value, setValue] = useState("");
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const handleSend = useCallback(() => {
    const trimmed = value.trim();
    if (!trimmed || isLoading) return;
    onSend(trimmed);
    setValue("");
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
    }
  }, [value, isLoading, onSend]);

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleInput = () => {
    const ta = textareaRef.current;
    if (!ta) return;
    ta.style.height = "auto";
    ta.style.height = `${Math.min(ta.scrollHeight, 120)}px`;
  };

  return (
    <div className="w-full relative px-4">
      <div className="relative flex items-center bg-white border border-slate-200 rounded-2xl p-1.5 shadow-sm focus-within:shadow-md focus-within:border-emerald-200 transition-all">
        <textarea
          ref={textareaRef}
          value={value}
          onChange={(e) => { setValue(e.target.value); handleInput(); }}
          onKeyDown={handleKeyDown}
          rows={1}
          disabled={disabled}
          placeholder={placeholder}
          className="flex-1 resize-none bg-transparent text-sm font-semibold text-slate-700 placeholder:text-slate-400 outline-none leading-relaxed max-h-60 disabled:opacity-50"
          style={{ padding: '16px 24px' }}
        />
        <div className="flex items-center gap-1.5 pr-2">
          <AnimatePresence mode="wait">
            {isLoading ? (
              <motion.button
                key="stop"
                initial={{ scale: 0.8, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                exit={{ scale: 0.8, opacity: 0 }}
                onClick={onStop}
                className="w-12 h-12 rounded-2xl bg-slate-900 text-white flex items-center justify-center hover:bg-slate-800 shadow-sm"
              >
                <Square size={12} fill="currentColor" />
              </motion.button>
            ) : (
              <motion.button
                key="send"
                initial={{ scale: 0.8, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                exit={{ scale: 0.8, opacity: 0 }}
                onClick={handleSend}
                disabled={!value.trim() || disabled}
                className="w-12 h-12 rounded-2xl text-white flex items-center justify-center disabled:opacity-40 disabled:grayscale transition-all shadow-lg"
                style={{ backgroundColor: '#10b981' }}
              >
                <Send size={20} className="ml-0.5" />
              </motion.button>
            )}
          </AnimatePresence>
        </div>
      </div>
      <p className="text-center text-[10px] text-slate-400 mt-2 font-medium">
        Lumina AI can make mistakes. Please consult a dermatologist for medical concerns.
      </p>
    </div>
  );
}
