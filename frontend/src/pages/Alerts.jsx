import { useState, useEffect, useCallback } from "react";
import api from "../api/axios";
import { useAuth } from "../context/useAuth";

export default function Alerts() {
  const { isAdmin } = useAuth();

  const [regions, setRegions] = useState([]);
  const [selectedRegion, setSelectedRegion] = useState("");
  const [selectedSeverity, setSelectedSeverity] = useState("");
  const [selectedStatus, setSelectedStatus] = useState("");

  const [alerts, setAlerts] = useState([]);
  const [totalAlerts, setTotalAlerts] = useState(0);
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const pageSize = 15;

  const [settings, setSettings] = useState([]);
  const [editableSettings, setEditableSettings] = useState({});

  const [loading, setLoading] = useState(true);
  const [savingSettings, setSavingSettings] = useState(false);
  const [actionMsg, setActionMsg] = useState("");
  const [error, setError] = useState("");

  const fetchSettings = () =>
    api
      .get("/api/alerts/settings")
      .then((res) => {
        const list = res.data.settings || [];
        setSettings(list);
        const map = {};
        list.forEach((s) => {
          map[s.key] = s.value;
        });
        setEditableSettings(map);
      })
      .catch((err) => {
        setError(err.response?.data?.error || "Failed to load threshold settings.");
      });

  useEffect(() => {
    api
      .get("/api/climate/regions")
      .then((res) => setRegions(res.data.regions || []))
      .catch(() => setRegions([]));

    fetchSettings();
  }, []);

  // Fetch a page of alerts using the current filters
  const loadAlerts = useCallback(
    async (page = 1) => {
      setLoading(true);
      setError("");

      const params = { page, limit: pageSize };
      if (selectedRegion) params.region = selectedRegion;
      if (selectedSeverity) params.severity = selectedSeverity;
      if (selectedStatus) params.status = selectedStatus;

      try {
        const res = await api.get("/api/alerts/", { params });
        setAlerts(res.data.alerts || []);
        setTotalAlerts(res.data.total || 0);
        setCurrentPage(res.data.page || 1);
        setTotalPages(res.data.pages || 1);
      } catch (err) {
        setAlerts([]);
        setTotalAlerts(0);
        setCurrentPage(1);
        setTotalPages(1);
        setError(err.response?.data?.error || "Failed to load alerts.");
      } finally {
        setLoading(false);
      }
    },
    [selectedRegion, selectedSeverity, selectedStatus]
  );

  // Initial and filtered loads: state updates happen after the request resolves
  useEffect(() => {
    let active = true;

    const params = { page: 1, limit: pageSize };
    if (selectedRegion) params.region = selectedRegion;
    if (selectedSeverity) params.severity = selectedSeverity;
    if (selectedStatus) params.status = selectedStatus;

    api
      .get("/api/alerts/", { params })
      .then((res) => {
        if (!active) return;
        setAlerts(res.data.alerts || []);
        setTotalAlerts(res.data.total || 0);
        setCurrentPage(res.data.page || 1);
        setTotalPages(res.data.pages || 1);
      })
      .catch((err) => {
        if (!active) return;
        setAlerts([]);
        setTotalAlerts(0);
        setCurrentPage(1);
        setTotalPages(1);
        setError(err.response?.data?.error || "Failed to load alerts.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [selectedRegion, selectedSeverity, selectedStatus]);

  // Filters raise the spinner themselves so the effect stays free of sync state writes
  const handleFilterChange = (setter) => (event) => {
    setLoading(true);
    setError("");
    setter(event.target.value);
  };

  const handleAcknowledge = async (alertId) => {
    if (!isAdmin) return;
    setActionMsg("");
    setError("");

    try {
      await api.put(`/api/alerts/${alertId}/acknowledge`);
      setActionMsg("Alert marked as ACKNOWLEDGED.");
      setAlerts((prev) =>
        prev.map((a) => (a._id === alertId ? { ...a, status: "ACKNOWLEDGED" } : a))
      );
    } catch (err) {
      setError(err.response?.data?.error || "Failed to acknowledge alert.");
    }
  };

  const handleSaveThreshold = async (key) => {
    if (!isAdmin) return;
    setSavingSettings(true);
    setActionMsg("");
    setError("");

    try {
      const val = parseFloat(editableSettings[key]);
      const resp = await api.put("/api/alerts/settings", { key, value: val });
      const newCount = resp.data?.alert_count ?? resp.data?.total ?? null;
      if (newCount !== null) {
        setActionMsg(`Saved. ${newCount} alerts match the new threshold.`);
      } else {
        setActionMsg(`Threshold '${key}' updated to ${val}.`);
      }
      await fetchSettings();
      await loadAlerts(1);
    } catch (err) {
      setError(err.response?.data?.error || "Failed to update threshold.");
    } finally {
      setSavingSettings(false);
    }
  };

  return (
    <div className="page-container alerts-page reveal reveal-delay-1">
      <div className="page-header">
        <div>
          <h1>Climate Alerts & Threshold Configuration</h1>
          <p className="page-subtitle">
            Dynamic threshold monitoring, anomaly breaches, and incident escalation controls
          </p>
        </div>
      </div>

      {actionMsg && <div className="success-alert">{actionMsg}</div>}
      {error && <div className="error-alert">{error}</div>}

      {/* Threshold Configuration Panel */}
      <div className="data-table-card threshold-panel">
        <div className="card-header-flex">
          <div>
            <h3>Environmental Threshold Rules</h3>
            <p className="chart-subtitle">
              {isAdmin
                ? "Admin Control: Edit threshold ceilings to dynamically trigger environmental alerts without code modifications."
                : "Read-Only: Active baseline thresholds configured in MongoDB Atlas."}
            </p>
          </div>
          <span className={isAdmin ? "badge-admin" : "badge-analyst"}>
            {isAdmin ? "Admin Controls Enabled" : "Analyst Read-Only"}
          </span>
        </div>

        <div className="thresholds-grid">
          {settings.map((s) => (
            <div key={s.key} className="threshold-card">
              <div className="threshold-meta">
                <span className="threshold-title">{s.key.replace("_", " ").toUpperCase()}</span>
                <span className="threshold-unit">{s.unit}</span>
              </div>
              <p className="threshold-desc">{s.description}</p>

              {isAdmin ? (
                <div className="threshold-edit-row">
                  <input
                    type="number"
                    step="0.5"
                    aria-label={`${s.key} threshold value`}
                    value={editableSettings[s.key] ?? s.value}
                    onChange={(e) =>
                      setEditableSettings({
                        ...editableSettings,
                        [s.key]: e.target.value,
                      })
                    }
                    className="threshold-input"
                  />
                  <button
                    onClick={() => handleSaveThreshold(s.key)}
                    className="btn-update-threshold"
                    disabled={savingSettings}
                  >
                    Save
                  </button>
                </div>
              ) : (
                <div className="threshold-read-value">
                  Active Limit: <strong>{s.value} {s.unit}</strong>
                </div>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Active Alerts Table */}
      <div className="data-table-card">
        <div className="card-header-flex">
          <div>
            <h3>Triggered Climate Breach Alerts ({totalAlerts} Total)</h3>
            <p className="chart-subtitle">
              Sensor readings that exceeded environmental thresholds
            </p>
          </div>

          {/* Filter Bar */}
          <div className="filter-bar alerts-filter-bar">
            <div className="filter-item">
              <label htmlFor="reg-select">Region:</label>
              <select
                id="reg-select"
                value={selectedRegion}
                onChange={handleFilterChange(setSelectedRegion)}
              >
                <option value="">All Regions</option>
                {regions.map((r) => (
                  <option key={r} value={r}>
                    {r}
                  </option>
                ))}
              </select>
            </div>

            <div className="filter-item">
              <label htmlFor="sev-select">Severity:</label>
              <select
                id="sev-select"
                value={selectedSeverity}
                onChange={handleFilterChange(setSelectedSeverity)}
              >
                <option value="">All Severities</option>
                <option value="CRITICAL">Critical</option>
                <option value="HIGH">High</option>
                <option value="MODERATE">Moderate</option>
              </select>
            </div>

            <div className="filter-item">
              <label htmlFor="stat-select">Status:</label>
              <select
                id="stat-select"
                value={selectedStatus}
                onChange={handleFilterChange(setSelectedStatus)}
              >
                <option value="">All Statuses</option>
                <option value="ACTIVE">Active</option>
                <option value="ACKNOWLEDGED">Acknowledged</option>
              </select>
            </div>
          </div>
        </div>

        {loading ? (
          <div className="loading-container">
            <div className="spinner"></div>
            <p>Fetching alerts from MongoDB...</p>
          </div>
        ) : alerts.length === 0 ? (
          <div className="empty-state">No alerts found matching the active filter criteria.</div>
        ) : (
          <>
            <div className="table-responsive">
              <table className="styled-table">
                <thead>
                  <tr>
                    <th>Date</th>
                    <th>Region</th>
                    <th>Metric</th>
                    <th>Value</th>
                    <th>Breached Rule</th>
                    <th>Severity</th>
                    <th>Status</th>
                    {isAdmin && <th>Action</th>}
                  </tr>
                </thead>
                <tbody>
                  {alerts.map((alert) => (
                    <tr key={alert._id}>
                      <td className="code-font">{alert.date}</td>
                      <td><strong>{alert.region}</strong></td>
                      <td className="capitalize">{alert.metric}</td>
                      <td className="code-font">
                        <strong>
                          {alert.value?.toFixed(1)}{" "}
                          {alert.metric === "temperature"
                            ? "°C"
                            : alert.metric === "rainfall"
                            ? "mm"
                            : "ppm"}
                        </strong>
                      </td>
                      <td className="text-muted-small">{alert.rule}</td>
                      <td>
                        <span className={`severity-badge severity-${alert.severity?.toLowerCase()}`}>
                          {alert.severity}
                        </span>
                      </td>
                      <td>
                        <span
                          className={
                            alert.status === "ACTIVE"
                              ? "status-pill status-active"
                              : "status-pill status-ack"
                          }
                        >
                          {alert.status}
                        </span>
                      </td>
                      {isAdmin && (
                        <td>
                          {alert.status === "ACTIVE" ? (
                            <button
                              onClick={() => handleAcknowledge(alert._id)}
                              className="btn-ack"
                            >
                              Acknowledge
                            </button>
                          ) : (
                            <span className="text-muted-small">Resolved</span>
                          )}
                        </td>
                      )}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Pagination Controls */}
            <div className="pagination-bar">
              <span className="pagination-info">
                Showing {(currentPage - 1) * pageSize + 1} -{" "}
                {Math.min(currentPage * pageSize, totalAlerts)} of {totalAlerts} alerts
              </span>
              <div className="pagination-buttons">
                <button
                  className="btn-page"
                  disabled={currentPage <= 1 || loading}
                  onClick={() => loadAlerts(currentPage - 1)}
                >
                  ← Previous
                </button>
                <span className="page-indicator">
                  Page {currentPage} of {totalPages}
                </span>
                <button
                  className="btn-page"
                  disabled={currentPage >= totalPages || loading}
                  onClick={() => loadAlerts(currentPage + 1)}
                >
                  Next →
                </button>
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
