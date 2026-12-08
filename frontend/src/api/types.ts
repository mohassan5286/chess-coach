export type Color = "white" | "black";
export type Phase = "opening" | "middlegame" | "endgame";
export type PracticeFocus = "any" | "tactics" | "mating" | "calculation";
export type ProgressPeriod = "month" | "year";
export type ProgressMetric = "games" | "accuracy" | "estimated_elo" | "phases_accuracy" | "results";
export type GameResult = "won" | "lost" | "drew" | "unknown";

export type Classification =
  | "brilliant"
  | "great"
  | "best"
  | "excellent"
  | "good"
  | "book"
  | "forced"
  | "inaccuracy"
  | "mistake"
  | "miss"
  | "blunder";

export interface ReviewSummary {
  game_accuracy: Record<Color, number>;
  estimated_elo: Record<Color, number>;
  phases: Record<string, Partial<Record<Color, { accuracy?: number } | null>>>;
  move_classification_counts: Record<Color, Record<string, number>>;
  opening: { eco: string | null; name: string };
  result?: GameResult;
  color?: Color | null;
}

export interface ReviewMove {
  ply: number;
  color: Color;
  san: string;
  fen_before: string;
  fen_after: string;
  top_moves: string[];
  win_before: number;
  win_after: number;
  accuracy: number;
  classification: Classification | null;
}

export interface GameReview {
  summary: ReviewSummary;
  moves: ReviewMove[];
}

export interface GameHistoryItem {
  created_at: string;
  review: GameReview;
}

export interface Profile {
  username: string;
  total_games: number;
  wins: number;
  draws: number;
  losses: number;
  accuracy: number | null;
  estimated_elo: number | null;
  phases_accuracy: Record<string, number | null>;
  top_opening: string | null;
}

export interface ProgressQuery {
  metric: ProgressMetric;
  period?: ProgressPeriod;
  year?: number;
  month?: number;
  color?: Color;
}

export type ProgressPoint = { period: string } & Record<string, unknown>;

export interface Progress {
  metric: ProgressMetric;
  period: ProgressPeriod;
  points: ProgressPoint[];
}

export interface Puzzle {
  status: string;
  puzzle_id: string;
  fen: string;
  color: Color;
  rating: number;
  moves_to_solve: number;
  focus_tag?: string;
  focus?: PracticeFocus;
  phase?: Phase | null;
}

export interface Unavailable {
  status: string;
  message: string;
}

export interface AnswerResult {
  result: "continue" | "solved" | "failed";
  reply?: string | null;
  solution?: string[] | null;
  tags?: string[] | null;
}

export type Answerer = (id: string, moves: string[]) => Promise<AnswerResult>;
