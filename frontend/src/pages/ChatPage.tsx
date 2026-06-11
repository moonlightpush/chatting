import { useEffect, useRef, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { useChatStore } from "../stores/chatStore";
import { useWsStore } from "../stores/wsStore";
import { useAuthStore } from "../stores/authStore";
import MessageBubble from "../components/MessageBubble";
import EmojiPicker from "../components/EmojiPicker";
import VoiceRecorder from "../components/VoiceRecorder";
import api from "../services/api";
import type { WsMessage } from "../types";

export default function ChatPage() {
  const { userId } = useParams<{ userId: string }>();
  const { currentMessages, fetchMessages, addMessage } = useChatStore();
  const { send, setOnMessage } = useWsStore();
  const { user } = useAuthStore();
  const [input, setInput] = useState("");
  const [showEmoji, setShowEmoji] = useState(false);
  const [showVoice, setShowVoice] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);
  const fileRef = useRef<HTMLInputElement>(null);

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

  const handleSend = (msgType = "text", content?: string) => {
    const text = content || input.trim();
    if (!text || !userId) return;
    send({ type: "private_msg", to: userId, content: { type: msgType, text } });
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
            <div className="avatar w-8 h-8 bg-brand-100 text-brand-600 text-xs">U</div>
            <span className="font-display font-semibold text-sm">私聊</span>
          </div>
        </div>
      </header>

      <div className="flex-1 overflow-y-auto">
        <div className="max-w-2xl mx-auto p-4 space-y-3">
          {currentMessages.length === 0 && (
            <p className="text-center text-sm text-surface-300 py-12">发送第一条消息开始聊天</p>
          )}
          {currentMessages.map((msg) => (
            <div key={msg.id} className={`flex ${msg.sender_id === user?.id ? "justify-end" : "justify-start"} animate-slide-up`}>
              <MessageBubble type={msg.type} content={msg.content} isMine={msg.sender_id === user?.id} />
            </div>
          ))}
          <div ref={bottomRef} />
        </div>
      </div>

      <div className="shrink-0 bg-white border-t border-surface-100 relative">
        {showEmoji && (
          <EmojiPicker
            onSelect={(emoji) => handleSend("emoji", emoji)}
            onClose={() => setShowEmoji(false)}
          />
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
            placeholder="输入消息..."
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
