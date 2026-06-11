import { useEffect, useRef, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { useWsStore } from "../stores/wsStore";
import { useAuthStore } from "../stores/authStore";
import { getRoomMessages } from "../services/rooms";
import MessageBubble from "../components/MessageBubble";
import EmojiPicker from "../components/EmojiPicker";
import VoiceRecorder from "../components/VoiceRecorder";
import api from "../services/api";
import type { Message, WsMessage } from "../types";

export default function RoomChatPage() {
  const { roomId } = useParams<{ roomId: string }>();
  const { send, setOnMessage } = useWsStore();
  const { user } = useAuthStore();
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [showEmoji, setShowEmoji] = useState(false);
  const [showVoice, setShowVoice] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);
  const fileRef = useRef<HTMLInputElement>(null);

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

  const handleSend = (msgType = "text", content?: string) => {
    const text = content || input.trim();
    if (!text || !roomId) return;
    send({ type: "room_msg", room_id: roomId, content: { type: msgType, text } });
    if (!content) setInput("");
  };

  const handleImageUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const formData = new FormData();
    formData.append("file", file);
    try {
      const res = await api.post("/chat/upload/image", formData);
      handleSend("image", res.data.url);
    } catch { /* ignore */ }
    e.target.value = "";
  };

  const handleVoiceRecorded = async (blob: Blob) => {
    setShowVoice(false);
    const formData = new FormData();
    formData.append("file", blob, "voice.webm");
    try {
      const res = await api.post("/chat/upload/voice", formData);
      handleSend("voice", res.data.url);
    } catch { /* ignore */ }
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
          <Link to={`/room/${roomId}/info`} className="btn-ghost p-2 ml-auto">
            <svg className="w-5 h-5 text-surface-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9.594 3.94c.09-.542.56-.94 1.11-.94h2.593c.55 0 1.02.398 1.11.94l.213 1.281c.063.374.313.686.645.87.074.04.147.083.22.127.324.196.72.257 1.075.124l1.217-.456a1.125 1.125 0 011.37.49l1.296 2.247a1.125 1.125 0 01-.26 1.431l-1.003.827c-.293.24-.438.613-.431.992a6.759 6.759 0 010 .255c-.007.378.138.75.43.99l1.005.828c.424.35.534.954.26 1.43l-1.298 2.247a1.125 1.125 0 01-1.369.491l-1.217-.456c-.355-.133-.75-.072-1.076.124a6.57 6.57 0 01-.22.128c-.331.183-.581.495-.644.869l-.213 1.28c-.09.543-.56.941-1.11.941h-2.594c-.55 0-1.02-.398-1.11-.94l-.213-1.281c-.062-.374-.312-.686-.644-.87a6.52 6.52 0 01-.22-.127c-.325-.196-.72-.257-1.076-.124l-1.217.456a1.125 1.125 0 01-1.369-.49l-1.297-2.247a1.125 1.125 0 01.26-1.431l1.004-.827c.292-.24.437-.613.43-.992a6.932 6.932 0 010-.255c.007-.378-.138-.75-.43-.99l-1.004-.828a1.125 1.125 0 01-.26-1.43l1.297-2.247a1.125 1.125 0 011.37-.491l1.216.456c.356.133.751.072 1.076-.124.072-.044.146-.087.22-.128.332-.183.582-.495.644-.869l.214-1.281z" />
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
            </svg>
          </Link>
        </div>
      </header>

      <div className="flex-1 overflow-y-auto">
        <div className="max-w-2xl mx-auto p-4 space-y-3">
          {messages.length === 0 && (
            <p className="text-center text-sm text-surface-300 py-12">群聊已创建，发送第一条消息吧</p>
          )}
          {messages.map((msg) => (
            <div key={msg.id} className={`flex ${msg.sender_id === user?.id ? "justify-end" : "justify-start"} animate-slide-up`}>
              <MessageBubble type={msg.type} content={msg.content} isMine={msg.sender_id === user?.id} />
            </div>
          ))}
          <div ref={bottomRef} />
        </div>
      </div>

      <div className="shrink-0 bg-white border-t border-surface-100 relative">
        {showEmoji && (
          <EmojiPicker onSelect={(emoji) => handleSend("emoji", emoji)} onClose={() => setShowEmoji(false)} />
        )}
        {showVoice && (
          <VoiceRecorder onRecorded={handleVoiceRecorded} onCancel={() => setShowVoice(false)} />
        )}
        <div className="max-w-2xl mx-auto px-4 py-3 flex items-center gap-2">
          <input type="file" ref={fileRef} onChange={handleImageUpload} accept="image/*" className="hidden" />
          <button onClick={() => fileRef.current?.click()} title="发送图片" className="btn-ghost p-2 text-surface-300 hover:text-brand-500">
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M2.25 15.75l5.159-5.159a2.25 2.25 0 013.182 0l5.159 5.159m-1.5-1.5l1.409-1.409a2.25 2.25 0 013.182 0l2.909 2.909m-18 3.75h16.5a1.5 1.5 0 001.5-1.5V6a1.5 1.5 0 00-1.5-1.5H3.75A1.5 1.5 0 002.25 6v12a1.5 1.5 0 001.5 1.5zm10.5-11.25h.008v.008h-.008V8.25zm.375 0a.375.375 0 11-.75 0 .375.375 0 01.75 0z" />
            </svg>
          </button>
          <button onClick={() => { setShowVoice(!showVoice); setShowEmoji(false); }} title="发送语音" className={`btn-ghost p-2 ${showVoice ? "text-brand-500" : "text-surface-300 hover:text-brand-500"}`}>
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 18.75a6 6 0 006-6v-1.5m-6 7.5a6 6 0 01-6-6v-1.5m6 7.5v3.75m-3.75 0h7.5M12 15.75a3 3 0 01-3-3V4.5a3 3 0 116 0v8.25a3 3 0 01-3 3z" />
            </svg>
          </button>
          <button onClick={() => { setShowEmoji(!showEmoji); setShowVoice(false); }} title="表情" className={`btn-ghost p-2 ${showEmoji ? "text-brand-500" : "text-surface-300 hover:text-brand-500"}`}>
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M15.182 15.182a4.5 4.5 0 01-6.364 0M21 12a9 9 0 11-18 0 9 9 0 0118 0zM9.75 9.75c0 .414-.168.75-.375.75S9 10.164 9 9.75 9.168 9 9.375 9s.375.336.375.75zm-.375 0h.008v.015h-.008V9.75zm5.625 0c0 .414-.168.75-.375.75s-.375-.336-.375-.75.168-.75.375-.75.375.336.375.75zm-.375 0h.008v.015h-.008V9.75z" />
            </svg>
          </button>
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleSend()}
            placeholder="输入消息... (输入 @AI助手 提问)"
            className="flex-1 input-field py-2.5"
          />
          <button onClick={() => handleSend()} disabled={!input.trim()} className="btn-primary px-5 disabled:opacity-40">
            发送
          </button>
        </div>
      </div>
    </div>
  );
}
