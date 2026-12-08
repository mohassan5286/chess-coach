import { useState } from "react";
import { useSearchParams } from "react-router-dom";
import { api } from "@/api/client";
import type { Phase, PracticeFocus } from "@/api/types";
import MiniBoard from "@/components/chess/MiniBoard";
import Button from "@/components/ui/Button";
import SegmentedControl from "@/components/ui/SegmentedControl";
import { START_FEN } from "@/lib/fen";
import Trainer from "./Trainer";
import { usePuzzleLoader, type Mode } from "./usePuzzleLoader";

const MODE_OPTIONS = [
  { value: "mistakes" as const, label: "From my mistakes" },
  { value: "practice" as const, label: "Themed drills" },
];

const FOCUS_OPTIONS = [
  { value: "any" as const, label: "Any theme" },
  { value: "tactics" as const, label: "Tactics" },
  { value: "mating" as const, label: "Checkmates" },
  { value: "calculation" as const, label: "Calculation" },
];

const PHASE_OPTIONS = [
  { value: "any" as const, label: "Any phase" },
  { value: "opening" as const, label: "Opening" },
  { value: "middlegame" as const, label: "Middlegame" },
  { value: "endgame" as const, label: "Endgame" },
];

const isPhase = (value: string | null): value is Phase =>
  PHASE_OPTIONS.some((option) => option.value === value && option.value !== "any");

export default function TrainPage() {
  const [params] = useSearchParams();
  const [mode, setMode] = useState<Mode>(() => (params.get("mode") === "practice" ? "practice" : "mistakes"));
  const [focus, setFocus] = useState<PracticeFocus>("any");
  const [phase, setPhase] = useState<Phase | "any">(() => {
    const value = params.get("phase");
    return isPhase(value) ? value : "any";
  });
  const { puzzle, message, loading, load, reset } = usePuzzleLoader(mode, focus, phase);

  const switchMode = (next: Mode) => {
    reset();
    setMode(next);
  };

  const filters =
    mode === "practice" ? (
      <>
        <div className="field">
          <span>Focus</span>
          <SegmentedControl label="Focus" value={focus} options={FOCUS_OPTIONS} onChange={setFocus} />
        </div>
        <div className="field">
          <span>Game phase</span>
          <SegmentedControl label="Game phase" value={phase} options={PHASE_OPTIONS} onChange={setPhase} />
        </div>
      </>
    ) : null;

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Train</h1>
        </div>
        <SegmentedControl
          kind="tabs"
          label="Training mode"
          value={mode}
          options={MODE_OPTIONS}
          onChange={switchMode}
        />
      </div>

      {puzzle ? (
        <>
          {filters ? <div className="panel setup">{filters}</div> : null}
          <div className={filters ? "trainer-spaced" : undefined}>
            <Trainer
              key={puzzle.puzzle_id}
              puzzle={puzzle}
              onNext={load}
              answer={mode === "mistakes" ? api.answerMistakePuzzle : api.answerPractice}
            />
          </div>
        </>
      ) : (
        <div className="train ready">
          <div className="board-frame">
            <MiniBoard fen={START_FEN} label="Chess board, ready for a puzzle" />
          </div>
          <section className="panel lift start-card stack">
            <h2>{mode === "mistakes" ? "Train from your mistakes" : "Pick a theme, then start"}</h2>
            <p className="muted">
              {mode === "mistakes"
                ? "Lichess puzzles based on the mistakes in your reviewed games. They help you spot similar positions and avoid repeating the same mistakes."
                : "Lichess puzzles that match your level. Choose the theme and phase you want to focus on."}
            </p>
            {filters}
            {message ? (
              <div className="notice" role="status">
                {message}
              </div>
            ) : null}
            <Button onClick={load} loading={loading}>
              Start puzzle
            </Button>
          </section>
        </div>
      )}
    </>
  );
}
