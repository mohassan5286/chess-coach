import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/api/client";
import { ApiError } from "@/api/http";
import { historyQueryOptions } from "@/api/queries";
import type { Color, GameReview } from "@/api/types";
import Button from "@/components/ui/Button";
import SegmentedControl from "@/components/ui/SegmentedControl";
import { paths } from "@/lib/paths";
import "./newReview.css";

const SIDES = [
  { value: "white" as const, label: "White" },
  { value: "black" as const, label: "Black" },
];

const STEPS = [
  "Export your game as PGN from Lichess or Chess.com and paste it here.",
  "Choose the side you played, so the report is about your moves.",
  "Open the report and the move-by-move analysis, then train on your mistakes.",
];

const PGN_PLACEHOLDER = '[Event "Casual game"]\n\n1. e4 e5 2. Nf3 Nc6 ...';

const isSameGame = (a: GameReview, b: GameReview) =>
  a.moves.length === b.moves.length &&
  a.moves[0]?.fen_before === b.moves[0]?.fen_before &&
  a.moves[a.moves.length - 1]?.fen_after === b.moves[b.moves.length - 1]?.fen_after;

function errorMessage(error: unknown) {
  if (!(error instanceof ApiError)) return "Could not reach the server. Try again.";
  if (error.httpStatus === 422)
    return "That doesn't look like a valid PGN. Paste the full game, including the moves.";
  return error.message;
}

export default function NewReviewPage() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [pgn, setPgn] = useState("");
  const [color, setColor] = useState<Color>("white");

  const review = useMutation({
    mutationFn: () => api.review(pgn.trim(), color),
    onSuccess: async ({ review: created }) => {
      await queryClient.invalidateQueries();
      const history = await queryClient.fetchQuery(historyQueryOptions());
      const index = history.games.findIndex((game) => isSameGame(game.review, created));
      navigate(index >= 0 ? paths.review(index) : paths.history);
    },
  });

  const busy = review.isPending;

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Game Review</h1>
        </div>
      </div>

      <div className="analyze">
        <form
          className="panel lift stack"
          onSubmit={(event) => {
            event.preventDefault();
            if (pgn.trim() && !busy) review.mutate();
          }}
        >
          <label className="field">
            <span>Game PGN</span>
            <textarea
              value={pgn}
              onChange={(event) => setPgn(event.target.value)}
              placeholder={PGN_PLACEHOLDER}
              spellCheck={false}
              disabled={busy}
            />
          </label>

          <div className="field">
            <span>I played</span>
            <SegmentedControl label="Side you played" value={color} options={SIDES} onChange={setColor} />
          </div>

          {review.isError ? (
            <div className="error" role="alert">
              {errorMessage(review.error)}
            </div>
          ) : null}
          {busy ? (
            <p className="muted" role="status">
              Analysing your game. This can take a while, so keep this page open.
            </p>
          ) : null}

          <Button type="submit" loading={busy} disabled={!pgn.trim()}>
            Review game
          </Button>
        </form>

        <section className="panel stack">
          <h2>How it works</h2>
          <ol className="stack steps">
            {STEPS.map((step) => (
              <li key={step} className="muted">
                {step}
              </li>
            ))}
          </ol>
        </section>
      </div>
    </>
  );
}
