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
      {/* Left branding panel */}
      <div className="hidden lg:flex lg:w-[460px] bg-gradient-to-br from-brand-500 via-brand-600 to-brand-700 flex-col justify-between p-12 relative overflow-hidden">
        <div className="absolute inset-0 opacity-10">
          <div className="absolute top-20 -left-10 w-40 h-40 rounded-full bg-white" />
          <div className="absolute bottom-32 right-10 w-56 h-56 rounded-full bg-white" />
        </div>
        <div className="relative">
          <h1 className="font-display text-4xl font-bold text-white">ChatX</h1>
          <p className="mt-3 text-brand-100 text-base">简洁 · 快速 · 可靠</p>
        </div>
        <div className="relative">
          <p className="text-white/80 text-base leading-relaxed">
            创建账号，开始与朋友畅聊。<br/>
            支持私聊、群组和 AI 对话。
          </p>
        </div>
        <p className="relative text-xs text-white/40">ChatX v1.0</p>
      </div>

      {/* Right form panel */}
      <div className="flex-1 flex items-center justify-center p-6 bg-white">
        <div className="w-full max-w-sm animate-fade-in">
          <div className="lg:hidden mb-10">
            <h1 className="font-display text-3xl font-bold text-brand-500">ChatX</h1>
            <p className="mt-1 text-surface-400 text-sm">简洁 · 快速 · 可靠</p>
          </div>

          <h2 className="font-display text-2xl font-bold text-surface-900">创建账号</h2>
          <p className="mt-1.5 text-surface-400 text-sm">注册后即可开始聊天</p>

          {error && (
            <div className="mt-5 px-4 py-3 rounded-xl bg-red-50 border border-red-100 text-accent-red text-sm animate-scale-in flex items-center gap-2">
              <svg className="w-4 h-4 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v3.75m9-.75a9 9 0 11-18 0 9 9 0 0118 0zm-9 3.75h.008v.008H12v-.008z" />
              </svg>
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="mt-8 space-y-5">
            <div>
              <label className="block text-sm font-medium text-surface-700 mb-1.5">昵称</label>
              <input type="text" value={nickname} onChange={(e) => setNickname(e.target.value)}
                className="input-field" placeholder="2-20个字符" required />
            </div>
            <div>
              <label className="block text-sm font-medium text-surface-700 mb-1.5">邮箱</label>
              <input type="email" value={email} onChange={(e) => setEmail(e.target.value)}
                className="input-field" placeholder="your@email.com" required />
            </div>
            <div>
              <label className="block text-sm font-medium text-surface-700 mb-1.5">密码</label>
              <input type="password" value={password} onChange={(e) => setPassword(e.target.value)}
                className="input-field" placeholder="至少8位字符" required minLength={8} />
            </div>
            <button type="submit" disabled={loading} className="w-full btn-primary py-3 text-base">
              {loading ? (
                <span className="flex items-center justify-center gap-2">
                  <svg className="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                  </svg>
                  创建中
                </span>
              ) : "创建账号"}
            </button>
          </form>

          <p className="text-center text-sm text-surface-400 mt-8">
            已有账号？
            <Link to="/login" className="text-brand-500 font-medium hover:text-brand-600 ml-1 transition-colors">
              登录
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
