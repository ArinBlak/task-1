/**
 * store/chatStore.ts
 * ──────────────────
 * Global state for the chatbot UI using Zustand.
 * Covers: chat messages, sessions, user preferences, loading, and routines.
 */

import { create } from "zustand";
import { persist } from "zustand/middleware";
import { v4 as uuidv4 } from "uuid";
import type {
  ChatMessage,
  ChatSession,
  UserPreferences,
  Routine,
  SkinType,
  HairType,
  BudgetRange,
  LoadingState,
} from "@/types";

// ── State shape ────────────────────────────────────────────────────────────

interface ChatState {
  // Sessions
  sessions: ChatSession[];
  activeSessionId: string;

  // Messages per session
  messagesBySession: Record<string, ChatMessage[]>;

  // User prefs
  preferences: UserPreferences;

  // Routines
  generatedRoutines: Routine[];

  // UI
  loading: LoadingState;
  isSidebarOpen: boolean;
  isInsightPanelOpen: boolean;

  // Last assistant response metadata for insight panel
  lastIntent: string | null;
  lastIsEscalation: boolean;

  // ── Actions ──────────────────────────────────────────────────────────────
  createSession: () => string;
  setActiveSession: (id: string) => void;
  deleteSession: (id: string) => void;
  renameSession: (id: string, title: string) => void;

  addMessage: (sessionId: string, msg: Omit<ChatMessage, "id" | "timestamp">) => string;
  updateMessage: (sessionId: string, msgId: string, patch: Partial<ChatMessage>) => void;
  appendContent: (sessionId: string, msgId: string, token: string) => void;

  setPreferences: (p: Partial<UserPreferences>) => void;
  setSkinType: (s: SkinType) => void;
  setHairType: (h: HairType) => void;
  toggleConcern: (c: string) => void;
  setBudget: (b: BudgetRange) => void;

  setRoutines: (routines: Routine[]) => void;

  setLoading: (key: keyof LoadingState, val: boolean) => void;
  setSidebarOpen: (open: boolean) => void;
  setInsightPanelOpen: (open: boolean) => void;

  setLastResponseMeta: (intent: string, isEscalation: boolean) => void;

  getActiveMessages: () => ChatMessage[];
}

// ── Store ──────────────────────────────────────────────────────────────────

const DEFAULT_SESSION_ID = uuidv4();

