import { memo } from "react";
import { parsePlacement } from "@/lib/fen";

const FIGURES: Record<string, string> = { k: "♚", q: "♛", r: "♜", b: "♝", n: "♞", p: "♟" };
const CELL = 10;

interface Props {
  fen: string;
  flipped?: boolean;
  label?: string;
}

function MiniBoard({ fen, flipped = false, label }: Props) {
  return (
    <svg
      className="mini"
      viewBox="0 0 80 80"
      role="img"
      aria-label={label ?? "Chess position"}
      shapeRendering="crispEdges"
    >
      {parsePlacement(fen).map((piece, index) => {
        const file = index % 8;
        const rank = Math.floor(index / 8);
        const x = (flipped ? 7 - file : file) * CELL;
        const y = (flipped ? 7 - rank : rank) * CELL;
        const isWhite = piece !== "" && piece === piece.toUpperCase();
        return (
          <g key={index}>
            <rect
              x={x}
              y={y}
              width={CELL}
              height={CELL}
              fill={(file + rank) % 2 ? "var(--board-dark)" : "var(--board-light)"}
            />
            {piece && (
              <text
                x={x + 5}
                y={y + 5.6}
                fontSize="9"
                fill={isWhite ? "#fbfaf7" : "#1b1b1b"}
                stroke={isWhite ? "#1b1b1b" : "#fbfaf7"}
                strokeWidth="0.35"
                paintOrder="stroke"
              >
                {FIGURES[piece.toLowerCase()]}
              </text>
            )}
          </g>
        );
      })}
    </svg>
  );
}

export default memo(MiniBoard);
