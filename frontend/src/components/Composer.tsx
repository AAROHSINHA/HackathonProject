import { useState, type FormEvent, type KeyboardEvent } from "react";
import { ArrowUpIcon } from "./icons";

interface Props {
  disabled: boolean;
  onSubmit: (question: string) => void;
}

export function Composer({ disabled, onSubmit }: Props) {
  const [text, setText] = useState("");
  const canSend = text.trim().length > 0 && !disabled;

  function send(event?: FormEvent) {
    event?.preventDefault();
    if (!canSend) return;
    onSubmit(text.trim());
    setText("");
  }

  function handleKeyDown(event: KeyboardEvent) {
    // Enter sends; Shift+Enter starts a new line.
    if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) {
      event.preventDefault();
      send();
    }
  }

  return (
    <form onSubmit={send} className="mx-auto w-full max-w-2xl px-4 pb-4">
      <div className="flex items-end gap-2 rounded-2xl border border-line bg-surface p-2 shadow-sm transition-colors focus-within:border-accent">
        <textarea
          rows={1}
          value={text}
          maxLength={500}
          aria-label="Your question"
          placeholder="Ask how many patients…"
          onChange={(event) => setText(event.target.value)}
          onKeyDown={handleKeyDown}
          className="max-h-40 flex-1 resize-none field-sizing-content bg-transparent px-2 py-1.5 outline-none placeholder:text-muted"
        />
        <button
          type="submit"
          aria-label="Send question"
          disabled={!canSend}
          className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-accent text-white transition-opacity hover:opacity-90 disabled:opacity-35"
        >
          <ArrowUpIcon />
        </button>
      </div>
      <p className="pt-2 text-center text-xs text-muted">
        Only patient counts are shown. Counts under 10 are hidden.
      </p>
    </form>
  );
}
