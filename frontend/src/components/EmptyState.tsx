const EXAMPLES = [
  "How many patients have type 2 diabetes?",
  "How many patients are taking metformin?",
  "How many adults on metformin had an HbA1c above 5.7% afterwards?",
];

export function EmptyState({ onPick }: { onPick: (question: string) => void }) {
  return (
    <div className="mx-auto flex min-h-full w-full max-w-2xl flex-col justify-center px-4 py-8">
      <h1 className="text-center text-3xl font-semibold tracking-tight">
        What would you like to <span className="text-accent">count</span>?
      </h1>
      <p className="mt-3 text-center text-muted">Ask a question about the patient group in plain English.</p>
      <ul className="mt-8 space-y-2">
        {EXAMPLES.map((example) => (
          <li key={example}>
            <button
              type="button"
              onClick={() => onPick(example)}
              className="w-full rounded-xl border border-line bg-surface px-4 py-3 text-left text-sm transition-colors hover:border-accent"
            >
              {example}
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}
