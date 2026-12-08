import { useCallback, useRef, useState } from "react";
import { api, isUnavailable } from "@/api/client";
import type { Phase, PracticeFocus, Puzzle } from "@/api/types";

export type Mode = "mistakes" | "practice";

const UNAVAILABLE_MESSAGES: Record<Mode, string> = {
  mistakes: "No puzzles yet. Review a game first so we can learn from your mistakes.",
  practice: "No puzzles match these filters. Try another focus or phase.",
};

export function usePuzzleLoader(mode: Mode, focus: PracticeFocus, phase: Phase | "any") {
  const [puzzle, setPuzzle] = useState<Puzzle | null>(null);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);
  const loadingRef = useRef(false);
  const requestId = useRef(0);

  const load = async () => {
    if (loadingRef.current) return;
    loadingRef.current = true;
    const id = ++requestId.current;
    setLoading(true);
    setMessage("");
    setPuzzle(null);

    try {
      const response =
        mode === "mistakes"
          ? await api.nextMistakePuzzle()
          : await api.nextPractice(focus, phase === "any" ? undefined : phase);

      if (id !== requestId.current) return;
      if (isUnavailable(response)) setMessage(UNAVAILABLE_MESSAGES[mode]);
      else setPuzzle(response);
    } catch {
      if (id === requestId.current) setMessage("Could not load a puzzle. Try again.");
    } finally {
      if (id === requestId.current) {
        loadingRef.current = false;
        setLoading(false);
      }
    }
  };

  const reset = useCallback(() => {
    requestId.current++;
    loadingRef.current = false;
    setLoading(false);
    setPuzzle(null);
    setMessage("");
  }, []);

  return { puzzle, message, loading, load, reset };
}
