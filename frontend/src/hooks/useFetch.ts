import { useCallback, useEffect, useRef, useState } from "react";
import { getErrorMessage } from "../api/client";

type State<T> = { key: string; data: T | null; error: string | null };

/**
 * Runs `load` whenever `key` changes (or reload() is called).
 * - `loading` is true until the result for the current key has arrived.
 * - `data` keeps the previous result while the next one loads, so lists
 *   do not flash empty when you change a filter.
 */
export function useFetch<T>(key: string, load: () => Promise<T>) {
  const [state, setState] = useState<State<T> | null>(null);
  const [version, setVersion] = useState(0);
  const loadRef = useRef(load);
  const requestKey = `${key}#${version}`;

  useEffect(() => {
    loadRef.current = load;
  });

  useEffect(() => {
    let cancelled = false;
    loadRef
      .current()
      .then((data) => {
        if (!cancelled) setState({ key: requestKey, data, error: null });
      })
      .catch((error: unknown) => {
        if (!cancelled) {
          setState({ key: requestKey, data: null, error: getErrorMessage(error) });
        }
      });
    return () => {
      cancelled = true; // ignore a response that arrives after the key changed
    };
  }, [requestKey]);

  const reload = useCallback(() => setVersion((value) => value + 1), []);

  return {
    data: state?.data ?? null,
    error: state?.key === requestKey ? state.error : null,
    loading: state?.key !== requestKey,
    reload,
  };
}