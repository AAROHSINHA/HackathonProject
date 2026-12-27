import { useEffect, useRef } from "react";
import type { Turn } from "../types";
import { AnswerSkeleton } from "./AnswerSkeleton";
import { AnswerView } from "./AnswerView";

export function MessageList({ turns }: { turns: Turn[] }) {
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [turns]);

  return (
    <div className="mx-auto w-full max-w-2xl space-y-8 px-4 py-6">
      {turns.map((turn) => (
        <article key={turn.id} className="space-y-4">
          <div className="flex justify-end">
            <p className="max-w-[85%] rounded-2xl rounded-br-md bg-accent-soft px-4 py-2.5 break-words whitespace-pre-wrap">
              {turn.question}
            </p>
          </div>
          <div aria-live="polite" className="flex gap-3">
            <span className="mt-2 size-2.5 shrink-0 rounded-full bg-accent" />
            <div className="min-w-0 flex-1">
              {turn.answer ? <AnswerView answer={turn.answer} /> : <AnswerSkeleton />}
            </div>
          </div>
        </article>
      ))}
      <div ref={endRef} />
    </div>
  );
}
