"use client";

import { useCallback, useRef, useState } from "react";
import { useChatStore } from "@/store/chatStore";
import { sendMessageStream } from "@/services/api";

export function useChat() {
  const {
    activeSessionId,
    addMessage,
    updateMessage,
    setLoading,
    setLastResponseMeta,
    loading,
  } = useChatStore();

  const abortRef = useRef<AbortController | null>(null);
  const [insights, setInsights] = useState<{
    concerns: string[];
    ingredients: string[];
    connections: Array<{ from: string; fromType: string; relationship: string; to: string; toType: string }>;
    reasoning: string;
  }>({ concerns: [], ingredients: [], connections: [], reasoning: "" });

  const sendChatMessage = useCallback(
    (userText: string) => {
      if (!userText.trim() || loading.chat) return;

      // Cancel any in-flight stream
      abortRef.current?.abort();

      addMessage(activeSessionId, {
        role: "user",
        content: userText,
        status: "done",
      });

      const assistantId = addMessage(activeSessionId, {
        role: "assistant",
        content: "",
        status: "streaming",
      });

      setLoading("chat", true);

      abortRef.current = sendMessageStream(
        { message: userText, session_id: activeSessionId },

        // onChunk — append each token as it arrives
        (token) => {
          useChatStore.getState().appendContent(activeSessionId, assistantId, token);
        },

        // onDone — mark message complete and update insight panel
        (meta) => {
          updateMessage(activeSessionId, assistantId, {
            status: "done",
            intent: meta.intent,
            isEscalation: meta.is_escalation,
          });
          setLastResponseMeta(meta.intent, meta.is_escalation);
          setInsights({
            concerns: meta.intent ? [meta.intent.replace(/_/g, " ")] : [],
            ingredients: [],
            connections: [],
            reasoning: meta.is_escalation
              ? "Escalated to human support."
              : "AI-recommended formulations based on your concern profile.",
          });
          setLoading("chat", false);
        },

        // onError
        (msg) => {
          updateMessage(activeSessionId, assistantId, {
            content: msg,
            status: "error",
          });
          setLoading("chat", false);
        }
      );
    },
    [activeSessionId, addMessage, updateMessage, setLoading, setLastResponseMeta, loading.chat]
  );

  const stopGeneration = useCallback(() => {
    abortRef.current?.abort();
    abortRef.current = null;
    setLoading("chat", false);
  }, [setLoading]);

  return {
    sendChatMessage,
    stopGeneration,
    isLoading: loading.chat,
    insights,
  };
}
