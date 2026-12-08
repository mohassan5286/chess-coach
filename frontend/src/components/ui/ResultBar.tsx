import type { CSSProperties } from "react";

interface Props {
  wins: number;
  draws: number;
  losses: number;
}

export default function ResultBar({ wins, draws, losses }: Props) {
  const parts = [
    { count: wins, color: "var(--win)" },
    { count: draws, color: "var(--draw)" },
    { count: losses, color: "var(--loss)" },
  ].filter((part) => part.count > 0);

  if (!parts.length) {
    return <div className="resultbar none" role="img" aria-label="No results yet" />;
  }

  return (
    <div className="resultbar" role="img" aria-label={`${wins} wins, ${draws} draws, ${losses} losses`}>
      {parts.map((part) => (
        <span key={part.color} style={{ flexGrow: part.count, "--c": part.color } as CSSProperties} />
      ))}
    </div>
  );
}
