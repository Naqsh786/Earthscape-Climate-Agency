/* src/components/dashboard/LiveTelemetryFeed.jsx — Real-time sensor telemetry table.
 */

export function LiveTelemetryFeed({ live, loading, lastPolled }) {
  return (
    <div className="live-feed-card">
      <div className="feed-header">
        <h3>
          <span className="live-pulse" aria-hidden="true"></span>
          Real-Time Sensor Telemetry
        </h3>
        <span className="polling-tag">
          Polling every 5s{lastPolled ? ` · ${lastPolled.toLocaleTimeString()}` : ""}
        </span>
      </div>
      <p className="feed-description">
        Direct stream from simulated field sensors.
      </p>
      <div className="feed-table-container">
        {live.length === 0 ? (
          <div className="empty-state" role="status" aria-live="polite">
            {loading ? "Loading telemetry…" : "No live readings yet. Start the live feed generator."}
          </div>
        ) : (
          <table className="feed-table" role="grid" aria-label="Live sensor readings">
            <thead>
              <tr>
                <th scope="col">Time</th>
                <th scope="col">Region</th>
                <th scope="col">Temp</th>
                <th scope="col">Rain</th>
                <th scope="col">CO2</th>
              </tr>
            </thead>
            <tbody>
              {live.map((reading) => (
                <tr
                  key={`${reading.region}-${reading.timestamp}`}
                  role="row"
                >
                  <td className="timestamp-cell" role="gridcell">
                    {reading.timestamp
                      ? new Date(reading.timestamp).toLocaleTimeString()
                      : "Now"}
                  </td>
                  <td className="region-cell" role="gridcell">
                    {reading.region}
                  </td>
                  <td
                    className={
                      reading.temperature != null && reading.temperature >= 42
                        ? "metric-cell temp-high"
                        : "metric-cell"
                    }
                    role="gridcell"
                  >
                    {reading.temperature != null
                      ? reading.temperature.toFixed(1)
                      : "—"}&deg;C
                  </td>
                  <td
                    className={
                      reading.rainfall != null && reading.rainfall >= 100
                        ? "metric-cell rain-high"
                        : "metric-cell"
                    }
                    role="gridcell"
                  >
                    {reading.rainfall != null
                      ? reading.rainfall.toFixed(1)
                      : "—"} mm
                  </td>
                  <td className="metric-cell" role="gridcell">
                    {reading.co2 != null ? reading.co2.toFixed(0) : "—"} ppm
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
