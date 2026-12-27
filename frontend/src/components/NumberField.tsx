import { inputClass } from "./fieldStyles";

interface Props {
  label: string;
  value: string;
  onChange: (value: string) => void;
  disabled?: boolean;
}

export function NumberField({ label, value, onChange, disabled }: Props) {
  return (
    <label className="block">
      <span className="mb-1 block text-xs font-medium text-muted">{label}</span>
      <input
        type="number"
        step="any"
        min="0"
        className={inputClass}
        placeholder="Any"
        value={value}
        disabled={disabled}
        onChange={(event) => onChange(event.target.value)}
      />
    </label>
  );
}
