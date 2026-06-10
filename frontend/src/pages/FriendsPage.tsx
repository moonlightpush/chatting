import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import * as friendsService from "../services/friends";
import type { User, FriendRequest } from "../types";

export default function FriendsPage() {
  const [friends, setFriends] = useState<User[]>([]);
  const [requests, setRequests] = useState<FriendRequest[]>([]);
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState<User[]>([]);
  const navigate = useNavigate();

  useEffect(() => {
    friendsService.getFriends().then(setFriends);
    friendsService.getPendingRequests().then(setRequests);
  }, []);

  const handleSearch = async () => {
    if (!searchQuery.trim()) return;
    const results = await friendsService.searchUsers(searchQuery);
    setSearchResults(results);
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
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow-sm px-4 py-3 flex items-center gap-3">
        <Link to="/" className="text-blue-600 text-sm">&larr; 返回</Link>
        <span className="font-medium">好友</span>
      </header>

      <div className="max-w-lg mx-auto p-4 space-y-6">
        {/* Search */}
        <div className="flex gap-2">
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleSearch()}
            placeholder="搜索用户..."
            className="flex-1 px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
          <button onClick={handleSearch} className="px-4 py-2 bg-blue-600 text-white rounded-lg">
            搜索
          </button>
        </div>

        {searchResults.length > 0 && (
          <div className="space-y-2">
            <h3 className="text-sm font-semibold text-gray-500">搜索结果</h3>
            {searchResults.map((u) => (
              <div key={u.id} className="flex items-center justify-between p-3 bg-white rounded-lg">
                <div className="flex items-center gap-2">
                  <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center text-blue-600 text-sm font-bold">
                    {u.nickname[0]}
                  </div>
                  <span className="text-sm">{u.nickname}</span>
                </div>
                <button
                  onClick={() => handleAddFriend(u.id)}
                  className="text-xs px-3 py-1 bg-blue-600 text-white rounded-full"
                >
                  添加
                </button>
              </div>
            ))}
          </div>
        )}

        {/* Pending requests */}
        {requests.length > 0 && (
          <div className="space-y-2">
            <h3 className="text-sm font-semibold text-gray-500">好友申请 ({requests.length})</h3>
            {requests.map((req) => (
              <div key={req.id} className="flex items-center justify-between p-3 bg-white rounded-lg">
                <span className="text-sm">来自 {req.from_user_id.slice(0, 8)}...</span>
                <div className="flex gap-2">
                  <button onClick={() => handleAccept(req.id)} className="text-xs px-3 py-1 bg-green-500 text-white rounded-full">接受</button>
                  <button onClick={() => handleReject(req.id)} className="text-xs px-3 py-1 bg-gray-300 rounded-full">拒绝</button>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Friend list */}
        <div className="space-y-2">
          <h3 className="text-sm font-semibold text-gray-500">我的好友 ({friends.length})</h3>
          {friends.length === 0 && <p className="text-gray-400 text-sm">还没有好友</p>}
          {friends.map((f) => (
            <div
              key={f.id}
              onClick={() => navigate(`/chat/${f.id}`)}
              className="flex items-center gap-3 p-3 bg-white rounded-lg cursor-pointer hover:bg-gray-100"
            >
              <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center text-blue-600 font-bold">
                {f.nickname[0]}
              </div>
              <div>
                <span className="font-medium text-sm">{f.nickname}</span>
                <span className={`ml-2 text-xs ${f.status === "online" ? "text-green-500" : "text-gray-400"}`}>
                  {f.status === "online" ? "在线" : "离线"}
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
