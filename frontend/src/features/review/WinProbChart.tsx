import { memo } from "react";
import { Area, AreaChart, ReferenceLine, ResponsiveContainer, XAxis, YAxis } from "recharts";

export interface WinPoint {
  i: number;
  w: number;
}

interface Props {
  data: WinPoint[];
  selected: number;
  onSelect: (index: number) => void;
}

const MARGIN = { top: 6, right: 4, left: 4, bottom: 0 };
const DOMAIN: [number, number] = [0, 100];

function WinProbChart({ data, selected, onSelect }: Props) {
  return (
    <div
      className="winchart"
      role="group"
      aria-label="Winning chances over the game. Click to jump to a move."
    >
      <ResponsiveContainer width="100%" height={96}>
        <AreaChart
          data={data}
          margin={MARGIN}
          onClick={(state) => {
            const index = state?.activeTooltipIndex;
            if (typeof index === "number") onSelect(index);
          }}
        >
          <XAxis dataKey="i" hide />
          <YAxis domain={DOMAIN} hide />
          <ReferenceLine y={50} stroke="var(--line)" />
          <Area
            dataKey="w"
            baseValue={50}
            type="monotone"
            stroke="var(--accent)"
            strokeWidth={2}
            fill="var(--accent)"
            fillOpacity={0.22}
            isAnimationActive={false}
          />
          <ReferenceLine x={selected} stroke="var(--text)" strokeWidth={2} />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}

export default memo(WinProbChart);
