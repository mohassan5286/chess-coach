import { useEffect, useMemo, useRef, useState, type CSSProperties } from "react";
import { Chess, type Square } from "chess.js";
import type { Answerer, AnswerResult, Puzzle } from "@/api/types";
import Board from "@/components/chess/Board";
import Button from "@/components/ui/Button";
import Icon from "@/components/ui/Icon";
import { useSounds } from "@/hooks/useSounds";
import { mateSquare } from "@/lib/mate";
import { playMove, type Played } from "@/lib/moves";
import PromotionPicker from "./PromotionPicker";
import ReplayControls from "./ReplayControls";
import SolutionList from "./SolutionList";
import { MARK_COLORS, REPLY_DELAY_MS, prettyTag, type Promotion, type Stage } from "./trainerConfig";
import { useSolutionReplay } from "./useSolutionReplay";
import { useSquareMarks } from "./useSquareMarks";
import "./train.css";

interface Props {
  puzzle: Puzzle;
  answer: Answerer;
  onNext: () => void;
}

type SquarePair = [string, string];

const HIGHLIGHT = { backgroundColor: "var(--hl-move)" };

function pipState(index: number, done: number, stage: Stage) {
  if (index < done - (stage === "failed" ? 1 : 0) || stage === "solved") return "done";
  if (stage === "failed" && index === done - 1) return "failed";
  return index === done ? "now" : "todo";
}

