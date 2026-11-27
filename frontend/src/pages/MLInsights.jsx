import { useState, useEffect, useMemo } from "react";
import api from "../api/axios";
import { useAuth } from "../context/useAuth";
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

export default function MLInsights() {
  const { isAdmin } = useAuth();

  const [regions, setRegions] = useState([]);
  const [selectedRegion, setSelectedRegion] = useState("Punjab");
  const [selectedSeverity, setSelectedSeverity] = useState("");

  const [predictions, setPredictions] = useState([]);
  const [anomalies, setAnomalies] = useState([]);
  const [correlations, setCorrelations] = useState([]);

  // Anomalies pagination
  const [anomalyPage, setAnomalyPage] = useState(1);
  const pageSize = 10;

  const [loading, setLoading] = useState(true);
  const [retraining, setRetraining] = useState(false);
  const [retrainMsg, setRetrainMsg] = useState("");
  const [error, setError] = useState("");

  // 1. Fetch distinct regions (selectedRegion defaults to "Punjab" via useState)
  useEffect(() => {
    api
      .get("/api/climate/regions")
      .then((res) => {
        setRegions(res.data.regions || []);
      })
      .catch(() => {
        setRegions([]);
      });
  }, []);

  // 2. Fetch ML predictions, anomalies, and correlations
  useEffect(() => {
    let isMounted = true;

    const fetchML = async () => {
      setLoading(true);
      setError("");

      const predParams = selectedRegion ? { region: selectedRegion } : {};
      const anomParams = {};
      if (selectedRegion) anomParams.region = selectedRegion;
      if (selectedSeverity) anomParams.severity = selectedSeverity;

      try {
        const [predRes, anomRes, corrRes] = await Promise.all([
          api.get("/api/ml/predictions", { params: predParams }),
          api.get("/api/ml/anomalies", { params: anomParams }),
          api.get("/api/ml/correlations"),
        ]);
        if (!isMounted) return;
        setPredictions(predRes.data.predictions || []);
        setAnomalies(anomRes.data.anomalies || []);
        setCorrelations(corrRes.data.correlations || []);
        setAnomalyPage(1); // reset to first page on filter change
      } catch (err) {
        if (!isMounted) return;
        setPredictions([]);
        setAnomalies([]);
        setCorrelations([]);
        setError(err.response?.data?.error || "Failed to load ML results from the API.");
      } finally {
        if (isMounted) setLoading(false);
      }
    };

    fetchML();

    return () => {
      isMounted = false;
    };
  }, [selectedRegion, selectedSeverity]);

  // Handle Admin Retrain Action
  const handleRetrain = async () => {
    if (!window.confirm("Trigger retrain of Linear Regression & Isolation Forest models in Atlas?")) {
      return;
    }
    setRetraining(true);
    setRetrainMsg("");
    setError("");

    try {
      await api.post("/api/ml/retrain");
      setRetrainMsg("Model retrain executed successfully! Predictions & anomalies re-synced in MongoDB Atlas.");
      // Refresh current view data
      const [predRes, anomRes, corrRes] = await Promise.all([
        api.get("/api/ml/predictions", { params: selectedRegion ? { region: selectedRegion } : {} }),
        api.get("/api/ml/anomalies", { params: selectedRegion ? { region: selectedRegion } : {} }),
        api.get("/api/ml/correlations"),
      ]);
      setPredictions(predRes.data.predictions || []);
      setAnomalies(anomRes.data.anomalies || []);
      setCorrelations(corrRes.data.correlations || []);
    } catch (err) {
      setError(err.response?.data?.error || err.response?.data?.detail || "Model retrain failed.");
    } finally {
      setRetraining(false);
    }
  };

  // Format prediction rows into paired temperature & rainfall data points by date
  const chartData = useMemo(() => {
    if (!predictions.length) return [];
    const dateMap = {};

    predictions.forEach((p) => {
      if (!dateMap[p.date]) {
        dateMap[p.date] = { date: p.date };
      }
      if (p.metric === "temperature") {
        dateMap[p.date].pred_temp = parseFloat(p.predicted_value.toFixed(1));
      } else if (p.metric === "rainfall") {
        dateMap[p.date].pred_rain = parseFloat(p.predicted_value.toFixed(1));
      }
    });

    return Object.values(dateMap).sort((a, b) => a.date.localeCompare(b.date));
  }, [predictions]);

  // Paginate anomalies
  const totalAnomalyPages = Math.ceil(anomalies.length / pageSize) || 1;
  const paginatedAnomalies = useMemo(() => {
    const start = (anomalyPage - 1) * pageSize;
    return anomalies.slice(start, start + pageSize);
  }, [anomalies, anomalyPage]);

  // Helper for correlation color
  const getCorrBadgeClass = (r) => {
    if (r >= 0.25) return "badge-positive";
    if (r > 0) return "badge-weak-pos";
    if (r <= -0.15) return "badge-negative";
    return "badge-neutral";
  };

  return (
    <div className="page-container ml-insights-page reveal reveal-delay-1">
      <div className="page-header">
        <div>
          <h1>Machine Learning Analytics & Predictions</h1>
          <p className="page-subtitle">
            365-day predictive climate forecasting, unsupervised anomaly detection, and Pearson correlation matrices
          </p>
        </div>

        <div className="header-actions">
          {isAdmin && (
            <button
              onClick={handleRetrain}
              className="btn-retrain"
              disabled={retraining}
            >
              {retraining ? "⏳ Retraining Models..." : "🔄 Retrain ML Models (Admin)"}
            </button>
          )}

          <div className="filter-item">
            <label htmlFor="ml-region-filter">Target Region:</label>
            <select
              id="ml-region-filter"
              value={selectedRegion}
              onChange={(e) => setSelectedRegion(e.target.value)}
            >
              {regions.map((reg) => (
                <option key={reg} value={reg}>
                  {reg}
                </option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {retrainMsg && <div className="success-alert">{retrainMsg}</div>}
      {error && <div className="error-alert">{error}</div>}

      {loading ? (
        <div className="loading-container">
          <div className="spinner"></div>
          <p>Loading predictive models and anomaly records...</p>
        </div>
      ) : (
        <>
          {/* Section 1: Predictions Forecast Chart */}
          <div className="chart-card full-width">
            <div className="card-header-flex">
              <div>
                <h3>365-Day Forward Climate Forecast ({selectedRegion})</h3>
                <p className="chart-subtitle">
                  Trained via Scikit-Learn Linear Regression with regional sinusoidal seasonal curve decomposition
                </p>
              </div>
              <span className="badge-model">Model: Linear Regression + Fourier Seasonality</span>
            </div>

            {chartData.length === 0 ? (
              <div className="empty-state">No predictions available for this region.</div>
            ) : (
              <div className="chart-wrapper">
                <ResponsiveContainer width="100%" height={320}>
                  <LineChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e0e0e0" />
                    <XAxis
                      dataKey="date"
                      tick={{ fontSize: 11 }}
                      interval={Math.ceil(chartData.length / 10) || 0}
                    />
                    <YAxis
                      yAxisId="temp"
                      orientation="left"
                      unit="°C"
                      stroke="#e03131"
                      tick={{ fontSize: 11 }}
                    />
                    <YAxis
                      yAxisId="rain"
                      orientation="right"
                      unit="mm"
                      stroke="#1971c2"
                      tick={{ fontSize: 11 }}
                    />
                    <Tooltip />
                    <Legend />
                    <Line
                      yAxisId="temp"
                      type="monotone"
                      dataKey="pred_temp"
                      name="Forecast Temp (°C)"
                      stroke="#ff6b6b"
                      strokeWidth={2}
                      dot={false}
                    />
                    <Line
                      yAxisId="rain"
                      type="monotone"
                      dataKey="pred_rain"
                      name="Forecast Rainfall (mm)"
                      stroke="#339af0"
                      strokeWidth={2}
                      dot={false}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            )}
          </div>

          {/* Section 2: Anomalies Table */}
          <div className="data-table-card">
            <div className="card-header-flex">
              <div>
                <h3>Detected Outliers & Climate Anomalies</h3>
                <p className="chart-subtitle">
                  Identified via unsupervised Scikit-Learn Isolation Forest (contamination=0.02) verified by Z-Score |z| ≥ 2.5
                </p>
              </div>

              <div className="filter-item">
                <label htmlFor="severity-filter">Severity Filter:</label>
                <select
                  id="severity-filter"
                  value={selectedSeverity}
                  onChange={(e) => setSelectedSeverity(e.target.value)}
                >
                  <option value="">All Severities</option>
                  <option value="CRITICAL">Critical Only</option>
                  <option value="HIGH">High Only</option>
                  <option value="MODERATE">Moderate Only</option>
                </select>
              </div>
            </div>

            {anomalies.length === 0 ? (
              <div className="empty-state">No anomalies found matching the selected criteria.</div>
            ) : (
              <>
                <div className="table-responsive">
                  <table className="styled-table">
                    <thead>
                      <tr>
                        <th>Date</th>
                        <th>Region</th>
                        <th>Metric</th>
                        <th>Recorded Value</th>
                        <th>Anomaly Score</th>
                        <th>Severity</th>
                        <th>Detection Algorithm</th>
                      </tr>
                    </thead>
                    <tbody>
                      {paginatedAnomalies.map((anom, idx) => (
                        <tr key={idx}>
                          <td className="code-font">{anom.date}</td>
                          <td><strong>{anom.region}</strong></td>
                          <td className="capitalize">{anom.metric}</td>
                          <td className="code-font">
                            {anom.value?.toFixed(1)}{" "}
                            {anom.metric === "temperature"
                              ? "°C"
                              : anom.metric === "rainfall"
                              ? "mm"
                              : "ppm"}
                          </td>
                          <td className="code-font">{anom.score?.toFixed(3) ?? "—"}</td>
                          <td>
                            <span className={`severity-badge severity-${anom.severity?.toLowerCase()}`}>
                              {anom.severity}
                            </span>
                          </td>
                          <td className="text-muted-small">{anom.algorithm}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                {/* Pagination Controls */}
                <div className="pagination-bar">
                  <span className="pagination-info">
                    Showing {(anomalyPage - 1) * pageSize + 1} -{" "}
                    {Math.min(anomalyPage * pageSize, anomalies.length)} of {anomalies.length} anomalies
                  </span>
                  <div className="pagination-buttons">
                    <button
                      className="btn-page"
                      disabled={anomalyPage <= 1}
                      onClick={() => setAnomalyPage((p) => Math.max(1, p - 1))}
                    >
                      ← Previous
                    </button>
                    <span className="page-indicator">
                      Page {anomalyPage} of {totalAnomalyPages}
                    </span>
                    <button
                      className="btn-page"
                      disabled={anomalyPage >= totalAnomalyPages}
                      onClick={() => setAnomalyPage((p) => Math.min(totalAnomalyPages, p + 1))}
                    >
                      Next →
                    </button>
                  </div>
                </div>
              </>
            )}
          </div>

          {/* Section 3: Pearson Correlation Matrix & Environmental Heatmap */}
          <div className="data-table-card">
            <h3>Pearson Correlation Matrix & Atmospheric Interpretations</h3>
            <p className="chart-subtitle">
              Calculated relationship coefficients across atmospheric metrics. Note: Derived from synthetic benchmark data with programmed warming trends.
            </p>

            <div className="table-responsive">
              <table className="styled-table correlation-table">
                <thead>
                  <tr>
                    <th>Metric Pair</th>
                    <th>Correlation (r)</th>
                    <th>Relationship Strength</th>
                    <th>Scientific Interpretation</th>
                  </tr>
                </thead>
                <tbody>
                  {correlations.map((corr, idx) => (
                    <tr key={idx}>
                      <td>
                        <strong>{corr.metric_a}</strong> ↔ <strong>{corr.metric_b}</strong>
                      </td>
                      <td>
                        <span className={`corr-badge ${getCorrBadgeClass(corr.coefficient)}`}>
                          {corr.coefficient >= 0 ? `+${corr.coefficient.toFixed(4)}` : corr.coefficient.toFixed(4)}
                        </span>
                      </td>
                      <td>{corr.strength}</td>
                      <td className="text-muted-small">{corr.interpretation}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
