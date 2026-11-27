/* src/context/useTheme.jsx — Theme hook (separate file for fast refresh) */
import { useContext } from "react";
import { ThemeContext } from "./theme";

export function useTheme() {
  const ctx = useContext(ThemeContext);
  if (!ctx) throw new Error("useTheme must be inside ThemeProvider");
  return ctx;
}
