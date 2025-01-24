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

    const origin = `${startPoint.lat},${startPoint.lng}`;
    const destination = `${endPoint.lat},${endPoint.lng}`;

    try {
      const response = await fetch('http://localhost:5001/calculate_safety', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ origin, destination }),
      });

      if (!response.ok) {
        const errorText = await response.text();
        console.error('Backend Error:', errorText, 'Status:', response.status);
        throw new Error('Failed to calculate the route.');
      }

      const data = await response.json();
      console.log('Route Data:', data);
      setRoute(data.route_details); // Assuming route_details is an array of [lat, lng] pairs
      alert(`Route safety score: ${data.route_safety_score.safety_score}`);
    } catch (error) {
      console.error('Error:', error);
      alert('An error occurred while calculating the route.');
    }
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
            route={route} // Pass the route to MapComponent
          />
        </div>
      </div>
    </>
  );
};

export default App;
