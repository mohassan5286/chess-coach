import { useMemo, type CSSProperties } from "react";
import PhaseBars from "@/components/ui/PhaseBars";
import ResultBar from "@/components/ui/ResultBar";
import { useAuth } from "@/features/auth/AuthProvider";
import { lowestPhase, phaseScores } from "@/lib/phases";
import NextUp from "./NextUp";
import ProgressPanel from "./ProgressPanel";
import RecentGames from "./RecentGames";
import Standing from "./Standing";
import "./dashboard.css";

const WIN_STYLE = { "--c": "var(--win)" } as CSSProperties;
const DRAW_STYLE = { "--c": "var(--draw)" } as CSSProperties;
const LOSS_STYLE = { "--c": "var(--loss)" } as CSSProperties;

export default function DashboardPage() {
  const { user } = useAuth();
  const scores = useMemo(() => phaseScores(user?.phases_accuracy), [user]);
  const lowest = useMemo(() => lowestPhase(scores), [scores]);

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Dashboard</h1>
        </div>
      </div>

      <div className="dash">
        {user ? (
          <>
            <Standing user={user} />
            <NextUp hasGames={user.total_games > 0} lowest={lowest} />
          </>
        ) : null}

        <ProgressPanel />

        {user ? (
          <div className="aside">
            <section className="panel" aria-label="Record">
              <h2>Record</h2>
              <ResultBar wins={user.wins} draws={user.draws} losses={user.losses} />
              <p className="legend">
                <span style={WIN_STYLE}>
                  <i />
                  Wins <b>{user.wins}</b>
                </span>
                <span style={DRAW_STYLE}>
                  <i />
                  Draws <b>{user.draws}</b>
                </span>
                <span style={LOSS_STYLE}>
                  <i />
                  Losses <b>{user.losses}</b>
                </span>
              </p>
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
        ) : null}

        <RecentGames />
      </div>
    </>
  );
}
