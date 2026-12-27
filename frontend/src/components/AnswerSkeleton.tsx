export function AnswerSkeleton() {
  return (
    <div role="status" aria-label="Loading answer" className="animate-pulse space-y-2.5 py-1">
      <div className="h-3 w-3/4 rounded-full bg-line" />
      <div className="h-3 w-1/2 rounded-full bg-line" />
      <div className="h-3 w-2/3 rounded-full bg-line" />
    </div>
  );
}
