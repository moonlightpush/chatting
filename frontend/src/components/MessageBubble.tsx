interface Props {
  type: string;
  content: string;
  isMine: boolean;
}

export default function MessageBubble({ type, content, isMine }: Props) {
  const baseClass = `max-w-[75%] rounded-2xl text-sm leading-relaxed ${
    isMine
      ? "bg-brand-600 text-white rounded-br-md"
      : "bg-white text-surface-800 shadow-card border border-surface-100 rounded-bl-md"
  }`;

  if (type === "image") {
    return (
      <div className={`${baseClass} p-1 overflow-hidden`}>
        <img src={content} alt="图片" className="rounded-xl max-w-[280px] max-h-[280px] object-cover" loading="lazy" />
      </div>
    );
  }

  if (type === "voice") {
    return (
      <div className={`${baseClass} px-4 py-3 flex items-center gap-2`}>
        <svg className={`w-5 h-5 shrink-0 ${isMine ? "text-white/80" : "text-brand-500"}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M19.114 5.636a9 9 0 010 12.728M16.463 8.288a5.25 5.25 0 010 7.424M6.75 8.25l4.72-4.72a.75.75 0 011.28.53v15.88a.75.75 0 01-1.28.53l-4.72-4.72H4.51c-.88 0-1.704-.507-1.938-1.354A9.01 9.01 0 012.25 12c0-.83.112-1.633.322-2.396C2.806 8.756 3.63 8.25 4.51 8.25H6.75z" />
        </svg>
        <audio src={content} controls className="h-8 max-w-[200px]" />
      </div>
    );
  }

  if (type === "emoji") {
    return (
      <div className={`${baseClass} px-3 py-2`}>
        <span className="text-3xl">{content}</span>
      </div>
    );
  }

  // Default: text
  return (
    <div className={`${baseClass} px-4 py-2.5`}>
      {content}
    </div>
  );
}
