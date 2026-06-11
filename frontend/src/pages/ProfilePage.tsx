import { useEffect, useState } from "react";
import { useAuthStore } from "../stores/authStore";
import { updateProfile } from "../services/auth";
import BottomNav from "../components/BottomNav";
import Avatar from "../components/Avatar";

export default function ProfilePage() {
  const { user, fetchUser, logout } = useAuthStore();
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
    <div className="min-h-screen bg-surface-50 pb-20">
      <header className="sticky top-0 z-40 glass-header">
        <div className="max-w-2xl mx-auto px-4 py-3 flex items-center justify-between">
          <h1 className="font-display text-xl font-bold text-surface-900">我的</h1>
          <button onClick={logout} className="btn-ghost text-sm text-surface-400 hover:text-accent-red">
            退出登录
          </button>
        </div>
      </header>

      <div className="max-w-md mx-auto p-6 animate-fade-in">
        {/* Avatar section */}
        <div className="flex flex-col items-center mb-8">
          <Avatar name={user?.nickname || "?"} src={user?.avatar_url} size="xl" />
          <p className="mt-3 font-display font-semibold text-lg text-surface-900">{user?.nickname}</p>
          {user?.signature && (
            <p className="text-sm text-surface-400 mt-0.5">{user.signature}</p>
          )}
        </div>

        {/* Edit card */}
        <div className="card p-6">
          <h3 className="font-display font-semibold text-sm text-surface-900 mb-5">编辑资料</h3>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-surface-600 mb-1.5">昵称</label>
              <input
                type="text"
                value={nickname}
                onChange={(e) => setNickname(e.target.value)}
                className="input-field"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-surface-600 mb-1.5">个性签名</label>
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
              className="w-full btn-primary py-2.5"
            >
              {saved ? (
                <span className="flex items-center justify-center gap-1.5">
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4.5 12.75l6 6 9-13.5" />
                  </svg>
                  已保存
                </span>
              ) : loading ? "保存中..." : "保存修改"}
            </button>
          </div>
        </div>

        {/* Info card */}
        <div className="card p-6 mt-4">
          <h3 className="font-display font-semibold text-sm text-surface-900 mb-4">账号信息</h3>
          <div className="space-y-3">
            <div className="flex justify-between items-center">
              <span className="text-sm text-surface-400">邮箱</span>
              <span className="text-sm text-surface-700">{user?.email || "未设置"}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-sm text-surface-400">手机号</span>
              <span className="text-sm text-surface-700">{user?.phone || "未设置"}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-sm text-surface-400">ID</span>
              <span className="text-xs text-surface-500 font-mono">{user?.id?.slice(0, 12)}...</span>
            </div>
          </div>
        </div>
      </div>

      <BottomNav />
    </div>
  );
}
