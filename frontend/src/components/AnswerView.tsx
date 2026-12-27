import type { Answer } from "../types";

export function AnswerView({ answer }: { answer: Answer }) {
  if (answer.type === "count") {
    return (
      <p>
        <span className="text-3xl font-semibold text-accent">{answer.count.toLocaleString()}</span>
        <span className="ml-2 text-muted">patients</span>
      </p>
    );
  }
  return <p className="leading-relaxed">{answer.text}</p>;
}
