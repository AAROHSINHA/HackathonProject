import { useEffect, useState } from "react";

// Each message replaces the first one after the wait has lasted this many seconds.
const LATER_STEPS = [
  { after: 4, text: "Hang in there, this is taking a little longer than usual." },
  { after: 12, text: "The server may be waking up. This can take up to a minute." },
  { after: 45, text: "Still working on it. Thank you for your patience." },
];

export function AnswerSkeleton({ first = "Counting patients..." }) {
  const [seconds, setSeconds] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => setSeconds((value) => value + 1), 1000);
    return () => clearInterval(timer);
  }, []);

  const message = LATER_STEPS.findLast((step) => seconds >= step.after)?.text ?? first;

  return (
    <div role="status" className="space-y-3 py-1">
      <p className="text-sm text-muted">{message}</p>
      <div aria-hidden="true" className="animate-pulse space-y-2.5">
        <div className="h-3 w-3/4 rounded-full bg-line" />
        <div className="h-3 w-1/2 rounded-full bg-line" />
        <div className="h-3 w-2/3 rounded-full bg-line" />
      </div>
    </div>
  );
}
