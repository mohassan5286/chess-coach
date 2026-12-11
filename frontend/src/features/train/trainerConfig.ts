export type Stage = "play" | "busy" | "solved" | "failed";
export type Promotion = "q" | "r" | "b" | "n";
export type PieceColor = "white" | "black";

export const PROMOTIONS: { value: Promotion; label: string }[] = [
  { value: "q", label: "Queen" },
  { value: "r", label: "Rook" },
  { value: "b", label: "Bishop" },
  { value: "n", label: "Knight" },
];

export const pieceSrc = (color: PieceColor, piece: string) =>
  `/pieces/${color === "white" ? "w" : "b"}${piece.toUpperCase()}.svg`;

export const MARK_COLORS = [
  "rgba(226, 85, 71, 0.85)",
  "rgba(46, 160, 90, 0.8)",
  "rgba(54, 117, 214, 0.8)",
  "rgba(240, 180, 40, 0.85)",
];

export const REPLY_DELAY_MS = 450;
export const REPLAY_INTERVAL_MS = 800;

export const prettyTag = (tag: string) =>
  tag
    .replace(/_/g, " ")
    .replace(/([a-z])([A-Z]|\d)/g, "$1 $2")
    .toLowerCase();
    