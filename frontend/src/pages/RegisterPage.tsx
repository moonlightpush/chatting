import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuthStore } from "../stores/authStore";

export default function RegisterPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [nickname, setNickname] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const register = useAuthStore((s) => s.register);
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await register({ email, password, nickname });
      navigate("/");
    } catch {
      setError("注册失败，请检查输入信息");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex">
      <div className="hidden lg:flex lg:w-[440px] bg-surface-900 flex-col justify-between p-12">
        <div>
          <h1 className="font-display text-3xl font-bold text-white">ChatX</h1>
          <p className="mt-2 text-surface-300 text-sm">简洁 · 快速 · 可靠</p>
        </div>
        <div className="space-y-4">
          <div className="h-px bg-gradient-to-r from-brand-500/40 to-transparent" />
          <p className="text-surface-300 text-sm leading-relaxed">
            创建账号，开始与朋友畅聊。
          </p>
        </div>
        <p className="text-xs text-surface-300/60">ChatX v1.0</p>
      </div>

      <div className="flex-1 flex items-center justify-center p-6">
        <div className="w-full max-w-sm animate-fade-in">
          <div className="lg:hidden mb-8">
            <h1 className="font-display text-2xl font-bold text-surface-900">ChatX</h1>
          </div>
          <h2 className="font-display text-2xl font-semibold">创建账号</h2>
          <p className="mt-1 text-surface-300 text-sm">注册后即可开始聊天</p>

          {error && (
            <div className="mt-4 px-4 py-3 rounded-xl bg-red-50 border border-red-100 text-red-600 text-sm animate-scale-in">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="mt-8 space-y-5">
            <div>
              <label className="block text-xs font-medium text-surface-700 mb-1.5">昵称</label>
              <input type="text" value={nickname} onChange={(e) => setNickname(e.target.value)}
                className="input-field" placeholder="2-20个字符" required />
            </div>
            <div>
              <label className="block text-xs font-medium text-surface-700 mb-1.5">邮箱</label>
              <input type="email" value={email} onChange={(e) => setEmail(e.target.value)}
                className="input-field" placeholder="your@email.com" required />
            </div>
            <div>
              <label className="block text-xs font-medium text-surface-700 mb-1.5">密码</label>
              <input type="password" value={password} onChange={(e) => setPassword(e.target.value)}
                className="input-field" placeholder="至少8位字符" required minLength={8} />
            </div>
            <button type="submit" disabled={loading} className="w-full btn-primary py-3 disabled:opacity-50">
              {loading ? "创建中..." : "创建账号"}
            </button>
          </form>

          <p className="text-center text-sm text-surface-300 mt-6">
            已有账号？<Link to="/login" className="text-brand-600 font-medium hover:text-brand-500 ml-1">登录</Link>
          </p>
        </div>
      </div>
    </div>
  );
}
