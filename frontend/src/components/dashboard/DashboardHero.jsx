/* src/components/dashboard/DashboardHero.jsx — Dashboard hero section.
 *
 * Operate-mode hero: clear hierarchy, scanable metrics, primary action.
 * No decorative brand icon or oversized illustration — a compact capability
 * strip carries the visual weight instead.
 */

import { Icon } from "../ui/Icon";

const HIGHLIGHTS = [
  { icon: "thermometer-icon", label: "Live station telemetry" },
  { icon: "co2-icon", label: "CO₂ threshold monitoring" },
  { icon: "alert-icon", label: "ML anomaly detection" },
];

export function DashboardHero({ regionsCount, recordRange, onViewAllRegions }) {
  return (
    <section className="hero reveal reveal-delay-1">
      <div className="hero-content">
        <div className="hero-kicker">
          <span className="dot" aria-hidden="true"></span>
          Earth Observation Network
        </div>
        <h1>Climate Intelligence Dashboard</h1>
        <p className="lead">
          Real-time environmental telemetry, regional trend analysis, and atmospheric
          threshold monitoring across Pakistan&rsquo;s climate observatory network.
        </p>
        <ul className="hero-highlights">
          {HIGHLIGHTS.map(({ icon, label }) => (
            <li key={icon}>
              <Icon name={icon} size={16} />
              {label}
            </li>
          ))}
        </ul>
        <div className="hero-stats">
          <div className="hero-stat">
            <div className="value">{regionsCount || "—"}</div>
            <div className="label">Monitored Regions</div>
          </div>
          <div className="hero-stat">
            <div className="value">{recordRange}</div>
            <div className="label">Historical Record</div>
          </div>
          <div className="hero-stat">
            <div className="value">5s</div>
            <div className="label">Live Polling</div>
          </div>
        </div>
        <div className="hero-actions">
          <button
            className="btn-primary"
            onClick={onViewAllRegions}
            aria-label="View all monitored regions"
          >
            View All Regions
          </button>
        </div>
      </div>
    </section>
  );
}
