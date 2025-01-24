import React, { useState } from 'react';
import MapComponent from './components/MapComponent';
import './App.css';

const App = () => {
  const [startPoint, setStartPoint] = useState(null);
  const [endPoint, setEndPoint] = useState(null);
  const [route, setRoute] = useState(null);

  const calculateRoute = async () => {
    if (!startPoint || !endPoint) {
      alert('Please select both start and end points.');
      return;
    }

    const start_point = [startPoint.lng, startPoint.lat]; // [lng, lat]
    const end_point = [endPoint.lng, endPoint.lat]; // [lng, lat]
    console.log(start_point)
    console.log(end_point)
    try {
      const response = await fetch('http://localhost:5001/shortest_path', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ start_point, end_point}),
      });
      console.log(response)
      if (!response.ok) {
        const errorText = await response.text();
        console.error('Backend Error:', errorText, 'Status:', response.status);
        throw new Error('Failed to calculate the shortest path.');
      }

      const data = await response.json();
      console.log('Route Data:', data);

      if (data.route && data.route.polyline) {
        const decodedRoute = decodePolyline(data.route.polyline); // Decode polyline
        setRoute(decodedRoute); // Pass decoded route to MapComponent
      } else {
        console.error('No route found in the backend response.');
        alert('No route found. Please try again.');
      }
    } catch (error) {
      console.error('Error:', error);
      alert('An error occurred while calculating the shortest path.');
    }
  };
  
  // Function to decode polyline
  const decodePolyline = (encoded) => {
    let points = [];
    let index = 0, lat = 0, lng = 0;

    while (index < encoded.length) {
      let shift = 0, result = 0;
      let byte;
      do {
        byte = encoded.charCodeAt(index++) - 63;
        result |= (byte & 0x1f) << shift;
        shift += 5;
      } while (byte >= 0x20);
      const deltaLat = (result & 1) ? ~(result >> 1) : (result >> 1);
      lat += deltaLat;

      shift = 0;
      result = 0;
      do {
        byte = encoded.charCodeAt(index++) - 63;
        result |= (byte & 0x1f) << shift;
        shift += 5;
      } while (byte >= 0x20);
      const deltaLng = (result & 1) ? ~(result >> 1) : (result >> 1);
      lng += deltaLng;

      points.push([lat / 1e5, lng / 1e5]); // Decoded as [lat, lng]
    }

    return points;
  };

  return (
    <>
      <header className="app-header">
        <h1>Secure Cyclist Route Planner</h1>
      </header>

      <div className="app-container">
        <div className="filter-container">
          <h2>Search and Directions</h2>
          <div>
            <label>From:</label>
            <div className="location-display">
              {startPoint
                ? `${startPoint.lat.toFixed(6)}, ${startPoint.lng.toFixed(6)}`
                : 'Not selected'}
            </div>
            <label>To:</label>
            <div className="location-display">
              {endPoint
                ? `${endPoint.lat.toFixed(6)}, ${endPoint.lng.toFixed(6)}`
                : 'Not selected'}
            </div>
          </div>
          <button className="calculate-route-button" onClick={calculateRoute}>
            Calculate the Safest Route
          </button>
        </div>

        <div className="map-container">
          <MapComponent
            startPoint={startPoint}
            endPoint={endPoint}
            setStartPoint={setStartPoint}
            setEndPoint={setEndPoint}
            route={route} // Pass decoded route to MapComponent
          />
        </div>
      </div>
    </>
  );
};

export default App;
