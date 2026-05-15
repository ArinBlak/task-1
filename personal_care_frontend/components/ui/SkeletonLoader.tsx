export function ChatSkeleton() {
  return (
    <div className="space-y-4 p-4">
      {[1, 2, 3].map((i) => (
        <div key={i} className={`flex gap-3 ${i % 2 === 0 ? "flex-row-reverse" : ""}`}>
          <div className="w-8 h-8 rounded-full bg-black/[0.06] shimmer flex-shrink-0" />
          <div className={`space-y-2 max-w-[70%] ${i % 2 === 0 ? "items-end" : ""} flex flex-col`}>
            <div className="h-4 w-16 rounded bg-black/[0.04] shimmer" />
            <div className={`h-14 rounded-2xl bg-black/[0.04] shimmer ${i === 1 ? "w-64" : "w-48"}`} />
          </div>
        </div>
      ))}
    </div>
  );
}

export function ProductSkeleton() {
  return (
    <div className="card-surface overflow-hidden">
      <div className="h-1.5 bg-black/[0.04] shimmer" />
      <div className="p-4 space-y-3">
        <div className="h-3 w-20 bg-black/[0.04] shimmer rounded" />
        <div className="h-4 w-full bg-black/[0.05] shimmer rounded" />
        <div className="h-4 w-3/4 bg-black/[0.04] shimmer rounded" />
        <div className="flex gap-1">
          <div className="h-5 w-16 bg-black/[0.04] shimmer rounded-full" />
          <div className="h-5 w-20 bg-black/[0.04] shimmer rounded-full" />
        </div>
        <div className="h-9 bg-black/[0.04] shimmer rounded-xl" />
      </div>
    </div>
  );
}

export function InsightSkeleton() {
  return (
    <div className="p-3 space-y-3">
      {[1, 2, 3].map((i) => (
        <div key={i} className="card-surface p-3 space-y-2">
          <div className="h-3 w-24 bg-black/[0.04] shimmer rounded" />
          <div className="flex gap-1 flex-wrap">
            <div className="h-5 w-16 bg-black/[0.04] shimmer rounded-full" />
            <div className="h-5 w-20 bg-black/[0.04] shimmer rounded-full" />
            <div className="h-5 w-12 bg-black/[0.04] shimmer rounded-full" />
          </div>
        </div>
      ))}
    </div>
  );
}
