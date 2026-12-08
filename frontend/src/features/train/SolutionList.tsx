import { useMemo } from "react";
import Icon from "@/components/ui/Icon";
import type { Played, Step } from "@/lib/moves";

interface Props {
  moves: Played[];
  steps: Step[];
  failed: boolean;
}

export default function SolutionList({ moves, steps, failed }: Props) {
  const rows = useMemo(() => {
    const count = Math.max(moves.length, Math.ceil(steps.length / 2));
    return Array.from({ length: count }, (_, i) => {
      const yours = moves[i];
      const status = !yours ? "missing" : failed && i === moves.length - 1 ? "wrong" : "correct";
      return { n: i + 1, yours, expected: steps[i * 2], reply: steps[i * 2 + 1], status };
    });
  }, [moves, steps, failed]);

  return (
    <ol className="solution">
      {rows.map((row) => {
        const wrong = row.status === "wrong";
        return (
          <li key={row.n}>
            <span className="muted">{row.n}</span>
            {row.yours ? (
              <span
                className={`chip move ${wrong ? "bad" : "good"}`}
                title={wrong ? "Your move" : "Correct"}
                aria-label={`${wrong ? "Wrong" : "Correct"}: ${row.yours.san}`}
              >
                <Icon name={wrong ? "close" : "check"} size={12} />
                {row.yours.san}
              </span>
            ) : null}
            {row.status !== "correct" && row.expected ? (
              <span
                className={`chip move ${row.yours ? "best" : "todo"}`}
                title="Best move"
                aria-label={`Best: ${row.expected.san}`}
              >
                {row.yours ? <Icon name="next" size={12} /> : null}
                {row.expected.san}
              </span>
            ) : null}
            {row.reply ? (
              <span className="chip move reply" title="Opponent reply" aria-label={`Reply: ${row.reply.san}`}>
                {row.reply.san}
              </span>
            ) : null}
          </li>
        );
      })}
    </ol>
  );
}