export default function Trainer({ puzzle, answer, onNext }: Props) {
  const game = useRef(new Chess(puzzle.fen));
  const replyTimer = useRef<ReturnType<typeof setTimeout>>();
  const mounted = useRef(true);
  const stageRef = useRef<Stage>("play");
  const movesRef = useRef<Played[]>([]);
  const playSound = useSounds();
  const { marks, hasMarks, cycleMark, clearMarks } = useSquareMarks();

  const [fen, setFen] = useState(puzzle.fen);
  const [moves, setMoves] = useState<Played[]>([]);
  const [playedHistory, setPlayedHistory] = useState<string[]>([]);
  const [stage, setStage] = useState<Stage>("play");
  const [result, setResult] = useState<AnswerResult | null>(null);
  const [lastMove, setLastMove] = useState<SquarePair | null>(null);
  const [picked, setPicked] = useState<Square | null>(null);
  const [promotion, setPromotion] = useState<SquarePair | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    mounted.current = true;
    return () => {
      mounted.current = false;
      clearTimeout(replyTimer.current);
    };
  }, []);

  const changeStage = (next: Stage) => {
    stageRef.current = next;
    setStage(next);
  };

  const finished = stage === "solved" || stage === "failed";
  const solutionLine = result?.solution?.length ? result.solution : playedHistory;
  const replay = useSolutionReplay(puzzle.fen, solutionLine, finished, playSound);
  const { steps, step } = replay;
  const interactive = stage === "play" && step === null;
  const tags = useMemo(() => (finished ? (result?.tags ?? []).map(prettyTag) : []), [finished, result]);

  const rollback = (previousLast: SquarePair | null, message: string) => {
    game.current.undo();
    movesRef.current = movesRef.current.slice(0, -1);
    setMoves(movesRef.current);
    setFen(game.current.fen());
    setLastMove(previousLast);
    setError(message);
    changeStage("play");
  };

  const applyServerReply = (response: AnswerResult, previousLast: SquarePair | null) => {
    const chess = game.current;
    setResult(response);

    if (response.result !== "continue") {
      setPlayedHistory(chess.history());
      changeStage(response.result);
      return;
    }
    if (!response.reply) {
      changeStage("play");
      return;
    }

    replyTimer.current = setTimeout(() => {
      if (!mounted.current) return;
      const reply = playMove(chess, response.reply!);
      if (!reply) {
        rollback(previousLast, "Unexpected reply from the server. Try your move again.");
        return;
      }
      playSound(reply.san);
      setFen(chess.fen());
      setLastMove([reply.from, reply.to]);
      changeStage("play");
    }, REPLY_DELAY_MS);
  };

  const commit = (from: string, to: string, promoteTo?: Promotion) => {
    const chess = game.current;
    const move = playMove(chess, { from, to, promotion: promoteTo });
    if (!move) return false;

    playSound(move.san);
    const previousLast = lastMove;
    const nextMoves = [
      ...movesRef.current,
      { from: move.from, to: move.to, promotion: move.promotion, san: move.san },
    ];
    movesRef.current = nextMoves;
    setMoves(nextMoves);
    setFen(chess.fen());
    setLastMove([move.from, move.to]);
    setPicked(null);
    setPromotion(null);
    clearMarks();
    setError("");
    changeStage("busy");

    answer(
      puzzle.puzzle_id,
      nextMoves.map((m) => m.san),
    )
      .then((response) => {
        if (mounted.current) applyServerReply(response, previousLast);
      })
      .catch(() => {
        if (mounted.current)
          rollback(previousLast, "Could not check your move. Try again, or load the next puzzle.");
      });
    return true;
  };

  const attempt = (from: string, to: string): "ok" | "promo" | "illegal" => {
    const chess = game.current;
    if (stageRef.current !== "play" || step !== null || chess.turn() !== puzzle.color[0]) return "illegal";
    const legal = chess.moves({ square: from as Square, verbose: true }).filter((m) => m.to === to);
    if (!legal.length) return "illegal";
    if (legal[0].promotion) {
      setPromotion([from, to]);
      setPicked(null);
      return "promo";
    }
    return commit(from, to) ? "ok" : "illegal";
  };

  const onPieceDrop = (from: string, to: string) => attempt(from, to) === "ok";

  const onSquareClick = (square: Square) => {
    if (hasMarks) clearMarks();
    if (!interactive || promotion) return;
    if (picked === square) {
      setPicked(null);
      return;
    }
    if (picked && attempt(picked, square) !== "illegal") return;
    const piece = game.current.get(square);
    setPicked(piece && piece.color === game.current.turn() ? square : null);
  };

  const boardFen = step === null ? fen : step === 0 ? puzzle.fen : steps[step - 1].fen;
  const mateSq = useMemo(() => mateSquare(boardFen), [boardFen]);

  const [highlightFrom, highlightTo]: (string | undefined)[] =
    step === null ? (lastMove ?? []) : step > 0 ? [steps[step - 1].from, steps[step - 1].to] : [];

  const squareStyles = useMemo(() => {
    const styles: Record<string, CSSProperties> = {};
    const apply = (square: string, patch: CSSProperties) => {
      styles[square] = { ...styles[square], ...patch };
    };
    [highlightFrom, highlightTo].forEach((square) => {
      if (square) apply(square, HIGHLIGHT);
    });
    if (picked && interactive) {
      apply(picked, HIGHLIGHT);
      game.current.moves({ square: picked, verbose: true }).forEach((m) => {
        apply(m.to, { backgroundImage: "radial-gradient(circle, var(--hl-hint) 22%, transparent 24%)" });
      });
    }
    Object.entries(marks).forEach(([square, colorIndex]) =>
      apply(square, { backgroundColor: MARK_COLORS[colorIndex] }),
    );
    return styles;
  }, [highlightFrom, highlightTo, picked, interactive, fen, marks]);

  const done = moves.length;
  const focusTag = puzzle.focus_tag ?? puzzle.focus;

  return (
    <div className="train">
      <Board
        position={boardFen}
        onPieceDrop={onPieceDrop}
        onSquareClick={onSquareClick}
        onSquareRightClick={cycleMark}
        boardOrientation={puzzle.color}
        arePiecesDraggable={interactive}
        customSquareStyles={squareStyles}
        mateSquare={mateSq}
      />
      <section className="panel lift stack">
        <div>
          <h2 className="row row-tight">
            <span className={`dot ${puzzle.color}`} />
            Find the best move as {puzzle.color}
          </h2>
          <p className="muted train-progress">
            Move {Math.min(done + (stage === "play" ? 1 : 0), puzzle.moves_to_solve)} of{" "}
            {puzzle.moves_to_solve}
          </p>
        </div>

        <ol className="pips" aria-hidden="true">
          {Array.from({ length: puzzle.moves_to_solve }, (_, i) => (
            <li key={i} data-state={pipState(i, done, stage)} />
          ))}
        </ol>

        <div className="row">
          <span className="chip">Rating {puzzle.rating}</span>
          {focusTag && focusTag !== "any" ? (
            <span className="chip">{focusTag.replace(/_/g, " ")}</span>
          ) : null}
          {tags.map((tag) => (
            <span className="chip" key={tag}>
              {tag}
            </span>
          ))}
        </div>

        {promotion ? (
          <PromotionPicker
            color={puzzle.color}
            onPick={(piece) => commit(promotion[0], promotion[1], piece)}
            onCancel={() => setPromotion(null)}
          />
        ) : null}

        <div aria-live="polite" className="stack">
          {error ? <div className="notice bad">{error}</div> : null}
          {finished ? (
            <div className={`notice verdict ${stage === "solved" ? "good" : "bad"}`}>
              <Icon name={stage === "solved" ? "check" : "close"} size={18} />
              {stage === "solved" ? "Solved" : "Failed"}
            </div>
          ) : null}
        </div>

        {finished ? (
          <>
            <SolutionList moves={moves} steps={steps} failed={stage === "failed"} />
            {steps.length ? (
              <ReplayControls
                steps={steps}
                step={step}
                playing={replay.playing}
                onPlay={replay.play}
                onPause={replay.pause}
                onGoTo={replay.goTo}
              />
            ) : null}
          </>
        ) : null}

        <Button onClick={onNext}>
          Next puzzle
          <Icon name="next" size={18} />
        </Button>
      </section>
    </div>
  );
}
