import { memo, useMemo } from "react";
import { Link } from "react-router-dom";
import { useHistory } from "@/api/queries";
import type { GameHistoryItem } from "@/api/types";
import MiniBoard from "@/components/chess/MiniBoard";
import EmptyState from "@/components/ui/EmptyState";
import { Skeleton } from "@/components/ui/Skeleton";
import { START_FEN } from "@/lib/fen";
import { formatDate, formatPercent } from "@/lib/format";
import { RESULT_UI, gameOutcome } from "@/lib/game";
import { paths } from "@/lib/paths";

const RECENT_COUNT = 4;

const RecentTile = memo(function RecentTile({ game, index }: { game: GameHistoryItem; index: number }) {
  const { summary, moves } = game.review;
  const { result, color } = gameOutcome(game);
  const lastMove = moves[moves.length - 1];
  const detail = color
    ? `${formatPercent(summary.game_accuracy[color], 0)} accuracy`
    : `White ${formatPercent(summary.game_accuracy.white, 0)}, Black ${formatPercent(summary.game_accuracy.black, 0)}`;

  return (
    <Link to={paths.review(index)} className="tile" data-result={result}>
      <MiniBoard
        fen={lastMove?.fen_after ?? START_FEN}
        flipped={color === "black"}
        label={`Final position, ${summary.opening.name}`}
      />
      <div className="tile-body">
        {result !== "unknown" ? (
          <span className="badge">
            <i aria-hidden="true">{RESULT_UI[result].symbol}</i>
            {RESULT_UI[result].label}
          </span>
        ) : null}
        <h3>{summary.opening.name}</h3>
        <small className="muted">
          {formatDate(game.created_at)}, {detail}
        </small>
      </div>
    </Link>
  );
});

export default function RecentGames() {
  const { data, isLoading, error } = useHistory();

  const recent = useMemo(
    () =>
      (data?.games ?? [])
        .map((game, index) => ({ game, index, time: Date.parse(game.created_at) || 0 }))
        .sort((a, b) => b.time - a.time)
        .slice(0, RECENT_COUNT),
    [data],
  );

  return (
    <section aria-label="Recent games">
      <div className="recent-head">
        <h2>Recent games</h2>
        <Link to={paths.history}>View all games</Link>
      </div>
      {isLoading ? (
        <div className="tiles">
          {Array.from({ length: RECENT_COUNT }, (_, i) => (
            <Skeleton key={i} h={250} />
          ))}
        </div>
      ) : error ? (
        <p className="error" role="alert">
          Could not load your games.
        </p>
      ) : recent.length ? (
        <ul className="tiles">
          {recent.map(({ game, index }) => (
            <li key={index}>
              <RecentTile game={game} index={index} />
            </li>
          ))}
        </ul>
      ) : (
        <EmptyState title="No reviewed games yet">Review a game to see it here.</EmptyState>
      )}
    </section>
  );
}
