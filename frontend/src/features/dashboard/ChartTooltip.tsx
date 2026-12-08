import { formatValue } from "./progressMetrics";

interface Props {
  active?: boolean;
  label?: string;
  payload?: { name?: string; value?: unknown; color?: string }[];
}

export default function ChartTooltip({ active, label, payload }: Props) {
  if (!active || !payload?.length) return null;
  return (
    <div className="chart-tip">
      <b>{label}</b>
      {payload.map((item) => (
        <div key={item.name}>
          <i style={{ background: item.color }} />
          {item.name}
          <span>{formatValue(item.value)}</span>
        </div>
      ))}
    </div>
  );
}
