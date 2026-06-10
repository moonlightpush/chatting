import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuthStore } from "../stores/authStore";
import { useChatStore } from "../stores/chatStore";
import { useWsStore } from "../stores/wsStore";
import { getUserRooms } from "../services/rooms";
import type { Room } from "../types";

export default function ConversationsPage() {
  const { user, fetchUser, logout } = useAuthStore();
  const { conversations, fetchConversations } = useChatStore();
  const { connect, setOnMessage } = useWsStore();
  const [rooms, setRooms] = useState<Room[]>([]);
  const navigate = useNavigate();

  useEffect(() => {
    fetchUser();
    fetchConversations();
    getUserRooms().then(setRooms);
    connect();
  }, []);

  useEffect(() => {
    setOnMessage((data) => {
      if (data.type === "new_message") {
        fetchConversations();
      }
    });
  }, []);

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm px-4 py-3 flex items-center justify-between">
        <h1 className="text-lg font-bold">ChatX</h1>
        <div className="flex gap-3">
          <Link to="/friends" className="text-sm text-blue-600 hover:underline">好友</Link>
          <Link to="/profile" className="text-sm text-blue-600 hover:underline">我的</Link>
          <button onClick={logout} className="text-sm text-gray-500 hover:underline">登出</button>
        </div>
      </header>

      <div className="max-w-lg mx-auto p-4">
        {/* Private chats */}
        <h2 className="text-sm font-semibold text-gray-500 mb-2">私聊</h2>
        {conversations.length === 0 && (
          <p className="text-gray-400 text-sm mb-4">暂无会话，去添加好友开始聊天吧</p>
        )}
        <div className="space-y-1 mb-6">
          {conversations.map((conv) => (
            <div
              key={conv.user_id}
              onClick={() => navigate(`/chat/${conv.user_id}`)}
              className="flex items-center gap-3 p-3 bg-white rounded-lg cursor-pointer hover:bg-gray-100"
            >
              <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center text-blue-600 font-bold">
                {conv.nickname[0]}
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex justify-between">
                  <span className="font-medium text-sm">{conv.nickname}</span>
                  <span className="text-xs text-gray-400">
                    {conv.last_message_at ? new Date(conv.last_message_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) : ""}
                  </span>
                </div>
                <p className="text-xs text-gray-500 truncate">{conv.last_message || ""}</p>
              </div>
            </div>
          ))}
        </div>

        {/* Rooms */}
        <div className="flex items-center justify-between mb-2">
          <h2 className="text-sm font-semibold text-gray-500">群聊</h2>
          <button
            onClick={() => {
              const name = prompt("输入群名称");
              if (name) {
                import("../services/rooms").then(({ createRoom }) =>
                  createRoom(name).then((room) => navigate(`/room/${room.id}`))
                );
              }
            }}
            className="text-xs text-blue-600 hover:underline"
          >
            + 创建
          </button>
        </div>
        {rooms.length === 0 && <p className="text-gray-400 text-sm">暂无群聊</p>}
        <div className="space-y-1">
          {rooms.map((room) => (
            <div
              key={room.id}
              onClick={() => navigate(`/room/${room.id}`)}
              className="flex items-center gap-3 p-3 bg-white rounded-lg cursor-pointer hover:bg-gray-100"
            >
              <div className="w-10 h-10 bg-green-100 rounded-full flex items-center justify-center text-green-600 font-bold">
                {room.name[0]}
              </div>
              <span className="font-medium text-sm">{room.name}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
