import { useEffect, useState } from "react";
import { useParams, Link, useNavigate } from "react-router-dom";
import { getRoomMembers, leaveRoom } from "../services/rooms";
import { useAuthStore } from "../stores/authStore";
import api from "../services/api";
import type { RoomMember } from "../types";
import Avatar from "../components/Avatar";
import Modal from "../components/Modal";

export default function RoomInfoPage() {
  const { roomId } = useParams<{ roomId: string }>();
  const { user } = useAuthStore();
  const [members, setMembers] = useState<RoomMember[]>([]);
  const [roomName, setRoomName] = useState("");
  const [roomDesc, setRoomDesc] = useState("");
  const [editing, setEditing] = useState(false);
  const [showLeaveConfirm, setShowLeaveConfirm] = useState(false);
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
    await api.delete(`/rooms/${roomId}/members/${targetId}`);
    setMembers((prev) => prev.filter((m) => m.user_id !== targetId));
  };

  const handleLeave = async () => {
    await leaveRoom(roomId!);
    navigate("/");
  };

  return (
    <div className="min-h-screen bg-surface-50">
      <header className="sticky top-0 z-40 glass-header">
        <div className="max-w-2xl mx-auto px-4 py-3 flex items-center gap-3">
          <Link to={`/room/${roomId}`} className="btn-ghost p-2 -ml-2 text-surface-500">
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
            </svg>
          </Link>
          <span className="font-display font-semibold text-surface-900">群聊设置</span>
        </div>
      </header>

      <div className="max-w-2xl mx-auto p-4 space-y-5 animate-fade-in">
        {/* Room info */}
        <section className="card p-6">
          {editing ? (
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-surface-600 mb-1.5">群名称</label>
                <input value={roomName} onChange={(e) => setRoomName(e.target.value)} className="input-field" />
              </div>
              <div>
                <label className="block text-sm font-medium text-surface-600 mb-1.5">群简介</label>
                <input value={roomDesc} onChange={(e) => setRoomDesc(e.target.value)} className="input-field" placeholder="可选" />
              </div>
              <div className="flex gap-3 pt-1">
                <button onClick={handleUpdateRoom} className="btn-primary text-sm px-5">保存</button>
                <button onClick={() => setEditing(false)} className="btn-secondary text-sm px-5">取消</button>
              </div>
            </div>
          ) : (
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-4">
                <Avatar name={roomName || "G"} size="lg" />
                <div>
                  <h3 className="font-display font-semibold text-lg text-surface-900">{roomName}</h3>
                  {roomDesc && <p className="text-sm text-surface-400 mt-0.5">{roomDesc}</p>}
                </div>
              </div>
              {isAdmin && (
                <button onClick={() => setEditing(true)} className="btn-ghost text-sm text-brand-500">编辑</button>
              )}
            </div>
          )}
        </section>

        {/* Members */}
        <section>
          <h3 className="section-title mb-3 px-1">成员 ({members.length})</h3>
          <div className="card divide-y divide-surface-100">
            {members.map((m) => (
              <div key={m.user_id} className="flex items-center justify-between p-4">
                <div className="flex items-center gap-3">
                  <Avatar
                    name={m.nickname}
                    src={m.avatar_url}
                    size="md"
                    status={m.status as "online" | "offline"}
                  />
                  <div>
                    <span className="text-sm font-medium text-surface-800">{m.nickname}</span>
                    <span className={`ml-2 text-[11px] px-1.5 py-0.5 rounded-full font-medium ${
                      m.role === "owner" ? "bg-amber-50 text-amber-600" :
                      m.role === "admin" ? "bg-brand-50 text-brand-600" :
                      "bg-surface-100 text-surface-500"
                    }`}>
                      {m.role === "owner" ? "群主" : m.role === "admin" ? "管理员" : "成员"}
                    </span>
                  </div>
                </div>
                {isAdmin && m.user_id !== user?.id && m.role === "member" && (
                  <button onClick={() => handleKick(m.user_id)} className="text-xs text-accent-red hover:text-red-700 font-medium">
                    移除
                  </button>
                )}
              </div>
            ))}
          </div>
        </section>

        {/* Leave button */}
        <button
          onClick={() => setShowLeaveConfirm(true)}
          className="w-full py-3 text-sm text-accent-red font-medium bg-white rounded-xl border border-surface-100 hover:bg-red-50 transition-colors"
        >
          退出群聊
        </button>
      </div>

      {/* Leave confirmation modal */}
      <Modal open={showLeaveConfirm} onClose={() => setShowLeaveConfirm(false)} title="退出群聊">
        <p className="text-sm text-surface-600 mb-5">确定要退出该群聊吗？退出后将无法查看群消息。</p>
        <div className="flex gap-3">
          <button onClick={handleLeave} className="flex-1 btn-danger">确定退出</button>
          <button onClick={() => setShowLeaveConfirm(false)} className="flex-1 btn-secondary">取消</button>
        </div>
      </Modal>
    </div>
  );
}
