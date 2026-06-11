import { useState } from "react";

const EMOJIS = [
  "😀", "😂", "🥲", "😊", "😍", "🥰", "😘", "😜",
  "🤔", "😅", "😢", "😭", "😤", "🥺", "😎", "🤩",
  "👍", "👎", "👏", "🙏", "💪", "❤️", "🔥", "⭐",
  "🎉", "💯", "✅", "❌", "👀", "💬", "🤝", "😴",
];

interface Props {
  onSelect: (emoji: string) => void;
  onClose: () => void;
}

export default function EmojiPicker({ onSelect, onClose }: Props) {
  return (
    <div className="absolute bottom-full mb-2 left-0 card p-3 animate-scale-in shadow-elevated z-50">
      <div className="grid grid-cols-8 gap-1">
        {EMOJIS.map((emoji) => (
          <button
            key={emoji}
            onClick={() => { onSelect(emoji); onClose(); }}
            className="w-9 h-9 flex items-center justify-center text-lg rounded-lg hover:bg-surface-100 transition-colors"
          >
            {emoji}
          </button>
        ))}
      </div>
    </div>
  );
}
