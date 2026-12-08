import { memo } from "react";
import type { PhaseScore } from "@/lib/phases";
import Bar from "./Bar";

interface Props {
  scores: PhaseScore[];
  lowest: string | null;
}

function PhaseBars({ scores, lowest }: Props) {
  return (
    <ul className="phase-list">
      {scores.map(({ phase, value }) => {
        const isLowest = phase === lowest;
        return (
          <li key={phase}>
            <div className="phase-head">
              <span className="phase-name">{phase}</span>
              {isLowest ? <span className="chip warn">Lowest</span> : null}
              <b>{Math.round(value)}%</b>
            </div>
            <Bar value={value} color={isLowest ? "var(--warn)" : "var(--accent)"} />
          </li>
        );
      })}
    </ul>
  );
}

export default memo(PhaseBars);
