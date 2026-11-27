/* src/components/dashboard/MetricLineChart.jsx — Reusable Recharts line chart.
 *
 * Colors come from CSS design tokens (--color-accent, --color-cyan, etc.) via
 * inline style fallbacks so the chart respects dark/light theme. No hardcoded hex.
 */

import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from "recharts";

export function MetricLineChart({
  title,
  subtitle,
  data,
  dataKey,
  name,
  unit,
  colorToken = "var(--color-accent)",
  height = 280,
}) {
  return (
    <div className="chart-card">
      <h3>{title}</h3>
      <p className="chart-subtitle">{subtitle}</p>
      <div className="chart-wrapper">
        <ResponsiveContainer width="100%" height={height}>
          <LineChart data={data}>
            <defs>
              <linearGradient id={`color-${dataKey}`} x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor={colorToken} stopOpacity={0.35} />
                <stop offset="95%" stopColor={colorToken} stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border-soft)" />
            <XAxis
              dataKey="month"
              tick={{ fontSize: 11 }}
              interval={Math.ceil(data.length / 8) || 0}
              axisLine={{ stroke: "var(--color-border-soft)" }}
              tickLine={{ stroke: "var(--color-border-soft)" }}
            />
            <YAxis
              domain={["auto", "auto"]}
              unit={unit}
              tick={{ fontSize: 11 }}
              axisLine={{ stroke: "var(--color-border-soft)" }}
              tickLine={{ stroke: "var(--color-border-soft)" }}
            />
            <Tooltip
              contentStyle={{
                background: "var(--color-surface-soft)",
                border: "1px solid var(--color-border)",
                color: "var(--color-text-primary)",
              }}
              itemStyle={{ color: "var(--color-text-secondary)" }}
              labelStyle={{ color: "var(--color-text-muted)", fontSize: 11 }}
            />
            <Legend
              wrapperStyle={{ outline: "none" }}
              iconSize={10}
              verticalAlign="top"
              align="right"
              formatter={(value) => value}
            />
            <Line
              type="monotone"
              dataKey={dataKey}
              name={name}
              stroke={colorToken}
              strokeWidth={2}
              dot={false}
              strokeOpacity={0.9}
              strokeDasharray="4 4"
            />
            <Line
              type="monotone"
              dataKey={dataKey}
              name={`${name} fill`}
              stroke="none"
              fill="url(#color-${dataKey})"
              opacity={0.12}
              dot={false}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
