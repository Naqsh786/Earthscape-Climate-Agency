import { useState } from "react";
import api from "../api/axios";
import { useAuth } from "../context/useAuth";

export default function Feedback() {
  const { user } = useAuth();

  const [category, setCategory] = useState("Data Discrepancy");
  const [subject, setSubject] = useState("");
  const [message, setMessage] = useState("");

  const [submitting, setSubmitting] = useState(false);
  const [submittedTicket, setSubmittedTicket] = useState(null);
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    if (!subject.trim()) {
      setError("Please provide a subject line.");
      return;
    }
    if (!message.trim()) {
      setError("Please provide a message description.");
      return;
    }

    setSubmitting(true);

    try {
      const res = await api.post("/api/feedback/", {
        category,
        subject: subject.trim(),
        message: message.trim(),
      });
      setSubmittedTicket({
        id: res.data.id,
        category,
        subject: subject.trim(),
      });
      setSubject("");
      setMessage("");
    } catch (err) {
      setError(err.response?.data?.error || "Failed to submit feedback ticket.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="page-container feedback-page reveal reveal-delay-1">
      <div className="page-header">
        <div>
          <h1>Submit Support & Field Feedback</h1>
          <p className="page-subtitle">
            Report climate sensor anomalies, data inaccuracies, or submit administrative inquiry requests
          </p>
        </div>
      </div>

      {submittedTicket && (
        <div className="success-alert ticket-success">
          <h4>✅ Feedback Ticket Successfully Created</h4>
          <p>
            Ticket Reference ID: <code>{submittedTicket.id}</code>
          </p>
          <p className="text-muted-small">
            Your inquiry has been routed to the agency administration queue for review.
          </p>
        </div>
      )}

      {error && <div className="error-alert">{error}</div>}

      <div className="form-card">
        <div className="card-header-flex">
          <h3>Ticket Submission Details</h3>
          <span className="user-info-tag">Submitting as: <strong>{user?.username}</strong> ({user?.role})</span>
        </div>

        <form onSubmit={handleSubmit} className="standard-form">
          <div className="form-group">
            <label htmlFor="fb-category">Inquiry Category</label>
            <select
              id="fb-category"
              value={category}
              onChange={(e) => setCategory(e.target.value)}
            >
              <option value="Data Discrepancy">Data Discrepancy / Telemetry Inaccuracy</option>
              <option value="Threshold Tuning Request">Threshold Tuning / Alert Rule Adjustment</option>
              <option value="Bug Report">System Bug Report / UI Error</option>
              <option value="General Inquiry">General Agency Support Inquiry</option>
              <option value="Feature Request">Analytical Feature Request</option>
            </select>
          </div>

          <div className="form-group">
            <label htmlFor="fb-subject">Subject (Max 200 characters)</label>
            <input
              id="fb-subject"
              type="text"
              maxLength={200}
              required
              value={subject}
              onChange={(e) => setSubject(e.target.value)}
              placeholder="e.g. Gilgit Station sensor reporting unexpected cold spike"
            />
          </div>

          <div className="form-group">
            <label htmlFor="fb-message">Message Details (Max 2000 characters)</label>
            <textarea
              id="fb-message"
              rows={6}
              maxLength={2000}
              required
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              placeholder="Describe the issue, station, or request in detail..."
            />
          </div>

          <button type="submit" className="btn-primary" disabled={submitting}>
            {submitting ? "Submitting Ticket..." : "Submit Ticket to Administration"}
          </button>
        </form>
      </div>
    </div>
  );
}
