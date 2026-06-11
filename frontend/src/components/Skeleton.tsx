export function MessageSkeleton() {
  return (
    <div className="space-y-4 p-4 animate-pulse">
      {[...Array(5)].map((_, i) => (
        <div key={i} className={`flex ${i % 2 === 0 ? "justify-start" : "justify-end"}`}>
          <div className={`rounded-2xl h-10 ${i % 2 === 0 ? "w-48 bg-surface-100" : "w-36 bg-brand-100"}`} />
        </div>
      ))}
    </div>
  );
}

export function ConversationSkeleton() {
  return (
    <div className="space-y-2 animate-pulse">
      {[...Array(6)].map((_, i) => (
        <div key={i} className="flex items-center gap-3 p-3">
          <div className="w-10 h-10 rounded-full bg-surface-200" />
          <div className="flex-1 space-y-2">
            <div className="h-3.5 bg-surface-200 rounded w-24" />
            <div className="h-3 bg-surface-100 rounded w-40" />
          </div>
        </div>
      ))}
    </div>
  );
}

export function ProfileSkeleton() {
  return (
    <div className="space-y-6 animate-pulse p-6">
      <div className="flex flex-col items-center gap-3">
        <div className="w-20 h-20 rounded-full bg-surface-200" />
        <div className="h-4 bg-surface-200 rounded w-24" />
      </div>
      <div className="space-y-4">
        <div className="h-10 bg-surface-100 rounded-xl" />
        <div className="h-10 bg-surface-100 rounded-xl" />
      </div>
    </div>
  );
}
