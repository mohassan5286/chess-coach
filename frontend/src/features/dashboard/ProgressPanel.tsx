import { useMemo, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { useProgress } from "@/api/queries";
import { ApiError } from "@/api/http";
import type { Color, ProgressMetric, ProgressPeriod } from "@/api/types";
import Button from "@/components/ui/Button";
import SegmentedControl from "@/components/ui/SegmentedControl";
import { Skeleton } from "@/components/ui/Skeleton";
import { prefersReducedMotion } from "@/lib/motion";
import ChartTooltip from "./ChartTooltip";
import {
  COLOR_OPTIONS,
  METRICS,
  METRIC_OPTIONS,
  PERIOD_OPTIONS,
  describeDetail,
  toNumber,
} from "./progressMetrics";

const AXIS = { tick: { fill: "var(--muted)", fontSize: 12 }, axisLine: false, tickLine: false } as const;
const LINE_DOMAIN: [string, string] = ["auto", "auto"];
const MARGIN = { top: 8, right: 8, left: -12, bottom: 0 };
const CHART_HEIGHT = 340;

export default function ProgressPanel() {
  const [metric, setMetric] = useState<ProgressMetric>("accuracy");
  const [period, setPeriod] = useState<ProgressPeriod>("month");
  const [color, setColor] = useState<Color | "both">("both");
  const config = METRICS[metric];
  const animate = !prefersReducedMotion();

  const { data, isLoading, error, refetch, isFetching } = useProgress({
    metric,
    period,
    color: color === "both" ? undefined : color,
  });

  const rows = useMemo(
    () =>
      (data?.points ?? []).map((point) => {
        const flat: Record<string, unknown> = { ...point, ...(point.phases_accuracy as object | undefined) };
        for (const series of config.series) flat[series.key] = toNumber(flat[series.key]);
        return flat;
      }),
    [data, config],
  );

  const hasValues = rows.some((row) => config.series.some((series) => row[series.key] != null));

  const failureReason =
    error instanceof ApiError
      ? `The server answered HTTP ${error.httpStatus}${
          describeDetail(error.body) ? `. Details: ${describeDetail(error.body)}` : ""
        }.`
      : error
        ? "The server could not be reached (network or CORS error)."
        : "";

  const renderBody = () => {
    if (isLoading) return <Skeleton h={CHART_HEIGHT} />;

    if (error) {
      return (
        <div className="notice bad progress-error" role="alert">
          <b>Could not load progress.</b> {failureReason}
          <div className="notice-actions">
            <Button variant="quiet" loading={isFetching} onClick={() => void refetch()}>
              Try again
            </Button>
          </div>
        </div>
      );
    }

    if (!rows.length) {
      return (
        <div className="empty progress-empty">
          <p>No games in this period.</p>
        </div>
      );
    }

    if (!hasValues) {
      return (
        <div className="notice" role="status">
          <b>
            The server returned {rows.length} points, but none contain the field
            {config.series.length > 1 ? "s" : ""} this chart reads
          </b>{" "}
          ({config.series.map((series) => series.key).join(", ")}). Fields received:{" "}
          {Object.keys(data?.points[0] ?? {}).join(", ") || "none"}.
        </div>
      );
    }

    const isLine = config.kind === "line";
    const isStack = config.kind === "stack";

    return (
      <div role="img" aria-label={`${config.label} over time`} className="chart-box">
        <ResponsiveContainer width="100%" height={CHART_HEIGHT}>
          {isLine ? (
            <LineChart data={rows} margin={MARGIN}>
              <CartesianGrid vertical={false} stroke="var(--line)" strokeDasharray="2 5" />
              <XAxis dataKey="period" {...AXIS} />
              <YAxis {...AXIS} domain={LINE_DOMAIN} />
              <Tooltip content={<ChartTooltip />} cursor={{ stroke: "var(--line)" }} />
              {config.series.length > 1 && <Legend iconType="plainline" />}
              {config.series.map((series) => (
                <Line
                  key={series.key}
                  dataKey={series.key}
                  name={series.label}
                  stroke={series.color}
                  strokeWidth={2.5}
                  connectNulls
                  dot={{ r: 3, strokeWidth: 0, fill: series.color }}
                  activeDot={{ r: 6, strokeWidth: 2, stroke: "var(--panel)" }}
                  isAnimationActive={animate}
                  animationDuration={900}
                />
              ))}
            </LineChart>
          ) : (
            <BarChart data={rows} margin={MARGIN}>
              <CartesianGrid vertical={false} stroke="var(--line)" strokeDasharray="2 5" />
              <XAxis dataKey="period" {...AXIS} />
              <YAxis {...AXIS} allowDecimals={false} />
              <Tooltip content={<ChartTooltip />} cursor={{ fill: "var(--sunk)", opacity: 0.6 }} />
              {config.series.length > 1 && <Legend iconType="square" />}
              {config.series.map((series) => (
                <Bar
                  key={series.key}
                  dataKey={series.key}
                  name={series.label}
                  fill={series.color}
                  stackId={isStack ? "a" : undefined}
                  radius={isStack ? 0 : [3, 3, 0, 0]}
                  isAnimationActive={animate}
                />
              ))}
            </BarChart>
          )}
        </ResponsiveContainer>
      </div>
    );
  };

  return (
    <section className="panel progress" aria-label="Progress">
      <h2>Progress</h2>
      <div className="chart-head">
        <SegmentedControl
          kind="tabs"
          label="Metric"
          value={metric}
          options={METRIC_OPTIONS}
          onChange={setMetric}
        />
        <div className="row">
          <SegmentedControl label="Period" value={period} options={PERIOD_OPTIONS} onChange={setPeriod} />
          <SegmentedControl label="Playing as" value={color} options={COLOR_OPTIONS} onChange={setColor} />
        </div>
      </div>
      {renderBody()}
    </section>
  );
}
