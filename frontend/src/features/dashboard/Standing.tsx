import type { Profile } from "@/api/types";
import { formatPercent } from "@/lib/format";
import { winRate } from "@/lib/game";

export default function Standing({ user }: { user: Profile }) {
  return (
    <section className="panel lift standing" aria-label="Your rating">
      <dl className="rating">
        <dt>Estimated Elo</dt>
        <dd>{user.estimated_elo ?? "-"}</dd>
      </dl>
      <dl className="facts">
        <div>
          <dt>Accuracy</dt>
          <dd>{formatPercent(user.accuracy)}</dd>
        </div>
        <div>
          <dt>Win rate</dt>
          <dd>{formatPercent(winRate(user.wins, user.total_games))}</dd>
        </div>
        <div>
          <dt>Games reviewed</dt>
          <dd>{user.total_games}</dd>
        </div>
      </dl>
      {user.top_opening ? <p className="muted">Most played opening: {user.top_opening}</p> : null}
    </section>
  );
}
