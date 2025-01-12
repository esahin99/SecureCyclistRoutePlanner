import React, { useState } from 'react';
import MapComponent from './components/MapComponent';
import './App.css';

const App = () => {
  const [startPoint, setStartPoint] = useState(null);
  const [endPoint, setEndPoint] = useState(null);

  const calculateRoute = () => {
    if (!startPoint || !endPoint) {
      alert('Please select both start and end points.');
      return;
    }
    alert('Calculating the safest route...');
    // Add your route calculation logic here
  };

  const findAlternativeRoutes = () => {
    if (!startPoint || !endPoint) {
      alert('Please select both start and end points.');
      return;
    }
    alert('Finding alternative routes...');
    // Add your alternative route logic here
  };

  return (
    <>
      {/* Header Section */}
      <header className="app-header">
        <h1>Secure Cyclist Route Planner</h1>
      </header>

      <div className="app-container">
        {/* Filters Panel */}
        <div className="filter-container">
          <h2>Search and directions</h2>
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

          {/* Always visible Calculate button */}
          <button
            className="calculate-route-button"
            onClick={calculateRoute}
          >
            Calculate the Safest Route
          </button>

          {/* Conditionally visible Find Alternative Routes button */}
          {startPoint && endPoint && (
            <button
              className="alternative-route-button"
              onClick={findAlternativeRoutes}
            >
              Find Alternative Routes
            </button>
          )}
        </div>

        {/* Map Component */}
        <div className="map-container">
          <MapComponent
            startPoint={startPoint}
            endPoint={endPoint}
            setStartPoint={setStartPoint}
            setEndPoint={setEndPoint}
          />
        </div>
      </div>
    </>
  );
};

export default App;
