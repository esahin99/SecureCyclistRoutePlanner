import React, { useState } from 'react';
import MapComponent from './components/MapComponent';
import './App.css';
import wkx from 'wkx'; // Needed to parse WKB geom data

const App = () => {
  const [startPoint, setStartPoint] = useState(null);
  const [endPoint, setEndPoint] = useState(null);
  const [route, setRoute] = useState(null);
  const [incidents, setIncidents] = useState([]); // Store incident data
  const [showIncidents, setShowIncidents] = useState(false); // Control showing/hiding incidents
  const [showSteps, setShowSteps] = useState(false);

  // Fetch incidents from API
  const loadIncidents = async () => {
    try {
      if (showIncidents) {
        setIncidents([]); // Remove incidents from the map
        setShowIncidents(false);
        return;
      }

      const response2 = await fetch('http://localhost:5001/simra_incidents', {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response2.ok) {
        const errorText = await response2.text();
        console.error('Backend Error:', errorText, 'Status:', response2.status);
        throw new Error('Failed to fetch simra_incidents data.');
      }

      const data = await response2.json();
      console.log('Simra Incidents Data:', data);

      // Convert WKB geom to lat/lng
      const formattedIncidents = data.map((incident) => {
        try {
          const buffer = Buffer.from(incident.geom, 'hex'); // Convert WKB to buffer
          const geometry = wkx.Geometry.parse(buffer); // Parse WKB
          return {
            ...incident,
            lat: geometry.y,
            lng: geometry.x,
          };
        } catch (error) {
          console.error(`Error parsing WKB for incident ${incident.id}:`, error);
          return null;
        }
      }).filter(incident => incident !== null); // Remove null values

      setIncidents(formattedIncidents);
      setShowIncidents(true);
    } catch (error) {
      console.error('Error fetching incidents:', error);
    }
  };

  const calculateRoute = async () => {
    if (!startPoint || !endPoint) {
      alert('Please select both start and end points.');
      return;
    }

    const start_point = [startPoint.lng, startPoint.lat];
    const end_point = [endPoint.lng, endPoint.lat];

    try {
      const response = await fetch('http://localhost:5001/shortest_path', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ start_point, end_point }),
      });

      if (!response.ok) {
        const errorText = await response.text();
        console.error('Backend Error:', errorText, 'Status:', response.status);
        throw new Error('Failed to calculate the shortest path.');
      }

      const data = await response.json();
      console.log('Route Data:', data);

      if (data.route) {
        const decodedRoute = decodePolyline(data.route.polyline);
        setRoute({ ...data.route, polyline: decodedRoute });
      } else {
        alert('No route found. Please try again.');
      }
    } catch (error) {
      console.error('Error:', error);
      alert('An error occurred while calculating the shortest path.');
    }
  };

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

      points.push([lat / 1e5, lng / 1e5]);
    }

    return points;
  };

  return (
    <div className="app-container">
      {/* Orta Üst Banner */}
      {route && (
        <div className="route-banner">
          <div className="route-info">
            <p><strong>Distance:</strong> {route.distance}</p>
            <p><strong>Duration:</strong> {route.duration}</p>
          </div>
          <button className="show-steps-button" onClick={() => setShowSteps(!showSteps)}>
            {showSteps ? "Hide Direction" : "Show Direction"}
          </button>
        </div>
      )}

      <div className="map-container">
        <MapComponent
          startPoint={startPoint}
          endPoint={endPoint}
          setStartPoint={setStartPoint}
          setEndPoint={setEndPoint}
          route={route ? route.polyline : null}
          setRoute={setRoute}
          incidents={incidents} // Pass incidents to MapComponent
        />
      </div>

      <div className="filter-container">
        <h2>Search and Directions</h2>
        <div>
          <label>From:</label>
          <div className="location-display">
            {startPoint ? `${startPoint.lat.toFixed(6)}, ${startPoint.lng.toFixed(6)}` : 'Not selected'}
          </div>
          <label>To:</label>
          <div className="location-display">
            {endPoint ? `${endPoint.lat.toFixed(6)}, ${endPoint.lng.toFixed(6)}` : 'Not selected'}
          </div>
        </div>
        <button className="calculate-route-button" onClick={calculateRoute}>
          Calculate the fastest Route
        </button>
        <button className="calculate-route-button" onClick={loadIncidents}>
          {showIncidents ? "Hide Incidents" : "Load Incidents"}
        </button>

        {/* Route Steps Bölümünü Buraya Aldık */}
        {showSteps && route && (
          <div className="steps-container">
            <h3>Directions</h3>
            <ul>
              {route.steps.map((step, index) => (
                <li key={index} dangerouslySetInnerHTML={{ __html: `${index + 1}. ${step.instruction} (${step.distance})` }} />
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
};

export default App;
