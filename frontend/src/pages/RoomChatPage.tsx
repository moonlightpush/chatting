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
    if (roomId) {
      getRoomMessages(roomId).then((msgs) => setMessages(msgs.reverse()));
    }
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
            id: msg.id,
            sender_id: msg.sender_id,
            receiver_id: null,
            room_id: msg.room_id,
            type: msg.type as "text",
            content: msg.content,
            status: "sent",
            created_at: msg.created_at,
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
    <div className="h-screen flex flex-col bg-gray-50">
      <header className="bg-white shadow-sm px-4 py-3 flex items-center gap-3">
        <Link to="/" className="text-blue-600 text-sm">&larr; 返回</Link>
        <span className="font-medium">群聊</span>
      </header>

      <div className="flex-1 overflow-y-auto p-4 space-y-3">
        {messages.map((msg) => (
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
