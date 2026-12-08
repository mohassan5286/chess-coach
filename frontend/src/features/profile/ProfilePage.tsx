import { useMemo, type CSSProperties } from "react";
import Button from "@/components/ui/Button";
import PhaseBars from "@/components/ui/PhaseBars";
import ResultBar from "@/components/ui/ResultBar";
import { formatPercent, splitOpening } from "@/lib/format";
import { winRate } from "@/lib/game";
import { lowestPhase, phaseScores } from "@/lib/phases";
import { useAuth } from "@/features/auth/AuthProvider";
import "./profile.css";

export default function ProfilePage() {
  const { user, logout } = useAuth();
  const scores = useMemo(() => phaseScores(user?.phases_accuracy), [user]);
  const lowest = useMemo(() => lowestPhase(scores), [scores]);

  if (!user) return null;

  const { wins, draws, losses, total_games: totalGames } = user;
  const opening = splitOpening(user.top_opening);

  const tally = [
    { label: "Games", value: totalGames, color: "var(--muted)" },
    { label: "Wins", value: wins, color: "var(--win)" },
    { label: "Draws", value: draws, color: "var(--draw)" },
    { label: "Losses", value: losses, color: "var(--loss)" },
  ];

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Profile</h1>
        </div>
        <Button variant="quiet" icon="logout" onClick={logout}>
          Log out
        </Button>
      </div>

      <div className="profile-grid">
        <section className="panel lift identity" aria-label="Rating">
          <span className="avatar xl" aria-hidden="true">
            {user.username.slice(0, 2).toUpperCase()}
          </span>
          <div className="identity-text">
            <h2>{user.username}</h2>
            {user.top_opening ? (
              <div className="opening">
                <span className="opening-label">Most played opening</span>
                <strong className="opening-name">{opening.name}</strong>
                {opening.variation ? (
                  <span className="opening-variation muted">{opening.variation}</span>
                ) : null}
              </div>
            ) : null}
          </div>
          <dl className="figures">
            <div>
              <dt>Est. Elo</dt>
              <dd>{user.estimated_elo ?? "-"}</dd>
            </div>
            <div>
              <dt>Accuracy</dt>
              <dd>{formatPercent(user.accuracy)}</dd>
            </div>
          </dl>
        </section>

        <div className="stack stack-loose">
          <section className="panel" aria-label="Record">
            <h2>Record</h2>
            <ResultBar wins={wins} draws={draws} losses={losses} />
            <dl className="tally">
              {tally.map((item) => (
                <div key={item.label} style={{ "--c": item.color } as CSSProperties}>
                  <dt>
                    <i />
                    {item.label}
                  </dt>
                  <dd>{item.value}</dd>
                </div>
              ))}
              <div>
                <dt>Win rate</dt>
                <dd>{formatPercent(winRate(wins, totalGames))}</dd>
              </div>
            </dl>
          </section>

          <section className="panel phase-panel" aria-label="Accuracy by phase">
            <h2>Accuracy by phase</h2>
            {scores.length ? (
              <PhaseBars scores={scores} lowest={lowest?.phase ?? null} />
            ) : (
              <p className="muted">Phase accuracy appears after your first reviewed game.</p>
            )}
          </section>
        </div>
      </div>
    </>
  );
}
