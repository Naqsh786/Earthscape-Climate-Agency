/* src/context/useAuth.jsx — Auth hook (separate file for fast refresh) */
import { useContext } from "react";
import { AuthContext } from "./auth";

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be inside AuthProvider");
  return ctx;
}
