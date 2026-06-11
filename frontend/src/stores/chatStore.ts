import { create } from "zustand";
import type { Conversation, Message } from "../types";
import * as chatService from "../services/chat";

interface ChatState {
  conversations: Conversation[];
  currentMessages: Message[];
  unreadCount: number;
  fetchConversations: () => Promise<void>;
  fetchMessages: (userId: string) => Promise<void>;
  addMessage: (message: Message) => void;
  incrementUnread: () => void;
  resetUnread: () => void;
}

export const useChatStore = create<ChatState>((set) => ({
  conversations: [],
  currentMessages: [],
  unreadCount: 0,

  fetchConversations: async () => {
    const conversations = await chatService.getConversations();
    set({ conversations });
  },

  fetchMessages: async (userId: string) => {
    const messages = await chatService.getMessages(userId);
    set({ currentMessages: messages.reverse() });
  },

  addMessage: (message: Message) => {
    set((state) => ({ currentMessages: [...state.currentMessages, message] }));
  },

  incrementUnread: () => {
    set((state) => ({ unreadCount: state.unreadCount + 1 }));
  },

  resetUnread: () => {
    set({ unreadCount: 0 });
  },
}));
