export const START_FEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";

export function parsePlacement(fen: string): string[] {
  const cells: string[] = [];
  for (const char of fen.split(" ")[0]) {
    if (char === "/") continue;
    if (/\d/.test(char)) {
      for (let i = 0; i < Number(char); i++) cells.push("");
    } else {
      cells.push(char);
    }
  }
  return cells.length === 64 ? cells : new Array(64).fill("");
}
