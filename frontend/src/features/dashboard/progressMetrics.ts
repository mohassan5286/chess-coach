import type { ProgressMetric } from "@/api/types";

export interface Series {
  key: string;
  label: string;
  color: string;
}

export interface MetricConfig {
  label: string;
  kind: "line" | "bar" | "stack";
  series: Series[];
}

export const METRICS: Record<ProgressMetric, MetricConfig> = {
  accuracy: {
    label: "Accuracy",
    kind: "line",
    series: [{ key: "accuracy", label: "Accuracy %", color: "var(--s1)" }],
  },
  estimated_elo: {
    label: "Estimated Elo",
    kind: "line",
    series: [{ key: "estimated_elo", label: "Elo", color: "var(--s1)" }],
  },
  games: {
    label: "Games played",
    kind: "bar",
    series: [{ key: "games", label: "Games", color: "var(--s1)" }],
  },
  results: {
    label: "Results",
    kind: "stack",
    series: [
      { key: "wins", label: "Wins", color: "var(--win)" },
      { key: "draws", label: "Draws", color: "var(--draw)" },
      { key: "losses", label: "Losses", color: "var(--loss)" },
    ],
  },
  phases_accuracy: {
    label: "Accuracy by phase",
    kind: "line",
    series: [
      { key: "opening", label: "Opening", color: "var(--s1)" },
      { key: "middlegame", label: "Middlegame", color: "var(--s2)" },
      { key: "endgame", label: "Endgame", color: "var(--s3)" },
    ],
  },
};

export const METRIC_OPTIONS = (Object.keys(METRICS) as ProgressMetric[]).map((value) => ({
  value,
  label: METRICS[value].label,
}));

export const PERIOD_OPTIONS = [
  { value: "month" as const, label: "This month" },
  { value: "year" as const, label: "This year" },
];

export const COLOR_OPTIONS = [
  { value: "both" as const, label: "Both colors" },
  { value: "white" as const, label: "White" },
  { value: "black" as const, label: "Black" },
];

export function toNumber(value: unknown): number | null {
  const parsed =
    typeof value === "number"
      ? value
      : typeof value === "string" && value.trim() !== ""
        ? Number(value)
        : NaN;
  return Number.isFinite(parsed) ? parsed : null;
}

export function formatValue(value: unknown): string {
  return typeof value === "number" ? String(Math.round(value * 10) / 10) : String(value ?? "-");
}

export function describeDetail(body: unknown): string {
  const detail = (body as { detail?: unknown } | null)?.detail;
  if (typeof detail === "string") return detail;
  if (!Array.isArray(detail)) return "";
  return detail
    .map((item: { loc?: unknown[]; msg?: string }) => {
      const field = (item.loc ?? []).filter((part) => part !== "query").join(".");
      return `${field}: ${item.msg}`;
    })
    .join("; ");
}
