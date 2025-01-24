import React from 'react';
import { MapContainer, TileLayer, Marker, Popup, Polyline, useMapEvents } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import './MapComponent.css';

// Custom icons for Start and End points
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

const MapComponent = ({ startPoint, endPoint, setStartPoint, setEndPoint, route }) => {
  // Component to handle map click events
  const MapEvents = () => {
    useMapEvents({
      click: (e) => {
        if (!startPoint) {
          setStartPoint(e.latlng); // Set the start point
        } else if (!endPoint) {
          setEndPoint(e.latlng); // Set the end point
        }
      },
    });
    return null;
  };

  // Reset both points and clear the route
  const resetPoints = () => {
    setStartPoint(null);
    setEndPoint(null);
  };

  return (
    <MapContainer
      center={[52.3759, 9.7320]} // Centered on Hannover
      zoom={13}
      style={{ height: '100%', width: '100%' }}
    >
      <TileLayer
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        attribution="&copy; OpenStreetMap contributors"
      />
      <MapEvents />

      {/* Start Marker */}
      {startPoint && (
        <Marker position={startPoint} icon={startIcon}>
          <Popup>Start Point</Popup>
        </Marker>
      )}

      {/* End Marker */}
      {endPoint && (
        <Marker position={endPoint} icon={endIcon}>
          <Popup>End Point</Popup>
        </Marker>
      )}

      {/* Render Route if Available */}
      {route && route.length > 0 && (
        <Polyline
          positions={route} // Array of [lat, lng] pairs
          color="blue"
          weight={4}
          opacity={0.8}
        />
      )}

      {/* Reset Button */}
      <div className="reset-button" onClick={resetPoints}>
        ✖
      </div>
    </MapContainer>
  );
};

export default MapComponent;
