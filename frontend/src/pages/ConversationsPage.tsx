import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuthStore } from "../stores/authStore";
import { useChatStore } from "../stores/chatStore";
import { useWsStore } from "../stores/wsStore";
import { getUserRooms, createRoom } from "../services/rooms";
import api from "../services/api";
import type { Room } from "../types";

export default function ConversationsPage() {
  const { fetchUser, logout } = useAuthStore();
  const { conversations, fetchConversations, unreadCount, incrementUnread, resetUnread } = useChatStore();
  const { connect, setOnMessage } = useWsStore();
  const [rooms, setRooms] = useState<Room[]>([]);
  const [showCreateRoom, setShowCreateRoom] = useState(false);
  const [newRoomName, setNewRoomName] = useState("");
  const [newRoomDesc, setNewRoomDesc] = useState("");
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState<{id: string; sender_id: string; content: string; created_at: string}[]>([]);
  const navigate = useNavigate();

  useEffect(() => {
    if (Notification.permission === "default") {
      Notification.requestPermission();
    }
  }, []);

  useEffect(() => {
    fetchUser();
    fetchConversations();
    getUserRooms().then(setRooms);
    connect();
    resetUnread();
  }, []);

  useEffect(() => {
    setOnMessage((data) => {
      if (data.type === "new_message") {
        fetchConversations();
        incrementUnread();
        // Browser notification
        if (Notification.permission === "granted") {
          new Notification("ChatX", { body: "你收到一条新消息" });
        }
      }
    });
  }, []);

  const handleSearch = async () => {
    if (!searchQuery.trim()) { setSearchResults([]); return; }
    const res = await api.get("/chat/search", { params: { q: searchQuery } });
    setSearchResults(res.data);
  };

  const handleCreateRoom = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newRoomName.trim()) return;
    const room = await createRoom(newRoomName, newRoomDesc || undefined);
    setShowCreateRoom(false);
    setNewRoomName("");
    setNewRoomDesc("");
    navigate(`/room/${room.id}`);
  };

  return (
    <div className="min-h-screen bg-surface-50">
      {/* Header */}
      <header className="sticky top-0 z-10 bg-white/80 backdrop-blur-lg border-b border-surface-100">
        <div className="max-w-2xl mx-auto px-4 py-3 flex items-center justify-between">
          <h1 className="font-display text-xl font-bold text-surface-900 flex items-center gap-2">
            ChatX
            {unreadCount > 0 && (
              <span className="text-xs px-1.5 py-0.5 bg-red-500 text-white rounded-full font-sans">{unreadCount}</span>
            )}
          </h1>
          <nav className="flex items-center gap-1">
            <Link to="/bot" className="btn-ghost text-sm text-violet-600">AI</Link>
            <Link to="/friends" className="btn-ghost text-sm">好友</Link>
            <Link to="/profile" className="btn-ghost text-sm">我的</Link>
            <button onClick={logout} className="btn-ghost text-sm text-surface-300 hover:text-red-500">登出</button>
          </nav>
        </div>
      </header>

      <div className="max-w-2xl mx-auto p-4 space-y-6 animate-fade-in">
        {/* Search */}
        <div className="flex gap-2 mb-4">
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => { setSearchQuery(e.target.value); if (!e.target.value) setSearchResults([]); }}
            onKeyDown={(e) => e.key === "Enter" && handleSearch()}
            placeholder="搜索消息..."
            className="flex-1 input-field"
          />
          {searchQuery && (
            <button onClick={handleSearch} className="btn-primary text-sm shrink-0">搜索</button>
          )}
        </div>

        {searchResults.length > 0 && (
          <section className="mb-6 animate-scale-in">
            <h3 className="text-xs font-semibold text-surface-300 uppercase tracking-wider mb-2 px-1">搜索结果</h3>
            <div className="card divide-y divide-surface-100">
              {searchResults.map((r) => (
                <div key={r.id} className="p-3 text-sm">
                  <p className="text-surface-800 truncate">{r.content}</p>
                  <p className="text-xs text-surface-300 mt-1">{new Date(r.created_at).toLocaleString()}</p>
                </div>
              ))}
            </div>
          </section>
        )}

        {/* Private conversations */}
        <section>
          <h2 className="text-xs font-semibold text-surface-300 uppercase tracking-wider mb-3 px-1">私聊</h2>
          {conversations.length === 0 ? (
            <div className="card p-8 text-center">
              <div className="w-12 h-12 mx-auto rounded-full bg-brand-50 flex items-center justify-center mb-3">
                <svg className="w-6 h-6 text-brand-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                </svg>
              </div>
              <p className="text-sm text-surface-300">暂无会话</p>
              <p className="text-xs text-surface-300/60 mt-1">去好友列表发起聊天吧</p>
            </div>
          ) : (
            <div className="space-y-1">
              {conversations.map((conv) => (
                <div
                  key={conv.user_id}
                  onClick={() => navigate(`/chat/${conv.user_id}`)}
                  className="flex items-center gap-3 p-3 rounded-xl cursor-pointer hover:bg-white hover:shadow-card transition-all duration-200 group"
                >
                  <div className="relative">
                    <div className="avatar w-11 h-11 bg-brand-100 text-brand-600 text-sm">
                      {conv.nickname[0]}
                    </div>
                    <div className={`absolute -bottom-0.5 -right-0.5 ${conv.status === "online" ? "badge-online" : "badge-offline"}`} />
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex justify-between items-baseline">
                      <span className="font-medium text-sm text-surface-800 group-hover:text-surface-900">{conv.nickname}</span>
                      <span className="text-[11px] text-surface-300">
                        {conv.last_message_at ? new Date(conv.last_message_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) : ""}
                      </span>
                    </div>
                    <p className="text-xs text-surface-300 truncate mt-0.5">{conv.last_message || ""}</p>
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>

        {/* Rooms */}
        <section>
          <div className="flex items-center justify-between mb-3 px-1">
            <h2 className="text-xs font-semibold text-surface-300 uppercase tracking-wider">群聊</h2>
            <button onClick={() => setShowCreateRoom(true)} className="text-xs text-brand-600 font-medium hover:text-brand-500 transition-colors">
              + 创建群聊
            </button>
          </div>

          {rooms.length === 0 && !showCreateRoom && (
            <div className="card p-8 text-center">
              <p className="text-sm text-surface-300">暂无群聊</p>
              <button onClick={() => setShowCreateRoom(true)} className="mt-3 btn-primary text-sm px-4 py-2">
                创建第一个群聊
              </button>
            </div>
          )}

          {/* Create room modal */}
          {showCreateRoom && (
            <div className="card p-5 mb-4 animate-scale-in border-brand-100">
              <h3 className="font-display font-semibold text-sm mb-4">创建群聊</h3>
              <form onSubmit={handleCreateRoom} className="space-y-3">
                <input
                  type="text"
                  value={newRoomName}
                  onChange={(e) => setNewRoomName(e.target.value)}
                  className="input-field text-sm"
                  placeholder="群名称（必填）"
                  required
                  autoFocus
                />
                <input
                  type="text"
                  value={newRoomDesc}
                  onChange={(e) => setNewRoomDesc(e.target.value)}
                  className="input-field text-sm"
                  placeholder="群简介（可选）"
                />
                <div className="flex gap-2 pt-1">
                  <button type="submit" className="btn-primary text-sm px-4 py-2">创建</button>
                  <button type="button" onClick={() => setShowCreateRoom(false)} className="btn-secondary text-sm px-4 py-2">取消</button>
                </div>
              </form>
            </div>
          )}

          <div className="space-y-1">
            {rooms.map((room) => (
              <div
                key={room.id}
                onClick={() => navigate(`/room/${room.id}`)}
                className="flex items-center gap-3 p-3 rounded-xl cursor-pointer hover:bg-white hover:shadow-card transition-all duration-200 group"
              >
                <div className="avatar w-11 h-11 bg-emerald-50 text-emerald-600 text-sm">
                  {room.name[0]}
                </div>
                <div className="flex-1 min-w-0">
                  <span className="font-medium text-sm text-surface-800 group-hover:text-surface-900">{room.name}</span>
                  {room.description && (
                    <p className="text-xs text-surface-300 truncate mt-0.5">{room.description}</p>
                  )}
                </div>
                <svg className="w-4 h-4 text-surface-300 opacity-0 group-hover:opacity-100 transition-opacity" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                </svg>
              </div>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
}
