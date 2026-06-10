import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useAuthStore } from "../stores/authStore";
import { updateProfile } from "../services/auth";

export default function ProfilePage() {
  const { user, fetchUser } = useAuthStore();
  const [nickname, setNickname] = useState("");
  const [signature, setSignature] = useState("");
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    fetchUser();
  }, []);

  useEffect(() => {
    if (user) {
      setNickname(user.nickname);
      setSignature(user.signature || "");
    }
  }, [user]);

  const handleSave = async () => {
    await updateProfile({ nickname, signature });
    await fetchUser();
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow-sm px-4 py-3 flex items-center gap-3">
        <Link to="/" className="text-blue-600 text-sm">&larr; 返回</Link>
        <span className="font-medium">个人资料</span>
      </header>

      <div className="max-w-sm mx-auto p-6 mt-4 bg-white rounded-xl shadow-sm space-y-4">
        <div className="flex justify-center">
          <div className="w-20 h-20 bg-blue-100 rounded-full flex items-center justify-center text-blue-600 text-2xl font-bold">
            {user?.nickname?.[0] || "?"}
          </div>
        </div>

        <div>
          <label className="text-sm text-gray-500">昵称</label>
          <input
            type="text"
            value={nickname}
            onChange={(e) => setNickname(e.target.value)}
            className="w-full mt-1 px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        <div>
          <label className="text-sm text-gray-500">个性签名</label>
          <input
            type="text"
            value={signature}
            onChange={(e) => setSignature(e.target.value)}
            className="w-full mt-1 px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            maxLength={100}
          />
        </div>

        <button
          onClick={handleSave}
          className="w-full py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
        >
          {saved ? "已保存 ✓" : "保存"}
        </button>

        <div className="text-xs text-gray-400 text-center">
          <p>邮箱: {user?.email || "未设置"}</p>
          <p>ID: {user?.id}</p>
        </div>
      </div>
    </div>
  );
}
