import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import * as friendsService from "../services/friends";
import type { User, FriendRequest } from "../types";

export default function FriendsPage() {
  const [friends, setFriends] = useState<User[]>([]);
  const [requests, setRequests] = useState<FriendRequest[]>([]);
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState<User[]>([]);
  const [searching, setSearching] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    friendsService.getFriends().then(setFriends);
    friendsService.getPendingRequests().then(setRequests);
  }, []);

  const handleSearch = async () => {
    if (!searchQuery.trim()) return;
    setSearching(true);
    const results = await friendsService.searchUsers(searchQuery);
    setSearchResults(results);
    setSearching(false);
  };

  const handleAddFriend = async (userId: string) => {
    await friendsService.sendFriendRequest(userId);
    setSearchResults((prev) => prev.filter((u) => u.id !== userId));
  };

  const handleAccept = async (reqId: string) => {
    await friendsService.acceptRequest(reqId);
    setRequests((prev) => prev.filter((r) => r.id !== reqId));
    friendsService.getFriends().then(setFriends);
  };

  const handleReject = async (reqId: string) => {
    await friendsService.rejectRequest(reqId);
    setRequests((prev) => prev.filter((r) => r.id !== reqId));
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
          <span className="font-display font-semibold">好友</span>
        </div>
      </header>

      <div className="max-w-2xl mx-auto p-4 space-y-6 animate-fade-in">
        {/* Search */}
        <div className="flex gap-2">
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleSearch()}
            placeholder="搜索用户 (昵称/邮箱/手机号)"
            className="flex-1 input-field"
          />
          <button onClick={handleSearch} disabled={searching} className="btn-primary text-sm shrink-0">
            {searching ? "..." : "搜索"}
          </button>
        </div>

        {/* Search results */}
        {searchResults.length > 0 && (
          <section className="animate-scale-in">
            <h3 className="text-xs font-semibold text-surface-300 uppercase tracking-wider mb-3 px-1">搜索结果</h3>
            <div className="card divide-y divide-surface-100">
              {searchResults.map((u) => (
                <div key={u.id} className="flex items-center justify-between p-4">
                  <div className="flex items-center gap-3">
                    <div className="avatar w-10 h-10 bg-brand-100 text-brand-600 text-sm">{u.nickname[0]}</div>
                    <div>
                      <p className="font-medium text-sm">{u.nickname}</p>
                      {u.signature && <p className="text-xs text-surface-300">{u.signature}</p>}
                    </div>
                  </div>
                  <button onClick={() => handleAddFriend(u.id)} className="btn-primary text-xs px-3 py-1.5">
                    添加
                  </button>
                </div>
              ))}
            </div>
          </section>
        )}

        {/* Pending requests */}
        {requests.length > 0 && (
          <section>
            <h3 className="text-xs font-semibold text-surface-300 uppercase tracking-wider mb-3 px-1">
              好友申请 <span className="ml-1 px-1.5 py-0.5 bg-brand-100 text-brand-600 rounded-full">{requests.length}</span>
            </h3>
            <div className="card divide-y divide-surface-100">
              {requests.map((req) => (
                <div key={req.id} className="flex items-center justify-between p-4">
                  <span className="text-sm text-surface-700">用户 {req.from_user_id.slice(0, 8)}...</span>
                  <div className="flex gap-2">
                    <button onClick={() => handleAccept(req.id)} className="btn-primary text-xs px-3 py-1.5">接受</button>
                    <button onClick={() => handleReject(req.id)} className="btn-secondary text-xs px-3 py-1.5">拒绝</button>
                  </div>
                </div>
              ))}
            </div>
          </section>
        )}

        {/* Friend list */}
        <section>
          <h3 className="text-xs font-semibold text-surface-300 uppercase tracking-wider mb-3 px-1">
            我的好友 ({friends.length})
          </h3>
          {friends.length === 0 ? (
            <div className="card p-8 text-center">
              <p className="text-sm text-surface-300">还没有好友</p>
              <p className="text-xs text-surface-300/60 mt-1">搜索用户添加好友吧</p>
            </div>
          ) : (
            <div className="card divide-y divide-surface-100">
              {friends.map((f) => (
                <div
                  key={f.id}
                  onClick={() => navigate(`/chat/${f.id}`)}
                  className="flex items-center gap-3 p-4 cursor-pointer hover:bg-surface-50 transition-colors"
                >
                  <div className="relative">
                    <div className="avatar w-11 h-11 bg-brand-100 text-brand-600 text-sm">{f.nickname[0]}</div>
                    <div className={`absolute -bottom-0.5 -right-0.5 ${f.status === "online" ? "badge-online" : "badge-offline"}`} />
                  </div>
                  <div>
                    <span className="font-medium text-sm">{f.nickname}</span>
                    <span className={`ml-2 text-xs ${f.status === "online" ? "text-emerald-500" : "text-surface-300"}`}>
                      {f.status === "online" ? "在线" : "离线"}
                    </span>
                  </div>
                  <svg className="w-4 h-4 text-surface-300 ml-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                  </svg>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
