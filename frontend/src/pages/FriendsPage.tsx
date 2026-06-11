import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import * as friendsService from "../services/friends";
import type { User, FriendRequest } from "../types";
import BottomNav from "../components/BottomNav";
import Avatar from "../components/Avatar";

type Tab = "friends" | "requests" | "search";

export default function FriendsPage() {
  const [friends, setFriends] = useState<User[]>([]);
  const [requests, setRequests] = useState<FriendRequest[]>([]);
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState<User[]>([]);
  const [searching, setSearching] = useState(false);
  const [activeTab, setActiveTab] = useState<Tab>("friends");
  const navigate = useNavigate();

  useEffect(() => {
    friendsService.getFriends().then(setFriends);
    friendsService.getPendingRequests().then((r) => {
      setRequests(r);
      if (r.length > 0) setActiveTab("requests");
    });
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
    <div className="min-h-screen bg-surface-50 pb-20">
      <header className="sticky top-0 z-40 glass-header">
        <div className="max-w-2xl mx-auto px-4 py-3">
          <h1 className="font-display text-xl font-bold text-surface-900">好友</h1>
        </div>
        {/* Tabs */}
        <div className="max-w-2xl mx-auto px-4 flex gap-6 border-b border-surface-100">
          <button
            onClick={() => setActiveTab("friends")}
            className={`pb-2.5 text-sm transition-colors ${activeTab === "friends" ? "tab-active" : "tab-inactive"}`}
          >
            好友列表 ({friends.length})
          </button>
          <button
            onClick={() => setActiveTab("requests")}
            className={`pb-2.5 text-sm transition-colors relative ${activeTab === "requests" ? "tab-active" : "tab-inactive"}`}
          >
            好友申请
            {requests.length > 0 && (
              <span className="absolute -top-1 -right-3 min-w-[16px] h-4 px-1 flex items-center justify-center bg-accent-red text-white text-[10px] font-bold rounded-full">
                {requests.length}
              </span>
            )}
          </button>
          <button
            onClick={() => setActiveTab("search")}
            className={`pb-2.5 text-sm transition-colors ${activeTab === "search" ? "tab-active" : "tab-inactive"}`}
          >
            添加好友
          </button>
        </div>
      </header>

      <div className="max-w-2xl mx-auto p-4 animate-fade-in">
        {/* Search tab */}
        {activeTab === "search" && (
          <div className="space-y-4">
            <div className="flex gap-2">
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && handleSearch()}
                placeholder="搜索用户 (昵称/邮箱/手机号)"
                className="flex-1 input-field"
                autoFocus
              />
              <button onClick={handleSearch} disabled={searching} className="btn-primary text-sm shrink-0 px-5">
                {searching ? "搜索中..." : "搜索"}
              </button>
            </div>

            {searchResults.length > 0 && (
              <div className="card divide-y divide-surface-100 animate-scale-in">
                {searchResults.map((u) => (
                  <div key={u.id} className="flex items-center justify-between p-4">
                    <div className="flex items-center gap-3">
                      <Avatar name={u.nickname} src={u.avatar_url} size="md" />
                      <div>
                        <p className="font-medium text-sm text-surface-800">{u.nickname}</p>
                        {u.signature && <p className="text-xs text-surface-400">{u.signature}</p>}
                      </div>
                    </div>
                    <button onClick={() => handleAddFriend(u.id)} className="btn-primary text-xs px-4 py-1.5">
                      添加
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Requests tab */}
        {activeTab === "requests" && (
          <div className="space-y-3">
            {requests.length === 0 ? (
              <div className="card p-10 text-center">
                <p className="text-sm text-surface-400">暂无好友申请</p>
              </div>
            ) : (
              <div className="card divide-y divide-surface-100">
                {requests.map((req) => (
                  <div key={req.id} className="flex items-center justify-between p-4">
                    <div className="flex items-center gap-3">
                      <div className="w-10 h-10 rounded-full bg-surface-100 flex items-center justify-center">
                        <svg className="w-5 h-5 text-surface-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M15.75 6a3.75 3.75 0 11-7.5 0 3.75 3.75 0 017.5 0zM4.501 20.118a7.5 7.5 0 0114.998 0" />
                        </svg>
                      </div>
                      <span className="text-sm text-surface-700">用户 {req.from_user_id.slice(0, 8)}...</span>
                    </div>
                    <div className="flex gap-2">
                      <button onClick={() => handleAccept(req.id)} className="btn-primary text-xs px-4 py-1.5">接受</button>
                      <button onClick={() => handleReject(req.id)} className="btn-secondary text-xs px-3 py-1.5">拒绝</button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Friends list tab */}
        {activeTab === "friends" && (
          <div>
            {friends.length === 0 ? (
              <div className="card p-10 text-center">
                <div className="w-14 h-14 mx-auto rounded-2xl bg-brand-50 flex items-center justify-center mb-4">
                  <svg className="w-7 h-7 text-brand-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M15 19.128a9.38 9.38 0 002.625.372 9.337 9.337 0 004.121-.952 4.125 4.125 0 00-7.533-2.493M15 19.128v-.003c0-1.113-.285-2.16-.786-3.07M15 19.128v.106A12.318 12.318 0 018.624 21c-2.331 0-4.512-.645-6.374-1.766l-.001-.109a6.375 6.375 0 0111.964-3.07M12 6.375a3.375 3.375 0 11-6.75 0 3.375 3.375 0 016.75 0zm8.25 2.25a2.625 2.625 0 11-5.25 0 2.625 2.625 0 015.25 0z" />
                  </svg>
                </div>
                <p className="text-sm font-medium text-surface-600">还没有好友</p>
                <p className="text-xs text-surface-400 mt-1">去添加好友吧</p>
                <button onClick={() => setActiveTab("search")} className="mt-4 btn-primary text-sm px-5 py-2">
                  添加好友
                </button>
              </div>
            ) : (
              <div className="card divide-y divide-surface-100">
                {friends.map((f) => (
                  <div
                    key={f.id}
                    onClick={() => navigate(`/chat/${f.id}`)}
                    className="flex items-center gap-3 p-4 cursor-pointer hover:bg-surface-50 active:bg-surface-100 transition-colors"
                  >
                    <Avatar
                      name={f.nickname}
                      src={f.avatar_url}
                      size="md"
                      status={f.status as "online" | "offline"}
                    />
                    <div className="flex-1">
                      <span className="font-medium text-sm text-surface-800">{f.nickname}</span>
                      {f.signature && <p className="text-xs text-surface-400 mt-0.5">{f.signature}</p>}
                    </div>
                    <span className={`text-xs ${f.status === "online" ? "text-accent-green" : "text-surface-400"}`}>
                      {f.status === "online" ? "在线" : "离线"}
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>

      <BottomNav />
    </div>
  );
}
