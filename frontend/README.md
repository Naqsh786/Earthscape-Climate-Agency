# EarthScape Frontend

React + Vite frontend for the EarthScape Climate Agency system. Every screen reads
live data from the Flask API in `../backend`; there is no mock data in this app.

## Run

```bash
npm install
npm run dev
```

The dev server runs on http://localhost:5173 and expects the API on
http://localhost:5000 (see `.env`). From the project root you can start the
database, API, live feed and this dev server together with `scripts\start_all.bat`.

## Screens

| Route             | Access  | Purpose                                              |
| ----------------- | ------- | ---------------------------------------------------- |
| `/login`          | public  | Sign in with a username and password (JWT)           |
| `/signup`         | public  | Register an Analyst account                          |
| `/dashboard`      | any     | Climate stats, monthly trends, station map, telemetry |
| `/ml`             | any     | Forecasts, detected anomalies, correlations          |
| `/alerts`         | any     | Threshold rules and breach alerts                    |
| `/feedback`       | any     | Submit a support ticket                              |
| `/admin-feedback` | Admin   | Triage feedback tickets                              |
| `/performance`    | Admin   | Pipeline execution logs                              |

Admin-only screens also hide their links in the navbar for analysts.

## Layout

```
src/
  api/axios.js            axios instance, JWT header, 401 handling
  context/                auth + theme providers and their hooks
  components/             Navbar, ProtectedRoute
  pages/                  one file per screen
  index.css               design tokens, layout and page styles
  main.jsx                app bootstrap and scroll-reveal observer
```
