import type { ReviewMove } from "@/api/types";

export const WIN_PERSPECTIVE: "mover" | "white" = "mover";

const toPercent = (value: number) => (value <= 1 ? value * 100 : value);

export function whiteWin(move: ReviewMove, when: "before" | "after"): number {
  const value = toPercent(when === "before" ? move.win_before : move.win_after);
  const fromWhite = WIN_PERSPECTIVE === "white" || move.color === "white" ? value : 100 - value;
  return Math.max(0, Math.min(100, fromWhite));
}
