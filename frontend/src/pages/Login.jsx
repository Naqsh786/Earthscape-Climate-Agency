import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/useAuth";

export default function Login() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      await login(username, password);
      navigate("/dashboard");
    } catch (err) {
      const msg = err.response?.data?.error || "Invalid username or password";
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-shell">
      <aside className="auth-panel">
        <span className="brand-mark" aria-hidden="true">ES</span>
        <p className="auth-kicker">Pakistan climate observatory</p>
        <h1>Watch the climate before it shifts.</h1>
        <p className="auth-lead">
          Regional telemetry, anomaly alerts, and analyst tools for EarthScape operations.
        </p>
        <ul className="auth-points">
          <li>Live stations across five regions</li>
          <li>Threshold alerts and acknowledgements</li>
          <li>Forecasts and anomaly scoring</li>
        </ul>
      </aside>
      <div className="auth-container">
      <div className="auth-card">
        <div className="auth-header">
          <h2>Sign in</h2>
          <p>Climate Agency Management System</p>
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
              placeholder="e.g. admin or analyst"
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
              placeholder="••••••••"
            />
          </div>

          <button type="submit" className="btn-primary" disabled={loading}>
            {loading ? "Authenticating..." : "Sign In"}
          </button>
        </form>

        <div className="auth-footer">
          <p>
            Don't have an account? <Link to="/signup">Register as Analyst</Link>
          </p>
        </div>
      </div>
      </div>
    </div>
  );
}

