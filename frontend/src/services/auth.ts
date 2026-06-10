import api from "./api";
import type { TokenResponse, User } from "../types";

export async function register(data: {
  email?: string;
  phone?: string;
  password: string;
  nickname: string;
}): Promise<TokenResponse> {
  const res = await api.post("/auth/register", data);
  return res.data;
}

export async function login(account: string, password: string): Promise<TokenResponse> {
  const res = await api.post("/auth/login", { account, password });
  return res.data;
}

export async function getMe(): Promise<User> {
  const res = await api.get("/auth/me");
  return res.data;
}

export async function updateProfile(data: {
  nickname?: string;
  signature?: string;
}): Promise<User> {
  const res = await api.put("/auth/profile", data);
  return res.data;
}
