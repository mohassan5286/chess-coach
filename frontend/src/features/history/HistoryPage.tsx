import { useDeferredValue, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { useHistory } from "@/api/queries";
import type { GameResult } from "@/api/types";
import MiniBoard from "@/components/chess/MiniBoard";
import EmptyState from "@/components/ui/EmptyState";
import SegmentedControl from "@/components/ui/SegmentedControl";
import { Skeleton } from "@/components/ui/Skeleton";
import { START_FEN } from "@/lib/fen";
import { formatDate } from "@/lib/format";
import { RESULT_UI, gameOutcome } from "@/lib/game";
import { paths } from "@/lib/paths";
import "./history.css";

type Filter = "all" | GameResult;

const EMPTY_COUNTS: Record<Filter, number> = { all: 0, won: 0, lost: 0, drew: 0, unknown: 0 };

export default function HistoryPage() {
  const [filter, setFilter] = useState<Filter>("all");
  const shownFilter = useDeferredValue(filter);
  const { data, isLoading, error } = useHistory();

  const { entries, counts } = useMemo(() => {
    const counts = { ...EMPTY_COUNTS };
    const entries = (data?.games ?? []).map((game, index) => {
      const { result, color } = gameOutcome(game);
      counts.all++;
      counts[result]++;
      return { game, index, result, color };
    });
    return { entries, counts };
  }, [data]);

  const games = useMemo(
    () => (shownFilter === "all" ? entries : entries.filter((entry) => entry.result === shownFilter)),
    [entries, shownFilter],
  );

  const options = [
    { value: "all" as const, label: "All", count: counts.all },
    { value: "won" as const, label: "Wins", count: counts.won },
    { value: "lost" as const, label: "Losses", count: counts.lost },
    { value: "drew" as const, label: "Draws", count: counts.drew },
    ...(counts.unknown ? [{ value: "unknown" as const, label: "Unknown", count: counts.unknown }] : []),
  ];

  const ready = !isLoading && !error;
  const hasGames = counts.all > 0;

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Game history</h1>
        </div>
        <div className="row">
          <SegmentedControl label="Filter by result" value={filter} options={options} onChange={setFilter} />
          <Link className="btn" to={paths.analyze}>
            Review a game
          </Link>
        </div>
      </div>

      {isLoading && (
        <div className="stack">
          <Skeleton h={112} />
          <Skeleton h={112} />
          <Skeleton h={112} />
        </div>
      )}
      {error && (
        <div className="error" role="alert">
          Could not load your games.
        </div>
      )}
      {ready && hasGames && counts.unknown === counts.all && (
        <p className="muted history-note">Win, loss and color aren't available for these games yet.</p>
      )}
      {ready && !games.length && (
        <EmptyState
          title={hasGames ? "No games match this filter" : "No reviewed games yet"}
          action={
            hasGames ? undefined : (
              <Link className="btn" to={paths.analyze}>
                Review a game
              </Link>
            )
          }
        >
          {hasGames ? "Try another result." : "Review a game to see it appear here."}
        </EmptyState>
      )}

      <ul className="ledger">
        {games.map(({ game, index, result, color }) => {
          const { summary, moves } = game.review;
          const accuracy = color ? summary.game_accuracy[color] : undefined;
          const elo = color ? summary.estimated_elo[color] : undefined;
          const lastMove = moves[moves.length - 1];
          return (
            <li key={index}>
              <Link to={paths.review(index)} className="game" data-result={result}>
                <div className="game-board">
                  <MiniBoard
                    fen={lastMove?.fen_after ?? START_FEN}
                    flipped={color === "black"}
                    label={`Final position, ${summary.opening.name}`}
                  />
                </div>
                <div className="game-main">
                  <span className="badge">
                    <i aria-hidden="true">{RESULT_UI[result].symbol}</i>
                    {RESULT_UI[result].label}
                  </span>
                  <h2>{summary.opening.name}</h2>
                  <small className="muted">
                    {formatDate(game.created_at)}
                    {summary.opening.eco ? `, ECO ${summary.opening.eco}` : ""}
                  </small>
                </div>
                <dl className="game-stats">
                  <div>
                    <dt>Accuracy</dt>
                    <dd>{accuracy != null ? `${accuracy.toFixed(1)}%` : "-"}</dd>
                  </div>
                  <div>
                    <dt>Elo</dt>
                    <dd>{elo != null ? Math.round(elo) : "-"}</dd>
                  </div>
                  {color ? (
                    <div>
                      <dt>Played</dt>
                      <dd>
                        <span className="chip">
                          <span className={`dot ${color}`} />
                          {color}
                        </span>
                      </dd>
                    </div>
                  ) : null}
                </dl>
              </Link>
            </li>
          );
        })}
      </ul>
    </>
  );
}
