import { Link } from "react-router-dom";
import { preloadChunk } from "@/app/routeChunks";
import { capitalize } from "@/lib/format";
import { paths } from "@/lib/paths";
import type { PhaseScore } from "@/lib/phases";

interface Props {
  hasGames: boolean;
  lowest: PhaseScore | null;
}

const preloadTrain = () => preloadChunk("train");

export default function NextUp({ hasGames, lowest }: Props) {
  if (!hasGames) {
    return (
      <section className="panel nextup" aria-label="Next up">
        <div className="stack">
          <h2>Nothing to practice yet</h2>
          <p className="muted">Once you review a game, your weak spots and a training plan appear here.</p>
        </div>
      </section>
    );
  }

  return (
    <section className="panel nextup" aria-label="Next up">
      <div className="stack">
        <h2>{lowest ? `Work on your ${lowest.phase}` : "Train from your mistakes"}</h2>
        <p className="muted">
          {lowest
            ? `${capitalize(lowest.phase)} is your lowest phase at ${Math.round(lowest.value)}% accuracy. A few drills here is the quickest way to lift it.`
            : "Puzzles built from the positions where you went wrong in your reviewed games."}
        </p>
      </div>
      <Link
        className="btn wide"
        onPointerEnter={preloadTrain}
        onFocus={preloadTrain}
        to={lowest ? paths.trainPhase(lowest.phase) : paths.train}
      >
        {lowest ? `Drill ${lowest.phase} positions` : "Start training"}
      </Link>
    </section>
  );
}
