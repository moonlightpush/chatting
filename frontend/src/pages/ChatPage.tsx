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
            id: msg.id, sender_id: msg.sender_id, receiver_id: msg.receiver_id,
            room_id: null, type: msg.type as "text", content: msg.content,
            status: "sent", created_at: msg.created_at,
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
    <div className="h-screen flex flex-col bg-surface-50">
      {/* Header */}
      <header className="shrink-0 bg-white/80 backdrop-blur-lg border-b border-surface-100 px-4 py-3">
        <div className="max-w-2xl mx-auto flex items-center gap-3">
          <Link to="/" className="btn-ghost text-sm p-2 -ml-2">
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
            </svg>
          </Link>
          <div className="flex items-center gap-2">
            <div className="avatar w-8 h-8 bg-brand-100 text-brand-600 text-xs">U</div>
            <span className="font-display font-semibold text-sm">私聊</span>
          </div>
        </div>
      </header>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto">
        <div className="max-w-2xl mx-auto p-4 space-y-3">
          {currentMessages.length === 0 && (
            <p className="text-center text-sm text-surface-300 py-12">发送第一条消息开始聊天</p>
          )}
          {currentMessages.map((msg) => {
            const isMine = msg.sender_id === user?.id;
            return (
              <div key={msg.id} className={`flex ${isMine ? "justify-end" : "justify-start"} animate-slide-up`}>
                <div className={`max-w-[75%] px-4 py-2.5 rounded-2xl text-sm leading-relaxed ${
                  isMine
                    ? "bg-brand-600 text-white rounded-br-md"
                    : "bg-white text-surface-800 shadow-card border border-surface-100 rounded-bl-md"
                }`}>
                  {msg.content}
                </div>
              </div>
            );
          })}
          <div ref={bottomRef} />
        </div>
      </div>

      {/* Input */}
      <div className="shrink-0 bg-white border-t border-surface-100">
        <div className="max-w-2xl mx-auto px-4 py-3 flex gap-3">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleSend()}
            placeholder="输入消息..."
            className="flex-1 input-field py-2.5"
          />
          <button onClick={handleSend} disabled={!input.trim()} className="btn-primary px-5 disabled:opacity-40">
            发送
          </button>
        </div>
      </div>
    </div>
  );
}
