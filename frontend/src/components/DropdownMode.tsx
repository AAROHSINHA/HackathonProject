import { useState, type FormEvent } from "react";
import { countPatients } from "../api/count";
import { useOptions } from "../hooks/useOptions";
import type { Answer, Filters, Option } from "../types";
import { AnswerSkeleton } from "./AnswerSkeleton";
import { AnswerView } from "./AnswerView";
import { NumberField } from "./NumberField";
import { SearchSelect } from "./SearchSelect";

const toNumber = (text: string) => (text.trim() === "" ? undefined : Number(text));

export function DropdownMode() {
  const { options, error, retry } = useOptions();
  const [condition, setCondition] = useState<Option | null>(null);
  const [drug, setDrug] = useState<Option | null>(null);
  const [lab, setLab] = useState<Option | null>(null);
  const [above, setAbove] = useState("");
  const [below, setBelow] = useState("");
  const [minAge, setMinAge] = useState("");
  const [maxAge, setMaxAge] = useState("");
  const [afterDrug, setAfterDrug] = useState(false);
  const [answer, setAnswer] = useState<Answer | null>(null);
  const [isLoading, setLoading] = useState(false);

  const canCount = Boolean(condition || drug || lab) && !isLoading;
  const canUseAfterDrug = Boolean(drug && lab);

  // An old answer must not stay on screen next to changed filters.
  function change<T>(setter: (value: T) => void) {
    return (value: T) => {
      setter(value);
      setAnswer(null);
    };
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (!canCount) return;

    // Undefined fields are dropped when the request is turned into JSON.
    const filters: Filters = {
      condition: condition?.value,
      drug: drug?.value,
      lab: lab?.value,
      above: lab ? toNumber(above) : undefined,
      below: lab ? toNumber(below) : undefined,
      min_age: toNumber(minAge),
      max_age: toNumber(maxAge),
      after_first_drug: canUseAfterDrug && afterDrug,
    };

    setLoading(true);
    setAnswer(null);
    setAnswer(await countPatients(filters));
    setLoading(false);
  }

  if (error) {
    return (
      <div className="flex flex-1 flex-col items-center justify-center gap-3 px-4 text-center text-muted">
        <p>{error}</p>
        <button type="button" onClick={retry} className="rounded-lg border border-line px-3 py-1.5 text-sm text-ink hover:border-accent">
          Try again
        </button>
      </div>
    );
  }

  if (!options) {
    return (
      <div className="mx-auto w-full max-w-2xl px-4 py-6">
        <AnswerSkeleton first="Loading the lists..." />
      </div>
    );
  }

  return (
    <div className="flex-1 overflow-y-auto">
      <form onSubmit={handleSubmit} className="mx-auto w-full max-w-2xl space-y-5 px-4 py-6">
        <fieldset disabled={isLoading} className="space-y-4">
          <SearchSelect label="Diagnosis" options={options.conditions} value={condition} onChange={change(setCondition)} />
          <SearchSelect label="Drug" options={options.drugs} value={drug} onChange={change(setDrug)} />
          <SearchSelect label="Lab test" options={options.labs} value={lab} onChange={change(setLab)} />

          <div className="grid grid-cols-2 gap-3">
            <NumberField label="Result above" value={above} onChange={change(setAbove)} disabled={!lab} />
            <NumberField label="Result below" value={below} onChange={change(setBelow)} disabled={!lab} />
            <NumberField label="Minimum age" value={minAge} onChange={change(setMinAge)} />
            <NumberField label="Maximum age" value={maxAge} onChange={change(setMaxAge)} />
          </div>

          <label className={`flex items-center gap-2 text-sm ${canUseAfterDrug ? "cursor-pointer" : "text-muted"}`}>
            <input
              type="checkbox"
              className="size-4 accent-accent"
              checked={canUseAfterDrug && afterDrug}
              disabled={!canUseAfterDrug}
              onChange={(event) => change(setAfterDrug)(event.target.checked)}
            />
            Only tests on a later day than the first time the drug was started
          </label>
        </fieldset>

        <button
          type="submit"
          disabled={!canCount}
          className="w-full rounded-xl bg-accent py-2.5 text-sm font-semibold text-white transition-opacity hover:opacity-90 disabled:opacity-40"
        >
          Count patients
        </button>

        <div aria-live="polite">
          {isLoading && <AnswerSkeleton />}
          {answer && <AnswerView answer={answer} />}
        </div>
        <p className="text-center text-xs text-muted">Only patient counts are shown. Counts under 10 are hidden.</p>
      </form>
    </div>
  );
}
