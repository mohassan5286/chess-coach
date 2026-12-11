import { Chess, type Move } from "chess.js";

export interface Played {
  from: string;
  to: string;
  promotion?: string;
  san: string;
}

export interface Step extends Played {
  fen: string;
}

type MoveToken = string | { from: string; to: string; promotion?: string };

const UCI = /^([a-h][1-8])([a-h][1-8])([qrbn])?$/;

function tryMove(game: Chess, token: MoveToken): Move | null {
  try {
    return game.move(token) ?? null;
  } catch {
    return null;
  }
}

export function playMove(game: Chess, token: MoveToken): Move | null {
  const move = tryMove(game, token);
  if (move) return move;
  const uci = typeof token === "string" ? UCI.exec(token) : null;
  return uci ? tryMove(game, { from: uci[1], to: uci[2], promotion: uci[3] }) : null;
}

export function buildLine(fen: string, line: string[]): Step[] {
  const game = new Chess(fen);
  const steps: Step[] = [];
  for (const token of line) {
    const move = playMove(game, token);
    if (!move) break;
    steps.push({ fen: game.fen(), san: move.san, from: move.from, to: move.to, promotion: move.promotion });
  }
  return steps;
}

export function playedSquares(fenBefore: string, san: string): [string, string] | null {
  try {
    const move = playMove(new Chess(fenBefore), san);
    return move ? [move.from, move.to] : null;
  } catch {
    return null;
  }
}
