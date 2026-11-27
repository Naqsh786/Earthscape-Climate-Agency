/* src/components/dashboard/StatCard.jsx — KPI metric card with icon, value, and subtitle.
 *
 * Uses the shared Icon component (no emoji) and CSS design tokens for colors,
 * spacing, border radius, and shadows. No hardcoded hex values.
 */

import { Icon } from "../ui/Icon";

const ICON_BY_TYPE = {
  temp: "thermometer-icon",
  rain: "droplet-icon",
  co2: "co2-icon",
  alert: "alert-icon",
};

export function StatCard({ type, label, value, sub, className = "" }) {
  const iconName = ICON_BY_TYPE[type] || "circle-icon";

  return (
    <div
      className={`stat-card ${type}-card ${className}`}
      role="region"
      aria-label={label}
    >
      <div className="stat-icon" aria-hidden="true">
        <Icon name={iconName} size={20} />
      </div>
      <div className="stat-content">
        <span className="stat-label">{label}</span>
        <span className="stat-value count-up">{value}</span>
        {sub && <span className="stat-sub">{sub}</span>}
      </div>
    </div>
  );
}
