/* src/components/dashboard/RegionalComparisonChart.jsx — Regional climate bar chart.
 *
 * Token-driven colors; grouped bars for temperature and rainfall.
 */

import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from "recharts";

export function RegionalComparisonChart({ data }) {
  return (
    <div className="chart-card full-width">
      <h3>Regional Climate Comparison</h3>
      <p className="chart-subtitle">
        Comparative average temperature (&deg;C) and average rainfall (mm) across
        monitored provinces.
      </p>
      <div className="chart-wrapper">
        <ResponsiveContainer width="100%" height={280}>
          <BarChart data={data}>
            <defs>
              <linearGradient id="temp-gradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="var(--color-danger)" stopOpacity="0.55" />
                <stop offset="95%" stopColor="var(--color-danger)" stopOpacity="0" />
              </linearGradient>
              <linearGradient id="rain-gradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="var(--color-cyan)" stopOpacity="0.55" />
                <stop offset="95%" stopColor="var(--color-cyan)" stopOpacity="0" />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border-soft)" />
            <XAxis
              dataKey="region"
              tick={{ fontSize: 11 }}
              axisLine={{ stroke: "var(--color-border-soft)" }}
              tickLine={{ stroke: "var(--color-border-soft)" }}
            />
            <YAxis tick={{ fontSize: 11 }} axisLine={{ stroke: "var(--color-border-soft)" }} tickLine={{ stroke: "var(--color-border-soft)" }} />
            <Tooltip
              contentStyle={{
                background: "var(--color-surface-soft)",
                border: "1px solid var(--color-border)",
                color: "var(--color-text-primary)",
              }}
              itemStyle={{ color: "var(--color-text-secondary)" }}
              labelStyle={{ color: "var(--color-text-muted)", fontSize: 11 }}
            />
            <Legend wrapperStyle={{ outline: "none" }} iconSize={10} verticalAlign="top" align="right" />
            <Bar
              dataKey="avg_temp"
              name="Avg Temperature (°C)"
              fill="url(#temp-gradient)"
              radius={[4, 4, 0, 0]}
              stackId="a"
            />
            <Bar
              dataKey="avg_rain"
              name="Avg Rainfall (mm)"
              fill="url(#rain-gradient)"
              radius={[4, 4, 0, 0]}
              stackId="a"
            />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
