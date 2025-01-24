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

const MapComponent = ({ startPoint, endPoint, setStartPoint, setEndPoint, route }) => {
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
  };

  return (
    <MapContainer
      center={[52.3759, 9.7320]}
      zoom={13}
      style={{ height: '100%', width: '100%' }}
    >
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
      {route && (
        <Polyline
          positions={route}
          color="blue"
          weight={4}
          opacity={0.8}
        />
      )}

      <div className="reset-button" onClick={resetPoints}>
        ✖
      </div>
    </MapContainer>
  );
};

export default MapComponent;
