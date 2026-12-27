import type { Mode } from "../types";

const MODES: { value: Mode; label: string }[] = [
  { value: "chat", label: "Chat" },
  { value: "dropdown", label: "Dropdown" },
];

interface Props {
  mode: Mode;
  onChange: (mode: Mode) => void;
}

export function ModeSwitch({ mode, onChange }: Props) {
  return (
    <div role="group" aria-label="Query mode" className="relative grid grid-cols-2 rounded-full border border-line bg-sunken p-1">
      {/* The highlight slides under whichever option is selected. */}
      <span
        aria-hidden="true"
        className={`absolute inset-y-1 left-1 w-[calc(50%-0.25rem)] rounded-full bg-surface shadow-sm transition-transform duration-300 ease-[cubic-bezier(0.34,1.4,0.64,1)] ${
          mode === "dropdown" ? "translate-x-full" : ""
        }`}
      />
      {MODES.map(({ value, label }) => (
        <button
          key={value}
          type="button"
          aria-pressed={mode === value}
          onClick={() => onChange(value)}
          className={`relative w-24 rounded-full py-1 text-sm font-medium transition-colors ${
            mode === value ? "text-accent" : "text-muted hover:text-ink"
          }`}
        >
          {label}
        </button>
      ))}
    </div>
  );
}
