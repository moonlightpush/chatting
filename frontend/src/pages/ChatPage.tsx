import { useEffect, useRef, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { useChatStore } from "../stores/chatStore";
import { useWsStore } from "../stores/wsStore";
import { useAuthStore } from "../stores/authStore";
import type { WsMessage } from "../types";

export default function ChatPage() {
  const { userId } = useParams<{ userId: string }>();
  const { currentMessages, fetchMessages, addMessage } = useChatStore();
  const { send, setOnMessage } = useWsStore();
  const { user } = useAuthStore();
  const [input, setInput] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (userId) fetchMessages(userId);
  }, [userId]);

  useEffect(() => {
    setOnMessage((data: WsMessage) => {
      if (data.type === "new_message" || data.type === "message_sent") {
        const msg = data.message as {
          id: string; sender_id: string; receiver_id: string;
          type: string; content: string; created_at: string;
        };
        if (msg.sender_id === userId || msg.receiver_id === userId) {
          addMessage({
            id: msg.id,
            sender_id: msg.sender_id,
            receiver_id: msg.receiver_id,
            room_id: null,
            type: msg.type as "text",
            content: msg.content,
            status: "sent",
            created_at: msg.created_at,
          });
        }
      }
    });
  }, [userId]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [currentMessages]);

  const handleSend = () => {
    if (!input.trim() || !userId) return;
    send({ type: "private_msg", to: userId, content: { type: "text", text: input } });
    setInput("");
  };

  return (
    <div className="h-screen flex flex-col bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm px-4 py-3 flex items-center gap-3">
        <Link to="/" className="text-blue-600 text-sm">&larr; 返回</Link>
        <span className="font-medium">私聊</span>
      </header>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-3">
        {currentMessages.map((msg) => (
          <div
            key={msg.id}
            className={`flex ${msg.sender_id === user?.id ? "justify-end" : "justify-start"}`}
          >
            <div
              className={`max-w-[70%] px-4 py-2 rounded-2xl text-sm ${
                msg.sender_id === user?.id
                  ? "bg-blue-600 text-white"
                  : "bg-white text-gray-800 shadow-sm"
              }`}
            >
              {msg.content}
            </div>
          </div>
        ))}
        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <div className="bg-white border-t px-4 py-3 flex gap-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleSend()}
          placeholder="输入消息..."
          className="flex-1 px-4 py-2 border rounded-full focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        <button
          onClick={handleSend}
          className="px-4 py-2 bg-blue-600 text-white rounded-full hover:bg-blue-700 transition"
        >
          发送
        </button>
      </div>
    </div>
  );
}
