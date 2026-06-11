import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useAuthStore } from "../stores/authStore";
import { updateProfile } from "../services/auth";

export default function ProfilePage() {
  const { user, fetchUser } = useAuthStore();
  const [nickname, setNickname] = useState("");
  const [signature, setSignature] = useState("");
  const [saved, setSaved] = useState(false);
  const [loading, setLoading] = useState(false);

  useEffect(() => { fetchUser(); }, []);
  useEffect(() => {
    if (user) {
      setNickname(user.nickname);
      setSignature(user.signature || "");
    }
  }, [user]);

  const handleSave = async () => {
    setLoading(true);
    await updateProfile({ nickname, signature });
    await fetchUser();
    setLoading(false);
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  return (
    <div className="min-h-screen bg-surface-50">
      <header className="sticky top-0 z-10 bg-white/80 backdrop-blur-lg border-b border-surface-100">
        <div className="max-w-2xl mx-auto px-4 py-3 flex items-center gap-3">
          <Link to="/" className="btn-ghost text-sm p-2 -ml-2">
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
            </svg>
          </Link>
          <span className="font-display font-semibold">个人资料</span>
        </div>
      </header>

      <div className="max-w-md mx-auto p-6 animate-fade-in">
        <div className="card p-8">
          {/* Avatar */}
          <div className="flex justify-center mb-6">
            <div className="avatar w-24 h-24 bg-brand-100 text-brand-600 text-3xl shadow-glow">
              {user?.nickname?.[0] || "?"}
            </div>
          </div>

          <div className="space-y-5">
            <div>
              <label className="block text-xs font-medium text-surface-700 mb-1.5">昵称</label>
              <input
                type="text"
                value={nickname}
                onChange={(e) => setNickname(e.target.value)}
                className="input-field"
              />
            </div>

            <div>
              <label className="block text-xs font-medium text-surface-700 mb-1.5">个性签名</label>
              <input
                type="text"
                value={signature}
                onChange={(e) => setSignature(e.target.value)}
                className="input-field"
                placeholder="说点什么..."
                maxLength={100}
              />
            </div>

            <button
              onClick={handleSave}
              disabled={loading}
              className="w-full btn-primary py-3 disabled:opacity-50"
            >
              {saved ? "已保存 ✓" : loading ? "保存中..." : "保存修改"}
            </button>
          </div>

          <div className="mt-8 pt-6 border-t border-surface-100 space-y-2">
            <div className="flex justify-between text-sm">
              <span className="text-surface-300">邮箱</span>
              <span className="text-surface-700">{user?.email || "未设置"}</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-surface-300">ID</span>
              <span className="text-surface-700 font-mono text-xs">{user?.id?.slice(0, 8)}...</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
