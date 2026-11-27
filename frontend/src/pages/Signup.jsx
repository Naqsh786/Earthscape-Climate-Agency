import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/useAuth";

export default function Signup() {
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const { signup } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    if (password.length < 6) {
      setError("Password must be at least 6 characters.");
      return;
    }

    setLoading(true);

    try {
      await signup(username, email, password);
      navigate("/dashboard");
    } catch (err) {
      const details = err.response?.data?.details;
      const msg = details ? details.join(", ") : (err.response?.data?.error || "Registration failed.");
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-shell">
      <aside className="auth-panel">
        <span className="brand-mark" aria-hidden="true">ES</span>
        <p className="auth-kicker">Analyst access</p>
        <h1>Join the monitoring desk.</h1>
        <p className="auth-lead">
          New accounts are created as analysts. Admins manage thresholds, tickets, and logs.
        </p>
        <ul className="auth-points">
          <li>Submit field feedback</li>
          <li>Review regional climate trends</li>
          <li>Track open anomaly alerts</li>
        </ul>
      </aside>
      <div className="auth-container">
      <div className="auth-card">
        <div className="auth-header">
          <h2>Create account</h2>
          <p>Register Analyst Account</p>
          <small className="role-note">Public signups are assigned the Analyst role automatically.</small>
        </div>

        {error && <div className="error-alert">{error}</div>}

        <form onSubmit={handleSubmit} className="auth-form">
          <div className="form-group">
            <label htmlFor="username">Username</label>
            <input
              id="username"
              type="text"
              required
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="Min 3 characters"
            />
          </div>

          <div className="form-group">
            <label htmlFor="email">Email Address</label>
            <input
              id="email"
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="analyst@earthscape.org"
            />
          </div>

          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              id="password"
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Min 6 characters"
            />
          </div>

          <button type="submit" className="btn-primary" disabled={loading}>
            {loading ? "Creating Account..." : "Register"}
          </button>
        </form>

        <div className="auth-footer">
          <p>
            Already have an account? <Link to="/login">Sign in here</Link>
          </p>
        </div>
      </div>
      </div>
    </div>
  );
}

