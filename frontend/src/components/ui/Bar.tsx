interface Props {
  value: number;
  color?: string;
}

export default function Bar({ value, color = "var(--accent)" }: Props) {
  return (
    <div className="bar" role="presentation">
      <span style={{ width: `${Math.max(0, Math.min(100, value))}%`, background: color }} />
    </div>
  );
}
