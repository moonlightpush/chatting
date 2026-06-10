import { create } from "zustand";
import type { User } from "../types";
import * as authService from "../services/auth";

interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  login: (account: string, password: string) => Promise<void>;
  register: (data: { email?: string; phone?: string; password: string; nickname: string }) => Promise<void>;
  logout: () => void;
  fetchUser: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  isAuthenticated: !!localStorage.getItem("access_token"),

  login: async (account, password) => {
    const tokens = await authService.login(account, password);
    localStorage.setItem("access_token", tokens.access_token);
    localStorage.setItem("refresh_token", tokens.refresh_token);
    const user = await authService.getMe();
    set({ user, isAuthenticated: true });
  },

  register: async (data) => {
    const tokens = await authService.register(data);
    localStorage.setItem("access_token", tokens.access_token);
    localStorage.setItem("refresh_token", tokens.refresh_token);
    const user = await authService.getMe();
    set({ user, isAuthenticated: true });
  },

  logout: () => {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    set({ user: null, isAuthenticated: false });
  },

  fetchUser: async () => {
    try {
      const user = await authService.getMe();
      set({ user, isAuthenticated: true });
    } catch {
      set({ user: null, isAuthenticated: false });
    }
  },
}));
