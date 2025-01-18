import React, { useState } from 'react';
import { MapContainer, TileLayer, Marker, Popup, useMapEvents } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import './MapComponent.css'; // Custom CSS for the reset button

// Custom icons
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

const MapComponent = ({ startPoint, endPoint, setStartPoint, setEndPoint }) => {
  const [popupPosition, setPopupPosition] = useState(null);

  const MapEvents = () => {
    useMapEvents({
      click: (e) => {
        setPopupPosition(e.latlng); // Show popup at clicked position
      },
    });
    return null;
  };

  const handleSetPoint = (type) => {
    if (type === 'start') {
      setStartPoint(popupPosition);
    } else if (type === 'end') {
      setEndPoint(popupPosition);
    }
    setPopupPosition(null);
  };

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

      {/* Render Start and End Markers */}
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

      {/* Popup for Start/End Selection */}
      {popupPosition && (
        <Popup position={popupPosition}>
          <div>
            <button onClick={() => handleSetPoint('start')}>Start Here</button>
            <button onClick={() => handleSetPoint('end')}>End Here</button>
          </div>
        </Popup>
      )}

      {/* Reset Points Button (X) */}
      <div className="reset-button" onClick={resetPoints}>
        ✖
      </div>
    </MapContainer>
  );
};

export default MapComponent;
