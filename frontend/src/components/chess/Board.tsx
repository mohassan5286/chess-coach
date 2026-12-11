import { memo, useEffect, useState, type ComponentProps, type CSSProperties } from "react";
import { Chessboard } from "react-chessboard";
import type { Classification } from "@/api/types";
import MoveGlyph from "./MoveGlyph";

type BoardProps = ComponentProps<typeof Chessboard>;
type Orientation = "white" | "black";

const DARK_SQUARE: Record<string, string> = { backgroundColor: "var(--board-dark)" };
const LIGHT_SQUARE: Record<string, string> = { backgroundColor: "var(--board-light)" };
const NOTATION: Record<string, string | number> = {
  fontSize: "11px",
  fontWeight: 700,
  fontFamily: "var(--font-ui)",
};
const FLAT_BOARD: Record<string, string | number> = { borderRadius: 0 };
const NO_ARROWS: never[] = [];
const SQUARE_PERCENT = 12.5;
const MATE_GLYPH_STYLE = { "--c": "var(--loss)" } as CSSProperties;

const PIECES = ["wP", "wN", "wB", "wR", "wQ", "wK", "bP", "bN", "bB", "bR", "bQ", "bK"];

const CUSTOM_PIECES = Object.fromEntries(
  PIECES.map((piece) => [
    piece,
    ({ squareWidth }: { squareWidth: number }) => (
      <img
        src={`/pieces/${piece}.svg`}
        alt=""
        draggable={false}
        style={{ width: squareWidth, height: squareWidth }}
      />
    ),
  ]),
);

export interface Badge {
  square: string;
  classification: Classification | null;
}

interface Props extends Omit<BoardProps, "customDarkSquareStyle" | "customLightSquareStyle"> {
  badge?: Badge | null;
  mateSquare?: string | null;
}

function squarePosition(square: string, orientation: Orientation) {
  const file = square.charCodeAt(0) - 97;
  const rank = Number(square[1]) - 1;
  return orientation === "white"
    ? { left: file * SQUARE_PERCENT, top: (7 - rank) * SQUARE_PERCENT }
    : { left: (7 - file) * SQUARE_PERCENT, top: rank * SQUARE_PERCENT };
}

const placement = (position: { left: number; top: number }): CSSProperties => ({
  left: `${position.left}%`,
  top: `${position.top}%`,
});

function Board({
  badge,
  mateSquare,
  boardOrientation = "white",
  customArrows = NO_ARROWS,
  onSquareRightClick,
  ...rest
}: Props) {
  const [marks, setMarks] = useState<string[]>([]);

  useEffect(() => setMarks([]), [rest.position]);

  const toggleMark = (square: string) =>
    setMarks((current) =>
      current.includes(square) ? current.filter((s) => s !== square) : [...current, square],
    );

  return (
    <div className="board-frame" onClick={() => setMarks((current) => (current.length ? [] : current))}>
      <Chessboard
        {...rest}
        boardOrientation={boardOrientation}
        customArrows={customArrows}
        animationDuration={180}
        onSquareRightClick={(square) => {
          toggleMark(square);
          onSquareRightClick?.(square);
        }}
        customDarkSquareStyle={DARK_SQUARE}
        customLightSquareStyle={LIGHT_SQUARE}
        customNotationStyle={NOTATION}
        customBoardStyle={FLAT_BOARD}
        customPieces={CUSTOM_PIECES}
      />
      {marks.map((square) => (
        <div
          key={square}
          className="board-mark"
          style={placement(squarePosition(square, boardOrientation))}
        />
      ))}
      {mateSquare && (
        <div className="board-badge" style={placement(squarePosition(mateSquare, boardOrientation))}>
          <span className="glyph" style={MATE_GLYPH_STYLE} role="img" aria-label="Checkmate">
            #
          </span>
        </div>
      )}
      {badge && (
        <div className="board-badge" style={placement(squarePosition(badge.square, boardOrientation))}>
          <MoveGlyph classification={badge.classification} />
        </div>
      )}
    </div>
  );
}

export default memo(Board);
