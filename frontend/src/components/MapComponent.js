import React from 'react';
import { MapContainer, TileLayer, Marker, Popup, Polyline, useMapEvents } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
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

// Define different incident icons based on type
const incidentIcons = {
  1: new L.Icon({ iconUrl: 'https://img.icons8.com/ios-filled/50/FFA500/marker.png', iconSize: [24, 24], iconAnchor: [12, 24] }),
  2: new L.Icon({ iconUrl: 'https://img.icons8.com/ios-filled/50/FFFF00/marker.png', iconSize: [24, 24], iconAnchor: [12, 24] }),
  3: new L.Icon({ iconUrl: 'https://img.icons8.com/ios-filled/50/FF0000/marker.png', iconSize: [24, 24], iconAnchor: [12, 24] }),
  default: new L.Icon({ iconUrl: 'https://img.icons8.com/ios-filled/50/808080/marker.png', iconSize: [24, 24], iconAnchor: [12, 24] }),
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
        attribution="&copy; OpenStreetMap contributors"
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
      
      {/* Incident markers */}
      {incidents.map((incident) => (
        <Marker
          key={incident.id}
          position={[incident.lat, incident.lng]}
          icon={incidentIcons[incident.incident_type_id] || incidentIcons.default}
        >
          <Popup>
            <strong>Incident ID:</strong> {incident.id} <br />
            <strong>Type:</strong> {incident.incident_type_id} <br />
            <strong>Scary?</strong> {incident.scary ? "Yes" : "No"} <br />
            <strong>Time:</strong> {new Date(incident.timestamp).toLocaleString()}
          </Popup>
        </Marker>
      ))}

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
