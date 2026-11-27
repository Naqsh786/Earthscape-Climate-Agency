import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import { ThemeProvider } from "./context/ThemeContext";
import "./index.css";
import App from "./App.jsx";

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <ThemeProvider>
      <BrowserRouter>
        <AuthProvider>
          <App />
        </AuthProvider>
      </BrowserRouter>
    </ThemeProvider>
  </StrictMode>
);

// The Icon component references symbols by id (#react-icon, #alert-icon, …),
// which only resolve against an in-document sprite. Load public/icons.svg once
// and inline it so every icon renders.
async function loadIconSprite() {
  if (document.getElementById("icon-sprite")) return;
  try {
    const res = await fetch(`${import.meta.env.BASE_URL}icons.svg`);
    if (!res.ok) return;
    const host = document.createElement("div");
    host.id = "icon-sprite";
    host.setAttribute("aria-hidden", "true");
    host.style.cssText = "position:absolute;width:0;height:0;overflow:hidden";
    host.innerHTML = await res.text();
    document.body.insertBefore(host, document.body.firstChild);
  } catch {
    // Icons are decorative; the UI stays usable if the sprite fails to load.
  }
}

loadIconSprite();

// Scroll-reveal animation. Pages are lazy-loaded, so elements appear after
// the first paint: watch the DOM instead of querying it once at startup.
const revealObserver = new IntersectionObserver(
  (entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add("reveal-active");
        revealObserver.unobserve(entry.target);
      }
    });
  },
  { threshold: 0.12, rootMargin: "0px 0px -60px 0px" }
);

function inViewport(el) {
  const rect = el.getBoundingClientRect();
  return rect.top < window.innerHeight * 0.92 && rect.bottom > 0;
}

function trackReveals(root) {
  root.querySelectorAll(".reveal:not(.reveal-active)").forEach((el) => {
    // Show what is already on screen right away; the observer handles the rest
    if (inViewport(el)) el.classList.add("reveal-active");
    else revealObserver.observe(el);
  });
}

const revealWatcher = new MutationObserver((mutations) => {
  mutations.forEach((mutation) => {
    mutation.addedNodes.forEach((node) => {
      if (node.nodeType !== Node.ELEMENT_NODE) return;
      if (node.classList.contains("reveal") && inViewport(node)) {
        node.classList.add("reveal-active");
      }
      trackReveals(node);
    });
  });
});

revealWatcher.observe(document.body, { childList: true, subtree: true });
trackReveals(document);
