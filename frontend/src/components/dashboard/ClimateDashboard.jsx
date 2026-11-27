/* src/components/dashboard/ClimateDashboard.jsx — Dashboard container.
 *
 * Owns all data fetching (regions, stats, aggregates, alerts, live polling) and
 * passes data down to presentational sub-components. Keeps the page lean and
 * each component focused on a single responsibility (Operate mode).
 */

import { useState, useEffect, useMemo, useCallback } from "react";
import api from "../../api/axios";

import { DashboardHero } from "./DashboardHero";
import { StatCard } from "./StatCard";
import { MetricLineChart } from "./MetricLineChart";
import { RegionalComparisonChart } from "./RegionalComparisonChart";
import { StationsMap } from "./StationsMap";
import { LiveTelemetryFeed } from "./LiveTelemetryFeed";

const POLL_INTERVAL_MS = 5000;

const fmt = (value, digits = 1) =>
  typeof value === "number" && Number.isFinite(value) ? value.toFixed(digits) : "—";

export function ClimateDashboard() {
  const [regions, setRegions] = useState([]);
  const [selectedRegion, setSelectedRegion] = useState("");

  const [stats, setStats] = useState(null);
  const [aggregates, setAggregates] = useState([]);
  const [liveReadings, setLiveReadings] = useState([]);
  const [activeAlerts, setActiveAlerts] = useState(0);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [lastPolled, setLastPolled] = useState(null);

  // Region list for the filter
  useEffect(() => {
    let active = true;
    api
      .get("/api/climate/regions")
      .then((res) => {
        if (active) setRegions(res.data.regions || []);
      })
      .catch(() => {
        if (active) setError("Could not load the region list.");
      });
    return () => {
      active = false;
    };
  }, []);

  // Summary stats, monthly aggregates and active alert count
  useEffect(() => {
    let active = true;
    const params = selectedRegion ? { region: selectedRegion } : {};

    Promise.all([
      api.get("/api/climate/stats", { params }),
      api.get("/api/climate/aggregates", { params }),
      api.get("/api/alerts/", { params: { status: "ACTIVE", limit: 1 } }),
    ])
      .then(([statsRes, aggRes, alertsRes]) => {
        if (!active) return;
        setStats(statsRes.data.stats || null);
        setAggregates(aggRes.data.aggregates || []);
        setActiveAlerts(alertsRes.data.total || 0);
      })
      .catch((err) => {
        if (!active) return;
        setError(
          err.response?.data?.error || "Could not load climate data from the API."
        );
        setStats(null);
        setAggregates([]);
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [selectedRegion]);

  // Live telemetry, refreshed on an interval
  const loadLive = useCallback(
    () =>
      api
        .get("/api/climate/live")
        .then((res) => {
          setLiveReadings(res.data.live || []);
          setLastPolled(new Date());
        })
        .catch(() => {
          // Keep the previous readings on screen if a single poll fails
        }),
    []
  );

  useEffect(() => {
    loadLive();
    const timer = setInterval(loadLive, POLL_INTERVAL_MS);
    return () => clearInterval(timer);
  }, [loadLive]);

  const monthlyChartData = useMemo(() => {
    const monthMap = {};
    aggregates.forEach((item) => {
      if (!monthMap[item.year_month]) {
        monthMap[item.year_month] = {
          month: item.year_month,
          tempSum: 0,
          rainSum: 0,
          co2Sum: 0,
          count: 0,
        };
      }
      monthMap[item.year_month].tempSum += item.avg_temp || 0;
      monthMap[item.year_month].rainSum += item.total_rain || 0;
      monthMap[item.year_month].co2Sum += item.avg_co2 || 0;
      monthMap[item.year_month].count += 1;
    });
    return Object.values(monthMap)
      .sort((a, b) => a.month.localeCompare(b.month))
      .map((m) => ({
        month: m.month,
        avg_temp: parseFloat((m.tempSum / m.count).toFixed(2)),
        total_rain: parseFloat((m.rainSum / m.count).toFixed(2)),
        avg_co2: parseFloat((m.co2Sum / m.count).toFixed(2)),
      }));
  }, [aggregates]);

  const regionalComparisonData = useMemo(() => {
    const regionMap = {};
    aggregates.forEach((item) => {
      const reg = item.region;
      if (!regionMap[reg]) {
        regionMap[reg] = { region: reg, tempSum: 0, rainSum: 0, count: 0 };
      }
      regionMap[reg].tempSum += item.avg_temp || 0;
      regionMap[reg].rainSum += item.total_rain || 0;
      regionMap[reg].count += 1;
    });
    return Object.values(regionMap).map((r) => ({
      region: r.region,
      avg_temp: parseFloat((r.tempSum / r.count).toFixed(2)),
      avg_rain: parseFloat((r.rainSum / r.count).toFixed(2)),
    }));
  }, [aggregates]);

  const handleRegionChange = (value) => {
    setLoading(true);
    setError("");
    setSelectedRegion(value);
  };

  const latestByRegion = useMemo(() => {
    const map = {};
    liveReadings.forEach((r) => {
      if (!map[r.region]) {
        map[r.region] = {
          temp: r.temperature,
          rain: r.rainfall,
          co2: r.co2,
          source: "Live Telemetry",
          time: r.timestamp ? new Date(r.timestamp).toLocaleTimeString() : "Recent",
        };
      }
    });
    aggregates.forEach((a) => {
      if (!map[a.region]) {
        map[a.region] = {
          temp: a.avg_temp,
          rain: a.total_rain,
          co2: a.avg_co2,
          source: "Historical Aggregate",
          time: a.year_month,
        };
      }
    });
    return map;
  }, [liveReadings, aggregates]);

  const recordRange = useMemo(() => {
    const years = aggregates
      .map((a) => Number(String(a.year_month).slice(0, 4)))
      .filter(Boolean);
    if (!years.length) return "—";
    const first = Math.min(...years);
    const last = Math.max(...years);
    return first === last
      ? `${first}`
      : `${String(first).slice(2)}–${String(last).slice(2)}`;
  }, [aggregates]);

  const live = liveReadings.slice(0, 10);

  const regionSubtitle = selectedRegion
    ? `${selectedRegion} historical monthly progression`
    : "All Regions historical monthly progression";

  return (
    <div className="dashboard-page reveal reveal-delay-1">
      {error && <div className="error-alert">{error}</div>}

      <DashboardHero
        regionsCount={regions.length}
        recordRange={recordRange}
        onViewAllRegions={() => handleRegionChange("")}
      />

      <div className="page-header reveal reveal-delay-2">
        <div>
          <h2>Regional Overview</h2>
          <p className="page-subtitle">
            Overview of environmental telemetry, regional trends, and atmospheric
            thresholds
          </p>
        </div>
        <div className="filter-bar">
          <div className="filter-item">
            <label htmlFor="region-filter">Region:</label>
            <select
              id="region-filter"
              value={selectedRegion}
              onChange={(e) => handleRegionChange(e.target.value)}
            >
              <option value="">All Regions</option>
              {regions.map((reg) => (
                <option key={reg} value={reg}>{reg}</option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {/* KPI Metric Summary Cards */}
      <div className="stats-grid">
        <StatCard
          type="temp"
          label="Average Temperature"
          value={fmt(stats?.avg_temperature)}
          sub={`Max: ${fmt(stats?.max_temperature)} °C · Min: ${fmt(stats?.min_temperature)} °C`}
        />
        <StatCard
          type="rain"
          label="Average Daily Rainfall"
          value={fmt(stats?.avg_rainfall)}
          sub={`Peak recorded deluge: ${fmt(stats?.max_rainfall)} mm`}
        />
        <StatCard
          type="co2"
          label="Atmospheric CO2 Level"
          value={fmt(stats?.avg_co2)}
          sub={`Ceiling peak: ${fmt(stats?.max_co2)} ppm`}
        />
        <StatCard
          type="alert"
          label="Active Anomaly Alerts"
          value={activeAlerts}
          sub="Exceeding baseline thresholds"
        />
      </div>

      {/* Charts Row */}
      <div className="charts-grid">
        <MetricLineChart
          title="Monthly Temperature Trends (°C)"
          subtitle={regionSubtitle}
          data={monthlyChartData}
          dataKey="avg_temp"
          name="Average Temperature (°C)"
          unit="°C"
          colorToken="var(--color-danger)"
        />
        <MetricLineChart
          title="Monthly Cumulative Rainfall (mm)"
          subtitle="Monsoon peaks and dry spell cycles"
          data={monthlyChartData}
          dataKey="total_rain"
          name="Total Rainfall (mm)"
          unit="mm"
          colorToken="var(--color-cyan)"
        />
      </div>

      {/* Regional Comparison Bar Chart */}
      <RegionalComparisonChart data={regionalComparisonData} />

      {/* Map & Live Sensor Panel Grid */}
      <div className="dashboard-split-grid">
        <StationsMap latestByRegion={latestByRegion} />
        <LiveTelemetryFeed live={live} loading={loading} lastPolled={lastPolled} />
      </div>
    </div>
  );
}
