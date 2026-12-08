export type Stage = "play" | "busy" | "solved" | "failed";
export type Promotion = "q" | "r" | "b" | "n";

export const PROMOTIONS: { value: Promotion; label: string; white: string; black: string }[] = [
  { value: "q", label: "Queen", white: "♕", black: "♛" },
  { value: "r", label: "Rook", white: "♖", black: "♜" },
  { value: "b", label: "Bishop", white: "♗", black: "♝" },
  { value: "n", label: "Knight", white: "♘", black: "♞" },
];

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
