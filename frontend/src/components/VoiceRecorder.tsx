import { useState, useRef } from "react";

interface Props {
  onRecorded: (blob: Blob) => void;
  onCancel: () => void;
}

export default function VoiceRecorder({ onRecorded, onCancel }: Props) {
  const [recording, setRecording] = useState(false);
  const [duration, setDuration] = useState(0);
  const mediaRecorder = useRef<MediaRecorder | null>(null);
  const chunks = useRef<Blob[]>([]);
  const timer = useRef<number | null>(null);

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream, { mimeType: "audio/webm" });
      mediaRecorder.current = recorder;
      chunks.current = [];

      recorder.ondataavailable = (e) => chunks.current.push(e.data);
      recorder.onstop = () => {
        const blob = new Blob(chunks.current, { type: "audio/webm" });
        stream.getTracks().forEach((t) => t.stop());
        onRecorded(blob);
      };

      recorder.start();
      setRecording(true);
      setDuration(0);
      timer.current = window.setInterval(() => setDuration((d) => d + 1), 1000);
    } catch {
      onCancel();
    }
  };

  const stopRecording = () => {
    if (mediaRecorder.current && recording) {
      mediaRecorder.current.stop();
      setRecording(false);
      if (timer.current) clearInterval(timer.current);
    }
  };

  const cancel = () => {
    if (mediaRecorder.current && recording) {
      mediaRecorder.current.stop();
      mediaRecorder.current.stream.getTracks().forEach((t) => t.stop());
    }
    if (timer.current) clearInterval(timer.current);
    setRecording(false);
    onCancel();
  };

  const formatTime = (s: number) => `${Math.floor(s / 60)}:${(s % 60).toString().padStart(2, "0")}`;

  return (
    <div className="absolute bottom-full mb-2 left-0 right-0 card p-4 animate-scale-in shadow-elevated z-50">
      <div className="flex items-center justify-between">
        {!recording ? (
          <>
            <span className="text-sm text-surface-700">点击开始录音</span>
            <div className="flex gap-2">
              <button onClick={startRecording} className="btn-primary text-sm px-4 py-1.5">
                开始录音
              </button>
              <button onClick={onCancel} className="btn-ghost text-sm">取消</button>
            </div>
          </>
        ) : (
          <>
            <div className="flex items-center gap-3">
              <span className="w-3 h-3 bg-red-500 rounded-full animate-pulse" />
              <span className="text-sm font-medium text-surface-700">{formatTime(duration)}</span>
              {duration >= 60 && <span className="text-xs text-red-500">最长60秒</span>}
            </div>
            <div className="flex gap-2">
              <button onClick={stopRecording} className="btn-primary text-sm px-4 py-1.5">
                发送
              </button>
              <button onClick={cancel} className="btn-ghost text-sm text-red-500">取消</button>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
