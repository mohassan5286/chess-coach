import { useMemo, type CSSProperties } from "react";
import type { Color, ReviewSummary } from "@/api/types";
import Bar from "@/components/ui/Bar";
import MoveGlyph from "@/components/chess/MoveGlyph";
import { CLASS_ORDER, classMeta } from "@/lib/classification";
import { capitalize } from "@/lib/format";
import "./report.css";

interface Props {
  summary: ReviewSummary;
  mine?: Color;
}

const SIDES: Color[] = ["white", "black"];

export default function ReportTab({ summary, mine }: Props) {
  const phases = Object.entries(summary.phases);
  const counts = summary.move_classification_counts;

  const { classes, max } = useMemo(() => {
    let max = 1;
    const classes = CLASS_ORDER.filter((classification) => {
      const white = counts.white?.[classification] ?? 0;
      const black = counts.black?.[classification] ?? 0;
      max = Math.max(max, white, black);
      return white > 0 || black > 0;
    });
    return { classes, max };
  }, [counts]);

  return (
    <div className="stack stack-loose">
      <div className="versus">
        {SIDES.map((side) => (
          <section className="panel lift player" key={side} aria-label={capitalize(side)}>
            <div className="row between">
              <h2 className="row row-tight">
                <span className={`dot ${side}`} />
                {capitalize(side)}
              </h2>
              {mine === side && <span className="chip">You</span>}
            </div>
            <dl className="figures">
              <div>
                <dt>Accuracy</dt>
                <dd>{summary.game_accuracy[side]?.toFixed(1)}%</dd>
              </div>
              <div>
                <dt>Estimated Elo</dt>
                <dd>{Math.round(summary.estimated_elo[side])}</dd>
              </div>
            </dl>
          </section>
        ))}
      </div>

      <div className="report-grid">
        <section className="panel">
          <h2>Move types</h2>
          <ul className="butterfly">
            <li className="head" aria-hidden="true">
              <span>White</span>
              <span />
              <span>Black</span>
            </li>
            {classes.map((classification) => {
              const meta = classMeta(classification);
              const white = counts.white?.[classification] ?? 0;
              const black = counts.black?.[classification] ?? 0;
              return (
                <li key={classification} style={{ "--c": meta.color } as CSSProperties}>
                  <span className="side left">
                    <b>{white}</b>
                    {white > 0 && <i style={{ width: `${(white / max) * 100}%` }} />}
                  </span>
                  <span className="kind">
                    <MoveGlyph classification={classification} small />
                    {meta.label}
                  </span>
                  <span className="side">
                    {black > 0 && <i style={{ width: `${(black / max) * 100}%` }} />}
                    <b>{black}</b>
                  </span>
                </li>
              );
            })}
          </ul>
        </section>

        <section className="panel">
          <h2>Accuracy by phase</h2>
          <div className="phases">
            {phases.map(([phase, sides]) => (
              <div key={phase}>
                <h3 className="capitalize">{phase}</h3>
                {SIDES.map((side) => {
                  const accuracy = sides[side]?.accuracy;
                  return (
                    <div className="phase-row" key={side}>
                      <span className={`dot ${side}`} title={capitalize(side)} />
                      <span className="sr-only">{capitalize(side)}</span>
                      {accuracy != null ? (
                        <>
                          <Bar value={accuracy} color={side === "white" ? "var(--s1)" : "var(--s2)"} />
                          <b>{accuracy.toFixed(1)}%</b>
                        </>
                      ) : (
                        <span className="muted">Not reached</span>
                      )}
                    </div>
                  );
                })}
              </div>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
}