export const useChatStore = create<ChatState>()(
  persist(
    (set, get) => ({
      // ── Initial state ─────────────────────────────────────────────────────
      sessions: [
        {
          id: DEFAULT_SESSION_ID,
          title: "New Chat",
          createdAt: new Date(),
          updatedAt: new Date(),
          messageCount: 0,
        },
      ],
      activeSessionId: DEFAULT_SESSION_ID,
      messagesBySession: { [DEFAULT_SESSION_ID]: [] },
      preferences: {
        skinType: undefined,
        hairType: undefined,
        concerns: [],
        budgetRange: "mid",
      },
      generatedRoutines: [],
      loading: { chat: false, products: false, insights: false, routines: false },
      isSidebarOpen: true,
      isInsightPanelOpen: true,
      lastIntent: null,
      lastIsEscalation: false,

      // ── Session actions ───────────────────────────────────────────────────
      createSession: () => {
        const id = uuidv4();
        const session: ChatSession = {
          id,
          title: "New Chat",
          createdAt: new Date(),
          updatedAt: new Date(),
          messageCount: 0,
        };
        set((s) => ({
          sessions: [session, ...s.sessions],
          activeSessionId: id,
          messagesBySession: { ...s.messagesBySession, [id]: [] },
        }));
        return id;
      },

      setActiveSession: (id) => set({ activeSessionId: id }),

      deleteSession: (id) =>
        set((s) => {
          const sessions = s.sessions.filter((sess) => sess.id !== id);
          const msgs = { ...s.messagesBySession };
          delete msgs[id];
          const activeSessionId =
            s.activeSessionId === id
              ? (sessions[0]?.id ?? s.createSession())
              : s.activeSessionId;
          return { sessions, messagesBySession: msgs, activeSessionId };
        }),

      renameSession: (id, title) =>
        set((s) => ({
          sessions: s.sessions.map((sess) =>
            sess.id === id ? { ...sess, title } : sess
          ),
        })),

      // ── Message actions ───────────────────────────────────────────────────
      addMessage: (sessionId, msg) => {
        const id = uuidv4();
        const message: ChatMessage = {
          ...msg,
          id,
          timestamp: new Date(),
        };
        set((s) => {
          const existing = s.messagesBySession[sessionId] ?? [];
          const sessions = s.sessions.map((sess) =>
            sess.id === sessionId
              ? {
                  ...sess,
                  messageCount: sess.messageCount + 1,
                  updatedAt: new Date(),
                  lastMessage:
                    msg.role === "user" ? msg.content.slice(0, 80) : sess.lastMessage,
                  title:
                    sess.messageCount === 0 && msg.role === "user"
                      ? msg.content.slice(0, 40) || "New Chat"
                      : sess.title,
                }
              : sess
          );
          return {
            sessions,
            messagesBySession: {
              ...s.messagesBySession,
              [sessionId]: [...existing, message],
            },
          };
        });
        return id;
      },

      updateMessage: (sessionId, msgId, patch) =>
        set((s) => ({
          messagesBySession: {
            ...s.messagesBySession,
            [sessionId]: (s.messagesBySession[sessionId] ?? []).map((m) =>
              m.id === msgId ? { ...m, ...patch } : m
            ),
          },
        })),

      appendContent: (sessionId, msgId, token) =>
        set((s) => ({
          messagesBySession: {
            ...s.messagesBySession,
            [sessionId]: (s.messagesBySession[sessionId] ?? []).map((m) =>
              m.id === msgId
                ? { ...m, content: m.content + token }
                : m
            ),
          },
        })),

      // ── Preferences ───────────────────────────────────────────────────────
      setPreferences: (p) =>
        set((s) => ({ preferences: { ...s.preferences, ...p } })),
      setSkinType: (skinType) =>
        set((s) => ({ preferences: { ...s.preferences, skinType } })),
      setHairType: (hairType) =>
        set((s) => ({ preferences: { ...s.preferences, hairType } })),
      toggleConcern: (c) =>
        set((s) => {
          const concerns = s.preferences.concerns.includes(c)
            ? s.preferences.concerns.filter((x) => x !== c)
            : [...s.preferences.concerns, c];
          return { preferences: { ...s.preferences, concerns } };
        }),
      setBudget: (budgetRange) =>
        set((s) => ({ preferences: { ...s.preferences, budgetRange } })),

      // ── Routines ──────────────────────────────────────────────────────────
      setRoutines: (routines) => set({ generatedRoutines: routines }),

      // ── UI ────────────────────────────────────────────────────────────────
      setLoading: (key, val) =>
        set((s) => ({ loading: { ...s.loading, [key]: val } })),
      setSidebarOpen: (open) => set({ isSidebarOpen: open }),
      setInsightPanelOpen: (open) => set({ isInsightPanelOpen: open }),
      setLastResponseMeta: (intent, isEscalation) =>
        set({ lastIntent: intent, lastIsEscalation: isEscalation }),

      // ── Selectors ─────────────────────────────────────────────────────────
      getActiveMessages: () => {
        const { activeSessionId, messagesBySession } = get();
        return messagesBySession[activeSessionId] ?? [];
      },
    }),
    {
      name: "care-chat-store",
      partialize: (s) => ({
        sessions: s.sessions,
        activeSessionId: s.activeSessionId,
        messagesBySession: s.messagesBySession,
        preferences: s.preferences,
        isSidebarOpen: s.isSidebarOpen,
      }),
    }
  )
);
