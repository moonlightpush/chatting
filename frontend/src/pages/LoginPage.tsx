import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuthStore } from "../stores/authStore";

export default function LoginPage() {
  const [account, setAccount] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const login = useAuthStore((s) => s.login);
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await login(account, password);
      navigate("/");
    } catch {
      setError("登录失败，请检查账号密码");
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
            与朋友保持联系，随时随地畅聊。
          </p>
        </div>
        <p className="text-xs text-surface-300/60">ChatX v1.0</p>
      </div>

      <div className="flex-1 flex items-center justify-center p-6">
        <div className="w-full max-w-sm animate-fade-in">
          <div className="lg:hidden mb-8">
            <h1 className="font-display text-2xl font-bold text-surface-900">ChatX</h1>
          </div>
          <h2 className="font-display text-2xl font-semibold">欢迎回来</h2>
          <p className="mt-1 text-surface-300 text-sm">登录账号继续聊天</p>

          {error && (
            <div className="mt-4 px-4 py-3 rounded-xl bg-red-50 border border-red-100 text-red-600 text-sm animate-scale-in">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="mt-8 space-y-5">
            <div>
              <label className="block text-xs font-medium text-surface-700 mb-1.5">邮箱或手机号</label>
              <input type="text" value={account} onChange={(e) => setAccount(e.target.value)}
                className="input-field" placeholder="your@email.com" required />
            </div>
            <div>
              <label className="block text-xs font-medium text-surface-700 mb-1.5">密码</label>
              <input type="password" value={password} onChange={(e) => setPassword(e.target.value)}
                className="input-field" placeholder="••••••••" required />
            </div>
            <button type="submit" disabled={loading} className="w-full btn-primary py-3 disabled:opacity-50">
              {loading ? "登录中..." : "登录"}
            </button>
          </form>

          <p className="text-center text-sm text-surface-300 mt-6">
            没有账号？<Link to="/register" className="text-brand-600 font-medium hover:text-brand-500 ml-1">创建账号</Link>
          </p>
        </div>
      </div>
    </div>
  );
}
