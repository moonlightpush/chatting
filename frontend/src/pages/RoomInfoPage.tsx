import { useEffect, useState } from "react";
import { useParams, Link, useNavigate } from "react-router-dom";
import { getRoomMembers, leaveRoom } from "../services/rooms";
import { useAuthStore } from "../stores/authStore";
import api from "../services/api";
import type { RoomMember } from "../types";

export default function RoomInfoPage() {
  const { roomId } = useParams<{ roomId: string }>();
  const { user } = useAuthStore();
  const [members, setMembers] = useState<RoomMember[]>([]);
  const [roomName, setRoomName] = useState("");
  const [roomDesc, setRoomDesc] = useState("");
  const [editing, setEditing] = useState(false);
  const navigate = useNavigate();

  const myRole = members.find((m) => m.user_id === user?.id)?.role;
  const isAdmin = myRole === "owner" || myRole === "admin";

  useEffect(() => {
    if (roomId) {
      getRoomMembers(roomId).then(setMembers);
      api.get(`/rooms`).then((res) => {
        const room = res.data.find((r: { id: string }) => r.id === roomId);
        if (room) {
          setRoomName(room.name);
          setRoomDesc(room.description || "");
        }
      });
    }
  }, [roomId]);

  const handleUpdateRoom = async () => {
    await api.put(`/rooms/${roomId}`, { name: roomName, description: roomDesc });
    setEditing(false);
  };

  const handleKick = async (targetId: string) => {
    if (!confirm("确定要移除该成员？")) return;
    await api.delete(`/rooms/${roomId}/members/${targetId}`);
    setMembers((prev) => prev.filter((m) => m.user_id !== targetId));
  };

  const handleLeave = async () => {
    if (!confirm("确定要退出群聊？")) return;
    await leaveRoom(roomId!);
    navigate("/");
  };

  return (
    <div className="min-h-screen bg-surface-50">
      <header className="sticky top-0 z-10 bg-white/80 backdrop-blur-lg border-b border-surface-100">
        <div className="max-w-2xl mx-auto px-4 py-3 flex items-center gap-3">
          <Link to={`/room/${roomId}`} className="btn-ghost text-sm p-2 -ml-2">
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
            </svg>
          </Link>
          <span className="font-display font-semibold">群聊设置</span>
        </div>
      </header>

      <div className="max-w-2xl mx-auto p-4 space-y-6 animate-fade-in">
        {/* Room info */}
        <section className="card p-5">
          {editing ? (
            <div className="space-y-3">
              <input value={roomName} onChange={(e) => setRoomName(e.target.value)} className="input-field" placeholder="群名称" />
              <input value={roomDesc} onChange={(e) => setRoomDesc(e.target.value)} className="input-field" placeholder="群简介" />
              <div className="flex gap-2">
                <button onClick={handleUpdateRoom} className="btn-primary text-sm">保存</button>
                <button onClick={() => setEditing(false)} className="btn-secondary text-sm">取消</button>
              </div>
            </div>
          ) : (
            <div className="flex items-center justify-between">
              <div>
                <h3 className="font-display font-semibold text-lg">{roomName}</h3>
                {roomDesc && <p className="text-sm text-surface-300 mt-1">{roomDesc}</p>}
              </div>
              {isAdmin && (
                <button onClick={() => setEditing(true)} className="btn-ghost text-sm text-brand-600">编辑</button>
              )}
            </div>
          )}
        </section>

        {/* Members */}
        <section>
          <h3 className="text-xs font-semibold text-surface-300 uppercase tracking-wider mb-3 px-1">
            成员 ({members.length})
          </h3>
          <div className="card divide-y divide-surface-100">
            {members.map((m) => (
              <div key={m.user_id} className="flex items-center justify-between p-4">
                <div className="flex items-center gap-3">
                  <div className="relative">
                    <div className="avatar w-10 h-10 bg-brand-100 text-brand-600 text-sm">{m.nickname[0]}</div>
                    <div className={`absolute -bottom-0.5 -right-0.5 ${m.status === "online" ? "badge-online" : "badge-offline"}`} />
                  </div>
                  <div>
                    <span className="text-sm font-medium">{m.nickname}</span>
                    <span className={`ml-2 text-xs px-1.5 py-0.5 rounded-full ${
                      m.role === "owner" ? "bg-amber-100 text-amber-700" :
                      m.role === "admin" ? "bg-brand-100 text-brand-700" :
                      "bg-surface-100 text-surface-700"
                    }`}>
                      {m.role === "owner" ? "群主" : m.role === "admin" ? "管理员" : "成员"}
                    </span>
                  </div>
                </div>
                {isAdmin && m.user_id !== user?.id && m.role === "member" && (
                  <button onClick={() => handleKick(m.user_id)} className="text-xs text-red-500 hover:text-red-600">
                    移除
                  </button>
                )}
              </div>
            ))}
          </div>
        </section>

        {/* Leave button */}
        <button onClick={handleLeave} className="w-full py-3 text-sm text-red-500 font-medium bg-white rounded-xl border border-surface-100 hover:bg-red-50 transition-colors">
          退出群聊
        </button>
      </div>
    </div>
  );
}
