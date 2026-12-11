import { memo } from "react";
import { parsePlacement } from "@/lib/fen";

const CELL = 10;

interface Props {
  fen: string;
  flipped?: boolean;
  label?: string;
}

const pieceSrc = (piece: string) =>
  `/pieces/${piece === piece.toUpperCase() ? "w" : "b"}${piece.toUpperCase()}.svg`;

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
        return (
          <g key={index}>
            <rect
              x={x}
              y={y}
              width={CELL}
              height={CELL}
              fill={(file + rank) % 2 ? "var(--board-dark)" : "var(--board-light)"}
            />
            {piece && <image href={pieceSrc(piece)} x={x} y={y} width={CELL} height={CELL} />}
          </g>
        );
      })}
    </svg>
  );
}

export default memo(MiniBoard);
