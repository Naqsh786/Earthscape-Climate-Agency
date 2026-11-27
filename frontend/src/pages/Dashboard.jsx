/* src/pages/Dashboard.jsx — Route entry point for the dashboard.
 *
 * Thin wrapper that renders the presentational ClimateDashboard container.
 * Kept here so App.jsx can keep lazy-loading this route unchanged.
 */

import { ClimateDashboard } from "../components/dashboard/ClimateDashboard";

export default function Dashboard() {
  return <ClimateDashboard />;
}
