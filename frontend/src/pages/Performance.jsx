import { useState, useEffect } from "react";
import api from "../api/axios";

export default function Performance() {
  const [logs, setLogs] = useState([]);
  const [totalLogs, setTotalLogs] = useState(0);
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const pageSize = 15;

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let isMounted = true;

    const fetchLogs = async (page = 1) => {
      setLoading(true);
      setError("");

      try {
        const res = await api.get("/api/performance/logs", {
          params: { page, limit: pageSize },
        });
        if (!isMounted) return;
        setLogs(res.data.logs || []);
        setTotalLogs(res.data.total || 0);
        setCurrentPage(res.data.page || 1);
        setTotalPages(res.data.pages || 1);
      } catch (err) {
        if (!isMounted) return;
        setLogs([]);
        setTotalLogs(0);
        setCurrentPage(1);
        setTotalPages(1);
        setError(err.response?.data?.error || "Failed to load execution logs.");
      } finally {
        if (isMounted) setLoading(false);
      }
    };

    fetchLogs(1);

    return () => {
      isMounted = false;
    };
  }, []);

  return (
    <div className="page-container performance-page reveal reveal-delay-1">
      <div className="page-header">
        <div>
          <h1>Big Data Pipeline Execution & Performance Logs (Admin)</h1>
          <p className="page-subtitle">
            System audit trail recorded in MongoDB Atlas job_logs collection tracking MapReduce and ML execution durations
          </p>
        </div>
      </div>

      {error && <div className="error-alert">{error}</div>}

      <div className="data-table-card">
        <div className="card-header-flex">
          <h3>Job Execution Records ({totalLogs} Total)</h3>
          <span className="badge-admin">Audit Trail</span>
        </div>

        {loading ? (
          <div className="loading-container">
            <div className="spinner"></div>
            <p>Fetching execution logs from Atlas...</p>
          </div>
        ) : logs.length === 0 ? (
          <div className="empty-state">No execution logs recorded yet.</div>
        ) : (
          <>
            <div className="table-responsive">
              <table className="styled-table">
                <thead>
                  <tr>
                    <th>Timestamp</th>
                    <th>Job Name</th>
                    <th>Duration</th>
                    <th>Status</th>
                    <th>Execution Summary & Details</th>
                  </tr>
                </thead>
                <tbody>
                  {logs.map((log) => (
                    <tr key={log._id}>
                      <td className="code-font">
                        {log.timestamp || log.start_time
                          ? new Date(log.timestamp || log.start_time).toLocaleString()
                          : "N/A"}
                      </td>
                      <td>
                        <strong>{log.job || log.job_name}</strong>
                      </td>
                      <td className="code-font">
                        {log.duration_seconds !== undefined
                          ? `${Number(log.duration_seconds).toFixed(3)}s`
                          : "—"}
                      </td>
                      <td>
                        <span
                          className={
                            log.status === "SUCCESS"
                              ? "status-pill status-active"
                              : "status-pill status-crit"
                          }
                        >
                          {log.status || "COMPLETED"}
                        </span>
                      </td>
                      <td className="text-muted-small">
                        {log.records_processed
                          ? `${log.records_processed} records`
                          : log.climate_readings_count
                          ? `${log.climate_readings_count} readings seeded`
                          : log.details || "Pipeline completed successfully"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Pagination Controls */}
            <div className="pagination-bar">
              <span className="pagination-info">
                Showing {(currentPage - 1) * pageSize + 1} -{" "}
                {Math.min(currentPage * pageSize, totalLogs)} of {totalLogs} logs
              </span>
              <div className="pagination-buttons">
                <button
                  className="btn-page"
                  disabled={currentPage <= 1}
                  onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                >
                  ← Previous
                </button>
                <span className="page-indicator">
                  Page {currentPage} of {totalPages}
                </span>
                <button
                  className="btn-page"
                  disabled={currentPage >= totalPages}
                  onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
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
