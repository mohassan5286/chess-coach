import type { Classification } from "@/api/types";
import { capitalize } from "./format";

export const CLASS_ORDER: Classification[] = [
  "brilliant",
  "great",
  "best",
  "excellent",
  "good",
  "book",
  "forced",
  "inaccuracy",
  "mistake",
  "miss",
  "blunder",
];

const GLYPHS: Record<Classification, string> = {
  brilliant: "!!",
  great: "!",
  best: "★",
  excellent: "✓",
  good: "○",
  book: "B",
  forced: "□",
  inaccuracy: "?!",
  mistake: "?",
  miss: "✕",
  blunder: "??",
};

export const classMeta = (classification: Classification | null) => ({
  label: classification ? capitalize(classification) : "Move",
  color: classification ? `var(--cls-${classification})` : "var(--muted)",
  glyph: classification ? GLYPHS[classification] : "·",
});

export const isError = (classification: Classification | null) =>
  classification === "mistake" || classification === "miss" || classification === "blunder";
