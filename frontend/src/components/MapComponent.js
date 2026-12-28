import React from 'react';
import { MapContainer, TileLayer, Marker, Popup, Polyline, useMapEvents } from 'react-leaflet';
import MarkerClusterGroup from 'react-leaflet-cluster';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import 'leaflet.markercluster/dist/MarkerCluster.css';
import 'leaflet.markercluster/dist/MarkerCluster.Default.css';
import './MapComponent.css';

const startIcon = new L.Icon({
  iconUrl: 'https://img.icons8.com/ios-filled/50/FF0000/marker.png',
  iconSize: [32, 32],
  iconAnchor: [16, 32],
});

const endIcon = new L.Icon({
  iconUrl: 'https://img.icons8.com/ios-filled/50/0000FF/marker.png',
  iconSize: [32, 32],
  iconAnchor: [16, 32],
});

// Kazaların (incidents) renkleri belirlenir
const getIncidentColor = (incident) => {
  const { incident_type_id, scary } = incident;

  if (scary) {
    if ([1, 3, 4, 5, 6, 7].includes(incident_type_id)) return "FF0000"; // Kırmızı 🟥
    if ([2, 8].includes(incident_type_id)) return "FFA500"; // Turuncu 🟧
  } else {
    if ([1, 3, 4, 5, 6].includes(incident_type_id)) return "FFA500"; // Turuncu 🟧
    if ([7].includes(incident_type_id)) return "FFFF00"; // Sarı 🟨
    if ([2, 8].includes(incident_type_id)) return "FFA500"; // Turuncu 🟧
  }

  return "808080"; // Varsayılan: Gri
};

// Warning işareti için tek tip ikon ama renk değişecek
const getIncidentIcon = (color) => {
  return new L.Icon({
    iconUrl: `https://img.icons8.com/ios-filled/50/${color}/warning-shield.png`,
    iconSize: [30, 30], // Biraz daha büyük ikon
    iconAnchor: [15, 30],
  });
};

const MapComponent = ({ startPoint, endPoint, setStartPoint, setEndPoint, route, setRoute, incidents }) => {
  const MapEvents = () => {
    useMapEvents({
      click: (e) => {
        if (!startPoint) {
          setStartPoint(e.latlng);
        } else if (!endPoint) {
          setEndPoint(e.latlng);
        }
      },
    });
    return null;
  };

  const resetPoints = () => {
    setStartPoint(null);
    setEndPoint(null);
    setRoute(null); // Rotayı temizle
  };

  return (
    <MapContainer center={[52.3759, 9.7320]} zoom={13} style={{ height: '100%', width: '100%' }}>
      <TileLayer
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        attribution="&copy; openrouteservice.org by HeiGIT | Map data &copy; OpenStreetMap contributors"
      />
      <MapEvents />

      {startPoint && (
        <Marker position={startPoint} icon={startIcon}>
          <Popup>Start Point</Popup>
        </Marker>
      )}
      {endPoint && (
        <Marker position={endPoint} icon={endIcon}>
          <Popup>End Point</Popup>
        </Marker>
      )}
      
      {/* Clustered Incidents */}
      <MarkerClusterGroup>
        {incidents.map((incident) => {
          const color = getIncidentColor(incident);
          const icon = getIncidentIcon(color);

          return (
            <Marker
              key={incident.id}
              position={[incident.lat, incident.lng]}
              icon={icon}
            >
              <Popup>
                <strong>Type:</strong> {incident.incident_type} <br />
                <strong>Scary:</strong> {incident.scary ? "Yes" : "No"} <br />
                <strong>Time:</strong> {new Date(incident.timestamp).toLocaleString()}
              </Popup>
            </Marker>
          );
        })}
      </MarkerClusterGroup>

      {/* Rotayı gösteren mavi çizgi */}
      {route && route.length > 0 && (
        <Polyline positions={route} color="blue" weight={4} opacity={0.8} />
      )}

      <div className="reset-button" onClick={resetPoints}>
        ✖
      </div>
    </MapContainer>
  );
};

export default MapComponent;
