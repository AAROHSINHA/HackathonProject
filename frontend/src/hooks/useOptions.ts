import { useCallback, useEffect, useState } from "react";
import { getOptions } from "../api/count";
import type { Options } from "../types";

export function useOptions() {
  const [options, setOptions] = useState<Options | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let isCurrent = true;
    getOptions()
      .then((loaded) => isCurrent && setOptions(loaded))
      .catch((reason: Error) => isCurrent && setError(reason.message));
    return () => {
      isCurrent = false;
    };
  }, [attempt]);

  const retry = useCallback(() => {
    setError(null);
    setAttempt((value) => value + 1);
  }, []);

  return { options, error, retry };
}
