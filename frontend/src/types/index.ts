export interface User {
  id: string;
  email: string | null;
  phone: string | null;
  nickname: string;
  avatar_url: string | null;
  signature: string | null;
  status: "online" | "offline" | "busy";
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface Message {
  id: string;
  sender_id: string;
  receiver_id: string | null;
  room_id: string | null;
  type: "text" | "image" | "emoji" | "voice";
  content: string;
  status: "sent" | "failed";
  created_at: string;
}

export interface Conversation {
  user_id: string;
  nickname: string;
  avatar_url: string | null;
  last_message: string | null;
  last_message_at: string | null;
  status: string;
}

export interface FriendRequest {
  id: string;
  from_user_id: string;
  to_user_id: string;
  status: "pending" | "accepted" | "rejected";
  created_at: string;
}

export interface Room {
  id: string;
  name: string;
  description: string | null;
  avatar_url: string | null;
  owner_id: string;
  created_at: string;
}

export interface RoomMember {
  user_id: string;
  nickname: string;
  avatar_url: string | null;
  role: "owner" | "admin" | "member";
  status: string;
}

export interface WsMessage {
  type: string;
  [key: string]: unknown;
}
