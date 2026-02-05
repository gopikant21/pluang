import { create } from "zustand";
import { ChatUIMessage, QuickReply } from "@/types";
import { generateId } from "@/lib/utils";

interface ChatState {
  messages: ChatUIMessage[];
  isTyping: boolean;
  quickReplies: QuickReply[];
  isConnected: boolean;

  // Actions
  addMessage: (message: Omit<ChatUIMessage, "id" | "timestamp">) => void;
  updateMessage: (id: string, updates: Partial<ChatUIMessage>) => void;
  setTyping: (typing: boolean) => void;
  setQuickReplies: (replies: QuickReply[]) => void;
  clearChat: () => void;
  setConnectionStatus: (connected: boolean) => void;
}

export const useChatStore = create<ChatState>((set, get) => ({
  messages: [
    {
      id: generateId(),
      text: "👋 Hi! I'm your HR Buddy. I can help you with leave applications, balance inquiries, company holidays, and other HR-related questions. How can I assist you today?",
      sender: "bot",
      timestamp: new Date(),
    },
  ],
  isTyping: false,
  quickReplies: [
    { label: "Check leave balance", value: "What's my leave balance?" },
    { label: "Apply for leave", value: "I want to apply for leave" },
    { label: "View holidays", value: "Show me company holidays" },
    { label: "HR policies", value: "Tell me about HR policies" },
  ],
  isConnected: true,

  addMessage: (message) => {
    const newMessage: ChatUIMessage = {
      ...message,
      id: generateId(),
      timestamp: new Date(),
    };

    set((state) => ({
      messages: [...state.messages, newMessage],
    }));
  },

  updateMessage: (id, updates) => {
    set((state) => ({
      messages: state.messages.map((msg) =>
        msg.id === id ? { ...msg, ...updates } : msg,
      ),
    }));
  },

  setTyping: (typing) => {
    set({ isTyping: typing });
  },

  setQuickReplies: (replies) => {
    set({ quickReplies: replies });
  },

  clearChat: () => {
    set({
      messages: [
        {
          id: generateId(),
          text: "👋 Hi! I'm your HR Buddy. How can I assist you today?",
          sender: "bot",
          timestamp: new Date(),
        },
      ],
      isTyping: false,
    });
  },

  setConnectionStatus: (connected) => {
    set({ isConnected: connected });
  },
}));
