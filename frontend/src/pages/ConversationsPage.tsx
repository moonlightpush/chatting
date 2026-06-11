import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuthStore } from "../stores/authStore";
import { useChatStore } from "../stores/chatStore";
import { useWsStore } from "../stores/wsStore";
import { getUserRooms, createRoom } from "../services/rooms";
import api from "../services/api";
import type { Room } from "../types";
import BottomNav from "../components/BottomNav";
import Avatar from "../components/Avatar";
import Modal from "../components/Modal";
import { ConversationSkeleton } from "../components/Skeleton";

export default function ConversationsPage() {
  const { fetchUser } = useAuthStore();
  const { conversations, fetchConversations, unreadCount, incrementUnread, resetUnread } = useChatStore();
  const { connect, setOnMessage } = useWsStore();
  const [rooms, setRooms] = useState<Room[]>([]);
  const [showCreateRoom, setShowCreateRoom] = useState(false);
  const [newRoomName, setNewRoomName] = useState("");
  const [newRoomDesc, setNewRoomDesc] = useState("");
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState<{id: string; sender_id: string; content: string; created_at: string}[]>([]);
  const [showSearch, setShowSearch] = useState(false);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    if (Notification.permission === "default") {
      Notification.requestPermission();
    }
  }, []);

  useEffect(() => {
    Promise.all([fetchUser(), fetchConversations(), getUserRooms().then(setRooms)])
      .finally(() => setLoading(false));
    connect();
    resetUnread();
  }, []);

  useEffect(() => {
    setOnMessage((data) => {
      if (data.type === "new_message") {
        fetchConversations();
        incrementUnread();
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
    <div className="min-h-screen bg-surface-50 pb-20">
      {/* Header */}
      <header className="sticky top-0 z-40 glass-header">
        <div className="max-w-2xl mx-auto px-4 py-3 flex items-center justify-between">
          <h1 className="font-display text-xl font-bold text-surface-900">消息</h1>
          <div className="flex items-center gap-1">
            <button
              onClick={() => setShowSearch(!showSearch)}
              className="btn-ghost p-2 text-surface-500"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M21 21l-5.197-5.197m0 0A7.5 7.5 0 105.196 5.196a7.5 7.5 0 0010.607 10.607z" />
              </svg>
            </button>
            <button
              onClick={() => setShowCreateRoom(true)}
              className="btn-ghost p-2 text-surface-500"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 4.5v15m7.5-7.5h-15" />
              </svg>
            </button>
          </div>
        </div>

        {/* Search bar (expandable) */}
        {showSearch && (
          <div className="px-4 pb-3 animate-slide-up">
            <div className="flex gap-2">
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => { setSearchQuery(e.target.value); if (!e.target.value) setSearchResults([]); }}
                onKeyDown={(e) => e.key === "Enter" && handleSearch()}
                placeholder="搜索消息..."
                className="flex-1 input-field py-2.5 text-sm"
                autoFocus
              />
              {searchQuery && (
                <button onClick={handleSearch} className="btn-primary text-sm px-4">搜索</button>
              )}
            </div>
          </div>
        )}
      </header>

      <div className="max-w-2xl mx-auto px-4 pt-4 space-y-6 animate-fade-in">
        {/* Search results */}
        {searchResults.length > 0 && (
          <section className="animate-scale-in">
            <h3 className="section-title mb-2 px-1">搜索结果</h3>
            <div className="card divide-y divide-surface-100">
              {searchResults.map((r) => (
                <div key={r.id} className="p-3.5">
                  <p className="text-sm text-surface-800 truncate">{r.content}</p>
                  <p className="text-xs text-surface-400 mt-1">{new Date(r.created_at).toLocaleString()}</p>
                </div>
              ))}
            </div>
          </section>
        )}

        {loading ? (
          <ConversationSkeleton />
        ) : (
          <>
            {/* Private conversations */}
            <section>
              <h2 className="section-title mb-3 px-1">私聊</h2>
              {conversations.length === 0 ? (
                <div className="card p-10 text-center">
                  <div className="w-14 h-14 mx-auto rounded-2xl bg-brand-50 flex items-center justify-center mb-4">
                    <svg className="w-7 h-7 text-brand-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                    </svg>
                  </div>
                  <p className="text-sm font-medium text-surface-600">暂无会话</p>
                  <p className="text-xs text-surface-400 mt-1">去好友列表发起聊天吧</p>
                </div>
              ) : (
                <div className="space-y-0.5">
                  {conversations.map((conv) => (
                    <div
                      key={conv.user_id}
                      onClick={() => navigate(`/chat/${conv.user_id}`)}
                      className="flex items-center gap-3 p-3 rounded-xl cursor-pointer
                        hover:bg-white hover:shadow-card active:scale-[0.98]
                        transition-all duration-150 group"
                    >
                      <Avatar
                        name={conv.nickname}
                        src={conv.avatar_url}
                        size="md"
                        status={conv.status as "online" | "offline"}
                      />
                      <div className="flex-1 min-w-0">
                        <div className="flex justify-between items-baseline">
                          <span className="font-medium text-sm text-surface-800">{conv.nickname}</span>
                          <span className="text-[11px] text-surface-400">
                            {conv.last_message_at ? new Date(conv.last_message_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) : ""}
                          </span>
                        </div>
                        <p className="text-xs text-surface-400 truncate mt-0.5">{conv.last_message || ""}</p>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </section>

            {/* Rooms */}
            <section>
              <div className="flex items-center justify-between mb-3 px-1">
                <h2 className="section-title">群聊</h2>
              </div>

              {rooms.length === 0 ? (
                <div className="card p-10 text-center">
                  <div className="w-14 h-14 mx-auto rounded-2xl bg-emerald-50 flex items-center justify-center mb-4">
                    <svg className="w-7 h-7 text-emerald-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M18 18.72a9.094 9.094 0 003.741-.479 3 3 0 00-4.682-2.72m.94 3.198l.001.031c0 .225-.012.447-.037.666A11.944 11.944 0 0112 21c-2.17 0-4.207-.576-5.963-1.584A6.062 6.062 0 016 18.719m12 0a5.971 5.971 0 00-.941-3.197m0 0A5.995 5.995 0 0012 12.75a5.995 5.995 0 00-5.058 2.772m0 0a3 3 0 00-4.681 2.72 8.986 8.986 0 003.74.477m.94-3.197a5.971 5.971 0 00-.94 3.197M15 6.75a3 3 0 11-6 0 3 3 0 016 0zm6 3a2.25 2.25 0 11-4.5 0 2.25 2.25 0 014.5 0zm-13.5 0a2.25 2.25 0 11-4.5 0 2.25 2.25 0 014.5 0z" />
                    </svg>
                  </div>
                  <p className="text-sm font-medium text-surface-600">暂无群聊</p>
                  <button onClick={() => setShowCreateRoom(true)} className="mt-3 btn-primary text-sm px-5 py-2">
                    创建第一个群聊
                  </button>
                </div>
              ) : (
                <div className="space-y-0.5">
                  {rooms.map((room) => (
                    <div
                      key={room.id}
                      onClick={() => navigate(`/room/${room.id}`)}
                      className="flex items-center gap-3 p-3 rounded-xl cursor-pointer
                        hover:bg-white hover:shadow-card active:scale-[0.98]
                        transition-all duration-150 group"
                    >
                      <Avatar name={room.name} size="md" />
                      <div className="flex-1 min-w-0">
                        <span className="font-medium text-sm text-surface-800">{room.name}</span>
                        {room.description && (
                          <p className="text-xs text-surface-400 truncate mt-0.5">{room.description}</p>
                        )}
                      </div>
                      <svg className="w-4 h-4 text-surface-300 opacity-0 group-hover:opacity-100 transition-opacity" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                      </svg>
                    </div>
                  ))}
                </div>
              )}
            </section>
          </>
        )}
      </div>

      {/* Create room modal */}
      <Modal open={showCreateRoom} onClose={() => setShowCreateRoom(false)} title="创建群聊">
        <form onSubmit={handleCreateRoom} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-surface-700 mb-1.5">群名称</label>
            <input
              type="text"
              value={newRoomName}
              onChange={(e) => setNewRoomName(e.target.value)}
              className="input-field"
              placeholder="给群聊起个名字"
              required
              autoFocus
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-surface-700 mb-1.5">群简介</label>
            <input
              type="text"
              value={newRoomDesc}
              onChange={(e) => setNewRoomDesc(e.target.value)}
              className="input-field"
              placeholder="可选，简单介绍一下"
            />
          </div>
          <div className="flex gap-3 pt-2">
            <button type="submit" className="flex-1 btn-primary">创建</button>
            <button type="button" onClick={() => setShowCreateRoom(false)} className="flex-1 btn-secondary">取消</button>
          </div>
        </form>
      </Modal>

      <BottomNav unreadCount={unreadCount} />
    </div>
  );
}
