import { useMemo } from "react";
import type { Profile } from "@/api/types";
import { splitOpening } from "@/lib/format";
import { lowestPhase, phaseScores } from "@/lib/phases";

interface Props {
  user: Profile | null;
  disabled: boolean;
  onAsk: (question: string) => void;
}

interface Fact {
  label: string;
  value: string;
}

const MAX_STARTERS = 4;

function buildStarters(phase?: string, opening?: string) {
  return [
    ...(phase ? [`Why is my ${phase} my weakest phase?`] : []),
    ...(opening ? [`How am I doing in the ${opening}?`] : []),
    "What mistakes do I repeat?",
    "What should I practice next?",
    "Which opening am I weakest in?",
  ].slice(0, MAX_STARTERS);
}

export default function CoachWelcome({ user, disabled, onAsk }: Props) {
  const phases = user?.phases_accuracy;
  const weakest = useMemo(() => lowestPhase(phaseScores(phases), 1), [phases]);
  const opening = splitOpening(user?.top_opening).name || undefined;
  const elo = user?.estimated_elo;

  const starters = useMemo(() => buildStarters(weakest?.phase, opening), [weakest, opening]);

  const facts = useMemo(
    () =>
      [
        weakest
          ? { label: "Weakest phase", value: `${weakest.phase} · ${Math.round(weakest.value)}%` }
          : null,
        opening ? { label: "Most played", value: opening } : null,
        elo != null ? { label: "Est. Elo", value: String(elo) } : null,
      ].filter((fact): fact is Fact => fact !== null),
    [weakest, opening, elo],
  );

  return (
    <div className="cb-welcome">
      <h2>Ask your Chess Coach</h2>
      <p className="muted">Ask about your games and get personalized chess advice.</p>

      {facts.length ? (
        <ul className="cb-facts" aria-label="Your current stats">
          {facts.map((fact) => (
            <li key={fact.label}>
              {fact.label} <b>{fact.value}</b>
            </li>
          ))}
        </ul>
      ) : null}

      <ul className="cb-suggest" aria-label="Suggested questions">
        {starters.map((question) => (
          <li key={question}>
            <button type="button" disabled={disabled} onClick={() => onAsk(question)}>
              {question}
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}
