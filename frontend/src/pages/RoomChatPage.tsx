import { useEffect, useRef, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { useWsStore } from "../stores/wsStore";
import { useAuthStore } from "../stores/authStore";
import { getRoomMessages } from "../services/rooms";
import type { Message, WsMessage } from "../types";

export default function RoomChatPage() {
  const { roomId } = useParams<{ roomId: string }>();
  const { send, setOnMessage } = useWsStore();
  const { user } = useAuthStore();
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (roomId) getRoomMessages(roomId).then((msgs) => setMessages(msgs.reverse()));
  }, [roomId]);

  useEffect(() => {
    setOnMessage((data: WsMessage) => {
      if (data.type === "new_message") {
        const msg = data.message as {
          id: string; sender_id: string; room_id: string;
          type: string; content: string; created_at: string;
        };
        if (msg.room_id === roomId) {
          setMessages((prev) => [...prev, {
            id: msg.id, sender_id: msg.sender_id, receiver_id: null,
            room_id: msg.room_id, type: msg.type as "text", content: msg.content,
            status: "sent", created_at: msg.created_at,
          }]);
        }
      }
    });
  }, [roomId]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSend = () => {
    if (!input.trim() || !roomId) return;
    send({ type: "room_msg", room_id: roomId, content: { type: "text", text: input } });
    setInput("");
  };

  return (
    <div className="h-screen flex flex-col bg-surface-50">
      <header className="shrink-0 bg-white/80 backdrop-blur-lg border-b border-surface-100 px-4 py-3">
        <div className="max-w-2xl mx-auto flex items-center gap-3">
          <Link to="/" className="btn-ghost text-sm p-2 -ml-2">
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
            </svg>
          </Link>
          <div className="flex items-center gap-2">
            <div className="avatar w-8 h-8 bg-emerald-50 text-emerald-600 text-xs">G</div>
            <span className="font-display font-semibold text-sm">群聊</span>
          </div>
        </div>
      </header>

      <div className="flex-1 overflow-y-auto">
        <div className="max-w-2xl mx-auto p-4 space-y-3">
          {messages.length === 0 && (
            <p className="text-center text-sm text-surface-300 py-12">群聊已创建，发送第一条消息吧</p>
          )}
          {messages.map((msg) => {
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
