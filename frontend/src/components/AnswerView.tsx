import type { Answer } from "../types";

export function AnswerView({ answer }: { answer: Answer }) {
  return (
    <div className="space-y-3">
      {answer.type === "count" ? (
        <p>
          <span className="text-3xl font-semibold text-accent">{answer.count.toLocaleString()}</span>
          <span className="ml-2 text-muted">patients</span>
        </p>
      ) : (
        <p className="leading-relaxed">{answer.text}</p>
      )}

      {answer.understood && answer.understood.length > 0 && (
        <div className="rounded-xl border border-line bg-surface px-4 py-3 text-sm">
          <p className="pb-1 text-xs font-medium text-muted">What was counted</p>
          <ul className="space-y-0.5">
            {answer.understood.map((line) => (
              <li key={line}>{line}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
