import { useState, useEffect } from "react";
import api from "../api/axios";

export default function AdminFeedback() {
  const [feedbackList, setFeedbackList] = useState([]);
  const [totalItems, setTotalItems] = useState(0);
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [selectedStatus, setSelectedStatus] = useState("");
  const pageSize = 10;

  const [loading, setLoading] = useState(true);
  const [updatingId, setUpdatingId] = useState(null);
  const [actionMsg, setActionMsg] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    let isMounted = true;

    const fetchFeedback = async (page = 1) => {
      setLoading(true);
      setError("");

      const params = { page, limit: pageSize };
      if (selectedStatus) params.status = selectedStatus;

      try {
        const res = await api.get("/api/feedback/", { params });
        if (!isMounted) return;
        setFeedbackList(res.data.feedback || []);
        setTotalItems(res.data.total || 0);
        setCurrentPage(res.data.page || 1);
        setTotalPages(res.data.pages || 1);
      } catch (err) {
        if (!isMounted) return;
        setFeedbackList([]);
        setTotalItems(0);
        setCurrentPage(1);
        setTotalPages(1);
        setError(err.response?.data?.error || "Failed to load support tickets.");
      } finally {
        if (isMounted) setLoading(false);
      }
    };

    fetchFeedback(1);

    return () => {
      isMounted = false;
    };
  }, [selectedStatus]);

  const handleStatusChange = async (id, newStatus) => {
    setUpdatingId(id);
    setActionMsg("");
    setError("");

    try {
      await api.put(`/api/feedback/${id}/status`, { status: newStatus });
      setActionMsg(`Ticket status updated to ${newStatus}.`);
      setFeedbackList((prev) =>
        prev.map((item) => (item._id === id ? { ...item, status: newStatus } : item))
      );
    } catch (err) {
      setError(err.response?.data?.error || "Failed to update ticket status.");
    } finally {
      setUpdatingId(null);
    }
  };

  return (
    <div className="page-container admin-feedback-page reveal reveal-delay-1">
      <div className="page-header">
        <div>
          <h1>User Support & Feedback Queue (Admin)</h1>
          <p className="page-subtitle">
            Review submitted inquiries, investigate reported data anomalies, and update resolution lifecycle states
          </p>
        </div>

        <div className="filter-item">
          <label htmlFor="fb-stat-filter">Status Filter:</label>
          <select
            id="fb-stat-filter"
            value={selectedStatus}
            onChange={(e) => setSelectedStatus(e.target.value)}
          >
            <option value="">All Statuses</option>
            <option value="OPEN">Open (New)</option>
            <option value="IN_PROGRESS">In Progress</option>
            <option value="RESOLVED">Resolved</option>
          </select>
        </div>
      </div>

      {actionMsg && <div className="success-alert">{actionMsg}</div>}
      {error && <div className="error-alert">{error}</div>}

      <div className="data-table-card">
        <div className="card-header-flex">
          <h3>Support Inquiries ({totalItems} Total)</h3>
          <span className="badge-admin">Administrative Triage Mode</span>
        </div>

        {loading ? (
          <div className="loading-container">
            <div className="spinner"></div>
            <p>Fetching support tickets...</p>
          </div>
        ) : feedbackList.length === 0 ? (
          <div className="empty-state">No feedback tickets found in this category.</div>
        ) : (
          <>
            <div className="table-responsive">
              <table className="styled-table">
                <thead>
                  <tr>
                    <th>Submitted</th>
                    <th>User</th>
                    <th>Category</th>
                    <th>Subject</th>
                    <th>Message</th>
                    <th>Status</th>
                    <th>Update Status</th>
                  </tr>
                </thead>
                <tbody>
                  {feedbackList.map((item) => (
                    <tr key={item._id}>
                      <td className="code-font">
                        {item.submitted_at
                          ? new Date(item.submitted_at).toLocaleDateString()
                          : "N/A"}
                      </td>
                      <td>
                        <strong>{item.username}</strong>
                      </td>
                      <td>
                        <span className="category-pill">{item.category}</span>
                      </td>
                      <td>
                        <strong>{item.subject}</strong>
                      </td>
                      <td className="message-cell">{item.message}</td>
                      <td>
                        <span
                          className={`status-pill status-${item.status?.toLowerCase().replace("_", "-")}`}
                        >
                          {item.status}
                        </span>
                      </td>
                      <td>
                        <select
                          className="status-select"
                          value={item.status}
                          disabled={updatingId === item._id}
                          onChange={(e) => handleStatusChange(item._id, e.target.value)}
                        >
                          <option value="OPEN">OPEN</option>
                          <option value="IN_PROGRESS">IN_PROGRESS</option>
                          <option value="RESOLVED">RESOLVED</option>
                        </select>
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
                {Math.min(currentPage * pageSize, totalItems)} of {totalItems} tickets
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
