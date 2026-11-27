/* src/components/Navbar.jsx — Responsive top navigation with mobile hamburger menu.
 *
 * Desktop (≥ 768px): horizontal layout, all links visible.
 * Mobile (< 768px): brand + hamburger + essential controls; nav links hide behind
 * a slide-out mobile menu panel. No overflow, 44px+ touch targets throughout.
 */

import { useEffect, useState } from "react";
import { createPortal } from "react-dom";
import { NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../context/useAuth";
import { useTheme } from "../context/useTheme";
import { Icon } from "./ui/Icon";

export default function Navbar() {
  const { user, logout, isAdmin } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const navigate = useNavigate();
  const [isMenuOpen, setIsMenuOpen] = useState(false);

  // Drop the mobile menu state when the window grows past the nav breakpoint,
  // so shrinking back does not reopen a drawer the user never asked for.
  useEffect(() => {
    const desktop = window.matchMedia("(min-width: 1101px)");
    const closeOnDesktop = (event) => {
      if (event.matches) setIsMenuOpen(false);
    };
    desktop.addEventListener("change", closeOnDesktop);
    return () => desktop.removeEventListener("change", closeOnDesktop);
  }, []);

  const handleLogout = () => {
    logout();
    setIsMenuOpen(false);
    navigate("/login");
  };

  const handleNavClick = () => {
    setIsMenuOpen(false);
  };

  if (!user) return null;

  const adminLinks = isAdmin
    ? [
        <NavLink
          key="admin-feedback"
          to="/admin-feedback"
          className="nav-link"
          onClick={handleNavClick}
        >
          Admin Feedback
        </NavLink>,
        <NavLink
          key="performance"
          to="/performance"
          className="nav-link"
          onClick={handleNavClick}
        >
          Logs
        </NavLink>,
      ]
    : [];

  const mobileMenu = (
    <div
      id="mobile-menu"
      className={`mobile-menu ${isMenuOpen ? "mobile-menu--open" : ""}`}
      role="navigation"
      aria-label="Mobile navigation"
    >
      <div className="mobile-menu-header">
        <span className="brand-mark" aria-hidden="true">ES</span>
        <strong>EarthScape</strong>
        <button
          className="btn-menu-close"
          onClick={() => setIsMenuOpen(false)}
          aria-label="Close menu"
        >
          <Icon name="close-icon" size={20} />
        </button>
      </div>
      <div className="mobile-menu-list">
        <NavLink
          to="/dashboard"
          className="mobile-nav-link"
          onClick={() => setIsMenuOpen(false)}
        >
          Dashboard
        </NavLink>
        <NavLink
          to="/ml"
          className="mobile-nav-link"
          onClick={() => setIsMenuOpen(false)}
        >
          ML Insights
        </NavLink>
        <NavLink
          to="/alerts"
          className="mobile-nav-link"
          onClick={() => setIsMenuOpen(false)}
        >
          Alerts
        </NavLink>
        <NavLink
          to="/feedback"
          className="mobile-nav-link"
          onClick={() => setIsMenuOpen(false)}
        >
          Feedback
        </NavLink>
        {isAdmin && (
          <NavLink
            to="/admin-feedback"
            className="mobile-nav-link"
            onClick={() => setIsMenuOpen(false)}
          >
            Admin Feedback
          </NavLink>
        )}
        {isAdmin && (
          <NavLink
            to="/performance"
            className="mobile-nav-link"
            onClick={() => setIsMenuOpen(false)}
          >
            Logs
          </NavLink>
        )}
      </div>
      <div className="mobile-menu-actions">
        <button
          onClick={toggleTheme}
          className="btn-theme-mobile"
          aria-label={
            theme === "dark" ? "Switch to light mode" : "Switch to dark mode"
          }
        >
          {theme === "dark" ? "☀️" : "🌙"}
        </button>
        <button onClick={handleLogout} className="btn-logout-mobile">
          Logout
        </button>
      </div>
    </div>
  );

  return (
    <nav className="navbar" aria-label="Main navigation">
      <div className="navbar-brand" onClick={handleNavClick}>
        <span className="brand-mark" aria-hidden="true">ES</span>
        <span className="brand-text">
          <strong>EarthScape</strong>
          <small>Climate Agency</small>
        </span>
      </div>

      <div className="navbar-links">
        <NavLink
          to="/dashboard"
          className="nav-link"
          onClick={handleNavClick}
        >
          Dashboard
        </NavLink>
        <NavLink
          to="/ml"
          className="nav-link"
          onClick={handleNavClick}
        >
          ML Insights
        </NavLink>
        <NavLink
          to="/alerts"
          className="nav-link"
          onClick={handleNavClick}
        >
          Alerts
        </NavLink>
        <NavLink
          to="/feedback"
          className="nav-link"
          onClick={handleNavClick}
        >
          Feedback
        </NavLink>
        {adminLinks}
      </div>

      <div className="navbar-user">
        <span className="user-badge">{user.role}: {user.username}</span>
        <button
          onClick={toggleTheme}
          className="btn-theme"
          aria-label={
            theme === "dark" ? "Switch to light mode" : "Switch to dark mode"
          }
          title={theme === "dark" ? "Light Mode" : "Dark Mode"}
        >
          {theme === "dark" ? "☀️" : "🌙"}
        </button>
        <button
          onClick={handleLogout}
          className="btn-logout"
        >
          Logout
        </button>
        <button
          className="btn-menu"
          onClick={() => setIsMenuOpen((prev) => !prev)}
          aria-expanded={isMenuOpen}
          aria-label={isMenuOpen ? "Close menu" : "Open menu"}
          aria-controls="mobile-menu"
        >
          <Icon
            name={isMenuOpen ? "close-icon" : "menu-icon"}
            size={24}
            className="menu-icon"
          />
          <span className="visually-hidden">
            {isMenuOpen ? "Close navigation menu" : "Open navigation menu"}
          </span>
        </button>
      </div>

      {/* The panel must live outside the navbar: the navbar's backdrop-filter
          makes it the containing block for fixed children, which clipped the
          full-screen menu to the navbar's height. Portalling to <body> keeps
          position: fixed relative to the viewport. */}
      {createPortal(mobileMenu, document.body)}
    </nav>
  );
}
