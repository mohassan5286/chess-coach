import type { Color, GameHistoryItem, GameResult } from "@/api/types";

export const RESULT_UI: Record<GameResult, { label: string; symbol: string }> = {
  won: { label: "Win", symbol: "✓" },
  lost: { label: "Loss", symbol: "✕" },
  drew: { label: "Draw", symbol: "=" },
  unknown: { label: "Unknown", symbol: "?" },
};

export function gameOutcome({ review }: GameHistoryItem): { result: GameResult; color: Color | undefined } {
  return { result: review.summary.result ?? "unknown", color: review.summary.color ?? undefined };
}

export const winRate = (wins: number, total: number): number | null =>
  total > 0 ? Math.round((wins / total) * 100) : null;
