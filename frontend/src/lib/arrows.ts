import { Chess, type Square } from "chess.js";
import { playMove } from "./moves";

export type Arrow = [Square, Square, string];

const MAX_ARROWS = 3;

export const ARROW_COLORS = ["rgba(47, 138, 91, 0.95)", "rgba(44, 78, 160, 0.78)", "rgba(44, 78, 160, 0.46)"];

export const USER_ARROW_COLOR = "rgba(255, 196, 0, 0.9)";

export function toArrows(fen: string, moves: string[]): Arrow[] {
  const arrows: Arrow[] = [];
  const game = new Chess(fen);
  for (const token of moves.slice(0, MAX_ARROWS)) {
    const move = playMove(game, token);
    if (!move) break;
    arrows.push([move.from, move.to, ARROW_COLORS[arrows.length]]);
  }
  return arrows;
}
