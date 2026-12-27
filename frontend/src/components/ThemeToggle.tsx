import { MoonIcon, SunIcon } from "./icons";

interface Props {
  isDark: boolean;
  onToggle: () => void;
}

export function ThemeToggle({ isDark, onToggle }: Props) {
  return (
    <button
      type="button"
      role="switch"
      aria-checked={isDark}
      aria-label="Dark mode"
      onClick={onToggle}
      className={`group relative h-7 w-13 shrink-0 rounded-full border border-line transition-colors ${
        isDark ? "bg-accent-soft" : "bg-sunken"
      }`}
    >
      {/* The knob stretches while pressed and springs back on release. */}
      <span
        className={`absolute top-0.5 flex h-5.5 w-5.5 items-center justify-center rounded-full bg-surface text-accent shadow transition-all duration-300 ease-[cubic-bezier(0.34,1.56,0.64,1)] group-active:h-5 group-active:w-7 ${
          isDark ? "left-[calc(100%-1.5rem)] group-active:left-[calc(100%-1.875rem)]" : "left-0.5"
        }`}
      >
        {isDark ? <MoonIcon className="size-3.5" /> : <SunIcon className="size-3.5" />}
      </span>
    </button>
  );
}
