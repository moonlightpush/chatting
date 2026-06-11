interface AvatarProps {
  name: string;
  src?: string | null;
  size?: "sm" | "md" | "lg" | "xl";
  status?: "online" | "offline" | "busy";
  className?: string;
}

const sizeMap = {
  sm: "w-8 h-8 text-xs",
  md: "w-10 h-10 text-sm",
  lg: "w-12 h-12 text-base",
  xl: "w-16 h-16 text-lg",
};

const colorMap = [
  "bg-brand-100 text-brand-600",
  "bg-emerald-100 text-emerald-600",
  "bg-violet-100 text-violet-600",
  "bg-amber-100 text-amber-600",
  "bg-rose-100 text-rose-600",
  "bg-cyan-100 text-cyan-600",
];

function getColorByName(name: string) {
  let hash = 0;
  for (let i = 0; i < name.length; i++) {
    hash = name.charCodeAt(i) + ((hash << 5) - hash);
  }
  return colorMap[Math.abs(hash) % colorMap.length];
}

export default function Avatar({ name, src, size = "md", status, className = "" }: AvatarProps) {
  const sizeClass = sizeMap[size];
  const colorClass = getColorByName(name);

  return (
    <div className={`relative inline-flex shrink-0 ${className}`}>
      <div className={`avatar ${sizeClass} ${src ? "" : colorClass}`}>
        {src ? (
          <img src={src} alt={name} className="w-full h-full object-cover rounded-full" />
        ) : (
          <span>{name[0]?.toUpperCase()}</span>
        )}
      </div>
      {status && (
        <div className={`absolute -bottom-0.5 -right-0.5 ${
          status === "online" ? "badge-online" : status === "busy" ? "badge-busy" : "badge-offline"
        }`} />
      )}
    </div>
  );
}
