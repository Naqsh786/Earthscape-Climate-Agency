/* src/components/dashboard/StationsMap.jsx — Regional weather stations map.
 *
 * Uses CSS classes for sizing/border-radius (no inline styles) and token-driven
 * Leaflet styling.
 */

import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";
import L from "leaflet";
import "leaflet/dist/leaflet.css";

import markerIcon2x from "leaflet/dist/images/marker-icon-2x.png";
import markerIcon from "leaflet/dist/images/marker-icon.png";
import markerShadow from "leaflet/dist/images/marker-shadow.png";

delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconUrl: markerIcon,
  iconRetinaUrl: markerIcon2x,
  shadowUrl: markerShadow,
});

const REGION_COORDS = {
  Punjab: [31.5204, 74.3587],
  Sindh: [24.8607, 67.0011],
  "Khyber Pakhtunkhwa": [34.0151, 71.5249],
  Balochistan: [30.1798, 66.975],
  "Gilgit-Baltistan": [35.9208, 74.3144],
};

export function StationsMap({ latestByRegion }) {
  return (
    <div className="map-card">
      <div className="map-header">
        <h3>Regional Weather Stations</h3>
        <span className="map-badge">OpenStreetMap Live View</span>
      </div>
      <div className="map-container-wrapper">
        <MapContainer
          center={[30.3753, 69.3451]}
          zoom={5}
          scrollWheelZoom={false}
          className="leaflet-container"
        >
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />
          {Object.entries(REGION_COORDS).map(([regName, coords]) => {
            const data = latestByRegion[regName];
            return (
              <Marker key={regName} position={coords}>
                <Popup>
                  <div className="station-popup">
                    <h4>{regName} Station</h4>
                    <p className="popup-source">
                      {data?.source || "Weather Station"} ({data?.time || "N/A"})
                    </p>
                    <hr />
                    <div className="popup-stat">
                      <strong>Temperature:</strong>{" "}
                      {data?.temp != null ? `${data.temp} °C` : "N/A"}
                    </div>
                    <div className="popup-stat">
                      <strong>Rainfall:</strong>{" "}
                      {data?.rain != null ? `${data.rain} mm` : "N/A"}
                    </div>
                    <div className="popup-stat">
                      <strong>CO2 Level:</strong>{" "}
                      {data?.co2 != null ? `${data.co2} ppm` : "N/A"}
                    </div>
                  </div>
                </Popup>
              </Marker>
            );
          })}
        </MapContainer>
      </div>
    </div>
  );
}
