import api from "./api";
import type { Room, RoomMember, Message } from "../types";

export async function createRoom(name: string, description?: string): Promise<Room> {
  const res = await api.post("/rooms", { name, description });
  return res.data;
}

export async function getUserRooms(): Promise<Room[]> {
  const res = await api.get("/rooms");
  return res.data;
}

export async function searchRooms(query: string): Promise<Room[]> {
  const res = await api.get("/rooms/search", { params: { q: query } });
  return res.data;
}

export async function joinRoom(roomId: string): Promise<void> {
  await api.post(`/rooms/${roomId}/join`);
}

export async function leaveRoom(roomId: string): Promise<void> {
  await api.post(`/rooms/${roomId}/leave`);
}

export async function getRoomMembers(roomId: string): Promise<RoomMember[]> {
  const res = await api.get(`/rooms/${roomId}/members`);
  return res.data;
}

export async function getRoomMessages(roomId: string, limit = 50, offset = 0): Promise<Message[]> {
  const res = await api.get(`/rooms/${roomId}/messages`, { params: { limit, offset } });
  return res.data;
}
