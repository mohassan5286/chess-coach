import { useCallback, useState } from "react";
import { MARK_COLORS } from "./trainerConfig";

export function useSquareMarks() {
  const [marks, setMarks] = useState<Record<string, number>>({});

  const cycleMark = useCallback((square: string) => {
    setMarks((current) => {
      const next = (current[square] ?? -1) + 1;
      if (next >= MARK_COLORS.length) {
        const { [square]: _removed, ...rest } = current;
        return rest;
      }
      return { ...current, [square]: next };
    });
  }, []);

  const clearMarks = useCallback(() => setMarks({}), []);

  return { marks, hasMarks: Object.keys(marks).length > 0, cycleMark, clearMarks };
}
