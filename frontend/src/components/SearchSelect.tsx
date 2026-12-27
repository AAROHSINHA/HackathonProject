import { useId, useState, type KeyboardEvent } from "react";
import type { Option } from "../types";
import { inputClass } from "./fieldStyles";

interface Props {
  label: string;
  options: Option[];
  value: Option | null;
  onChange: (value: Option | null) => void;
}

/** A dropdown that can be narrowed by typing, for lists with well over a hundred entries. */
export function SearchSelect({ label, options, value, onChange }: Props) {
  const id = useId();
  const [isOpen, setOpen] = useState(false);
  const [search, setSearch] = useState("");
  const [highlighted, setHighlighted] = useState(0);

  const term = search.trim().toLowerCase();
  const matches = options.filter((option) => option.label.toLowerCase().includes(term));

  function open() {
    setSearch("");
    setHighlighted(0);
    setOpen(true);
  }

  function choose(option: Option | null) {
    onChange(option);
    setOpen(false);
  }

  function handleKeyDown(event: KeyboardEvent) {
    if (!isOpen) {
      if (event.key === "ArrowDown" || event.key === "Enter") {
        event.preventDefault();
        open();
      }
      return;
    }
    if (event.key === "ArrowDown" || event.key === "ArrowUp") {
      event.preventDefault();
      const step = event.key === "ArrowDown" ? 1 : -1;
      setHighlighted((index) => Math.max(0, Math.min(matches.length - 1, index + step)));
    } else if (event.key === "Enter") {
      event.preventDefault();
      if (matches[highlighted]) choose(matches[highlighted]);
    } else if (event.key === "Escape") {
      setOpen(false);
    }
  }

  return (
    <div className="relative">
      <label htmlFor={id} className="mb-1 block text-xs font-medium text-muted">
        {label}
      </label>
      <input
        id={id}
        role="combobox"
        aria-expanded={isOpen}
        aria-controls={`${id}-list`}
        autoComplete="off"
        className={`${inputClass} cursor-pointer pr-14`}
        placeholder="Any"
        value={isOpen ? search : (value?.label ?? "")}
        onClick={() => !isOpen && open()}
        onChange={(event) => {
          setSearch(event.target.value);
          setHighlighted(0);
          setOpen(true);
        }}
        onBlur={() => setOpen(false)}
        onKeyDown={handleKeyDown}
      />
      {value && !isOpen && (
        <button
          type="button"
          onClick={() => choose(null)}
          className="absolute right-2 bottom-2 text-xs text-muted hover:text-accent"
        >
          Clear
        </button>
      )}
      {isOpen && (
        <ul
          id={`${id}-list`}
          role="listbox"
          className="absolute z-10 mt-1 max-h-60 w-full overflow-y-auto rounded-lg border border-line bg-surface py-1 shadow-lg"
        >
          {matches.length === 0 && <li className="px-3 py-2 text-sm text-muted">No match</li>}
          {matches.map((option, index) => (
            <li
              key={option.value}
              role="option"
              aria-selected={option.value === value?.value}
              ref={index === highlighted ? (item) => item?.scrollIntoView({ block: "nearest" }) : undefined}
              // Keeps the input focused, so the list does not close before the click lands.
              onMouseDown={(event) => event.preventDefault()}
              onMouseEnter={() => setHighlighted(index)}
              onClick={() => choose(option)}
              className={`cursor-pointer px-3 py-1.5 text-sm ${index === highlighted ? "bg-accent-soft" : ""}`}
            >
              {option.label}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
