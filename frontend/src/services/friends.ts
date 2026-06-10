import api from "./api";
import type { User, FriendRequest } from "../types";

export async function searchUsers(query: string): Promise<User[]> {
  const res = await api.get("/friends/search", { params: { q: query } });
  return res.data;
}

export async function getFriends(): Promise<User[]> {
  const res = await api.get("/friends");
  return res.data;
}

export async function sendFriendRequest(toUserId: string): Promise<FriendRequest> {
  const res = await api.post("/friends/request", { to_user_id: toUserId });
  return res.data;
}

export async function getPendingRequests(): Promise<FriendRequest[]> {
  const res = await api.get("/friends/requests");
  return res.data;
}

export async function acceptRequest(requestId: string): Promise<FriendRequest> {
  const res = await api.put(`/friends/request/${requestId}/accept`);
  return res.data;
}

export async function rejectRequest(requestId: string): Promise<FriendRequest> {
  const res = await api.put(`/friends/request/${requestId}/reject`);
  return res.data;
}
