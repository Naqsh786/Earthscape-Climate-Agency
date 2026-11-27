/* src/context/AuthContext.jsx — Auth state backed by the Flask API */
import { useEffect, useState } from "react";
import api from "../api/axios";
import { AuthContext } from "./auth";

function readStoredUser() {
  try {
    return JSON.parse(localStorage.getItem("user"));
  } catch {
    return null;
  }
}

function storeSession(token, user) {
  localStorage.setItem("token", token);
  localStorage.setItem("user", JSON.stringify(user));
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(readStoredUser);
  // A stored token has to be re-checked against the API before we trust the session
  const [loading, setLoading] = useState(() => Boolean(localStorage.getItem("token")));

  useEffect(() => {
    if (!localStorage.getItem("token")) return;

    let active = true;

    api
      .get("/api/auth/me")
      .then((res) => {
        if (!active) return;
        const current = {
          username: res.data.username,
          email: res.data.email,
          role: res.data.role,
        };
        localStorage.setItem("user", JSON.stringify(current));
        setUser(current);
      })
      .catch(() => {
        if (!active) return;
        localStorage.removeItem("token");
        localStorage.removeItem("user");
        setUser(null);
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, []);

  const login = async (username, password) => {
    const res = await api.post("/api/auth/login", { username, password });
    const current = { username: res.data.username, role: res.data.role };
    storeSession(res.data.token, current);
    setUser(current);
    return current;
  };

  // Public signup always returns an Analyst account
  const signup = async (username, email, password) => {
    const res = await api.post("/api/auth/signup", { username, email, password });
    const current = { username, email, role: res.data.role || "Analyst" };
    storeSession(res.data.token, current);
    setUser(current);
    return current;
  };

  const logout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    setUser(null);
  };

  const isAdmin = user?.role === "Admin";

  return (
    <AuthContext.Provider value={{ user, login, signup, logout, loading, isAdmin }}>
      {children}
    </AuthContext.Provider>
  );
}
