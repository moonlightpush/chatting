import { create } from "zustand";
import type { WsMessage } from "../types";

interface WsState {
  ws: WebSocket | null;
  isConnected: boolean;
  connect: () => void;
  disconnect: () => void;
  send: (data: WsMessage) => void;
  onMessage: ((data: WsMessage) => void) | null;
  setOnMessage: (handler: (data: WsMessage) => void) => void;
}

export const useWsStore = create<WsState>((set, get) => ({
  ws: null,
  isConnected: false,
  onMessage: null,

  connect: () => {
    const token = localStorage.getItem("access_token");
    if (!token) return;

    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const ws = new WebSocket(`${protocol}//${window.location.host}/ws?token=${token}`);

    ws.onopen = () => set({ isConnected: true });
    ws.onclose = () => {
      set({ isConnected: false, ws: null });
      setTimeout(() => get().connect(), 3000);
    };
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      const handler = get().onMessage;
      if (handler) handler(data);
    };

    set({ ws });
  },

  disconnect: () => {
    const { ws } = get();
    if (ws) ws.close();
    set({ ws: null, isConnected: false });
  },

  send: (data) => {
    const { ws } = get();
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify(data));
    }
  },

  setOnMessage: (handler) => set({ onMessage: handler }),
}));
