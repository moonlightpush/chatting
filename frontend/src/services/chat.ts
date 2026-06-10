import api from "./api";
import type { Conversation, Message } from "../types";

export async function getConversations(): Promise<Conversation[]> {
  const res = await api.get("/chat/conversations");
  return res.data;
}

export async function getMessages(userId: string, limit = 50, offset = 0): Promise<Message[]> {
  const res = await api.get(`/chat/messages/${userId}`, { params: { limit, offset } });
  return res.data;
}
