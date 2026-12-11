import { Chess } from "chess.js";

export function isCheckmate(fen: string): boolean {
  try {
    return new Chess(fen).isCheckmate();
  } catch {
    return false;
  }
}

export function mateSquare(fen: string): string | null {
  try {
    const game = new Chess(fen);
    if (!game.isCheckmate()) return null;
    const king = game
      .board()
      .flat()
      .find((piece) => piece?.type === "k" && piece.color === game.turn());
    return king?.square ?? null;
  } catch {
    return null;
  }
}
