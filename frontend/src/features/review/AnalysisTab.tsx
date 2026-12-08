import { useCallback, useEffect, useMemo, useRef, useState, type CSSProperties } from "react";
import type { Color, ReviewMove } from "@/api/types";
import Board from "@/components/chess/Board";
import MoveGlyph from "@/components/chess/MoveGlyph";
import Button from "@/components/ui/Button";
import { useHotkeys } from "@/hooks/useHotkeys";
import { useSounds } from "@/hooks/useSounds";
import { ARROW_COLORS, USER_ARROW_COLOR, toArrows } from "@/lib/arrows";
import { classMeta, isError } from "@/lib/classification";
import { isCheckmate, mateSquare } from "@/lib/mate";
import { playedSquares } from "@/lib/moves";
import { whiteWin } from "@/lib/winProb";
import WinProbChart, { type WinPoint } from "./WinProbChart";
import "./analysis.css";

interface Props {
  moves: ReviewMove[];
  mine?: Color;
}

interface SheetRow {
  no: number;
  white?: number;
  black?: number;
}

const LINE_LABELS = ["Best move", "Reply", "Follow-up"];

export default function AnalysisTab({ moves, mine }: Props) {
  const [selected, setSelected] = useState(0);
  const [after, setAfter] = useState(false);
  const [flipped, setFlipped] = useState(false);
  const listRef = useRef<HTMLDivElement>(null);
  const playSound = useSounds();
  const move = moves[selected];
  const lastIndex = moves.length - 1;
  const atEnd = selected === lastIndex && after;

  const goTo = useCallback(
    (index: number) => {
      setSelected(Math.max(0, Math.min(moves.length - 1, index)));
      setAfter(false);
    },
    [moves.length],
  );

  const goToNextMistake = () => {
    const index = moves.findIndex(
      (m, i) => i > selected && m.color === (mine ?? m.color) && isError(m.classification),
    );
    if (index >= 0) goTo(index);
  };

  const stepNext = () => {
    if (selected < lastIndex) goTo(selected + 1);
    else if (lastIndex >= 0) setAfter(true);
  };
  const stepPrevious = () => (after ? setAfter(false) : goTo(selected - 1));
  const goToEnd = () => {
    if (lastIndex < 0) return;
    setSelected(lastIndex);
    setAfter(true);
  };

  useHotkeys({ ArrowRight: stepNext, ArrowLeft: stepPrevious, Home: () => goTo(0), End: goToEnd });

  const arrows = useMemo(
    () => (move && !after ? toArrows(move.fen_before, move.top_moves) : []),
    [move, after],
  );
  const played = useMemo(() => (move ? playedSquares(move.fen_before, move.san) : null), [move]);
  const previous = moves[selected - 1];
  const previousPlayed = useMemo(
    () => (previous ? playedSquares(previous.fen_before, previous.san) : null),
    [previous],
  );
  const highlighted = after ? played : previousPlayed;

  const squareStyles = useMemo(() => {
    const styles: Record<string, { backgroundColor: string }> = {};
    highlighted?.forEach((square) => {
      styles[square] = { backgroundColor: "var(--hl-move)" };
    });
    return styles;
  }, [highlighted]);

  const shownFen = move ? (after ? move.fen_after : move.fen_before) : null;
  const mateSq = useMemo(() => (shownFen ? mateSquare(shownFen) : null), [shownFen]);

  const lastShown = useRef(`${selected}:${after}`);
  useEffect(() => {
    const key = `${selected}:${after}`;
    if (key === lastShown.current) return;
    lastShown.current = key;
    const shownMove = after ? moves[selected] : moves[selected - 1];
    if (!shownMove) return;
    const hasMateMark = shownMove.san.includes("#") || !isCheckmate(shownMove.fen_after);
    playSound(hasMateMark ? shownMove.san : `${shownMove.san}#`);
  }, [selected, after, moves, playSound]);

  const winData = useMemo<WinPoint[]>(() => moves.map((m, i) => ({ i, w: whiteWin(m, "after") })), [moves]);

  const rows = useMemo(() => {
    const result: SheetRow[] = [];
    moves.forEach((m, index) => {
      const no = Math.ceil(m.ply / 2);
      let row = result[result.length - 1];
      if (!row || row.no !== no) {
        row = { no };
        result.push(row);
      }
      row[m.color] = index;
    });
    return result;
  }, [moves]);

  useEffect(() => {
    const list = listRef.current;
    const current = list?.querySelector<HTMLElement>('[aria-current="true"]');
    if (list && current)
      list.scrollTop = current.offsetTop - list.clientHeight / 2 + current.clientHeight / 2;
  }, [selected]);

  if (!move) return <div className="panel empty">No moves to show.</div>;

  const meta = classMeta(move.classification);
  const whiteSide = (mine ?? "white") === "white";
  const orientation = whiteSide !== flipped ? "white" : "black";
  const winChance = Math.round(whiteWin(move, after ? "after" : "before"));

  const renderCell = (index: number | undefined) => {
    if (index == null) return <span />;
    const cellMove = moves[index];
    return (
      <button type="button" className="mv" aria-current={index === selected} onClick={() => goTo(index)}>
        <MoveGlyph classification={cellMove.classification} small />
        {cellMove.san}
      </button>
    );
  };

  return (
    <div className="analysis">
      <div className="board-col">
        <div className="board-row">
          <div
            className="evalbar"
            data-bottom={orientation}
            role="img"
            aria-label={`White's winning chance ${winChance}%`}
          >
            <span className="fill" style={{ height: `${winChance}%` }} />
            <b className={winChance >= 50 ? "hi" : "lo"}>{winChance}</b>
          </div>
          <Board
            position={after ? move.fen_after : move.fen_before}
            boardOrientation={orientation}
            arePiecesDraggable={false}
            customArrows={arrows}
            customArrowColor={USER_ARROW_COLOR}
            customSquareStyles={squareStyles}
            mateSquare={mateSq}
            badge={after && played ? { square: played[1], classification: move.classification } : null}
          />
        </div>
        <div className="controls">
          <Button
            variant="quiet"
            icon="first"
            aria-label="First move"
            onClick={() => goTo(0)}
            disabled={selected === 0 && !after}
          />
          <Button
            variant="quiet"
            icon="prev"
            aria-label="Previous move"
            onClick={stepPrevious}
            disabled={selected === 0 && !after}
          />
          <Button variant="quiet" icon="next" aria-label="Next move" onClick={stepNext} disabled={atEnd} />
          <Button variant="quiet" icon="last" aria-label="Last move" onClick={goToEnd} disabled={atEnd} />
          <span className="grow" />
          <Button variant="quiet" icon="alert" onClick={goToNextMistake}>
            Next mistake
          </Button>
          <Button
            variant="quiet"
            icon="flip"
            aria-label="Flip board"
            title="Flip board"
            onClick={() => setFlipped((value) => !value)}
          />
        </div>
        <p className="hint muted">Use the left and right arrow keys to step through moves.</p>
      </div>

      <div className="graph-col panel">
        <h2>Winning chances</h2>
        <WinProbChart data={winData} selected={selected} onSelect={goTo} />
      </div>

      <div className="side-col stack">
        <section className="panel lift" aria-live="polite">
          <div className="row between">
            <h2>
              {Math.ceil(move.ply / 2)}
              {move.color === "white" ? "." : "..."} {move.san}
            </h2>
            <span className="chip tone" style={{ "--tone": meta.color } as CSSProperties}>
              <MoveGlyph classification={move.classification} small />
              {meta.label}
            </span>
          </div>
          <p className="muted move-summary">
            {move.color === "white" ? "White" : "Black"} played this move. Accuracy {move.accuracy.toFixed(0)}
            %.
          </p>
          <ol className="best-list">
            {move.top_moves.slice(0, 3).map((topMove, i) => (
              <li key={i}>
                <span className="swatch" style={{ background: ARROW_COLORS[i] }} />
                <span className="muted line-label">{LINE_LABELS[i]}</span>
                <b>{topMove}</b>
              </li>
            ))}
            {!move.top_moves.length && <li className="muted">No engine suggestions for this move.</li>}
          </ol>
        </section>
        <section className="panel">
          <h2>Moves</h2>
          <div className="scoresheet" ref={listRef}>
            {rows.map((row) => (
              <div className="sheet-row" key={row.no}>
                <span className="no">{row.no}</span>
                {renderCell(row.white)}
                {renderCell(row.black)}
              </div>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
}
