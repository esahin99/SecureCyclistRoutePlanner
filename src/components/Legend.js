import React, { useState } from 'react';
import './Legend.css';

const Legend = () => {
  const [isExpanded, setIsExpanded] = useState(false);

  const toggleLegend = () => setIsExpanded(!isExpanded);

  return (
    <div className={`legend-container ${isExpanded ? 'expanded' : 'collapsed'}`}>
      <button className="legend-toggle" onClick={toggleLegend}>
        {isExpanded ? 'Hide Legend' : 'Show Legend'}
      </button>
      {isExpanded && (
        <div className="legend-content">
          <h3>Legend</h3>

          <h4>Bicycle Infrastructure</h4>
          <ul>
            <li>
              <img src="/icons/cycleway.png" alt="Cycleway" className="legend-icon" />
              Separate cycleway: Path designated for bicycles.
            </li>
            <li>
              <img src="/icons/cycle-lane.png" alt="Cycle Lane" className="legend-icon" />
              Cycle lane on this side of the street.
            </li>
            <li>
              <img src="/icons/shared-lane.png" alt="Shared Lane" className="legend-icon" />
              Shared lane with buses or motor vehicles.
            </li>
          </ul>

          <h4>Highway Infrastructure</h4>
          <ul>
            <li>
              <img src="/icons/highway.png" alt="Highway" className="legend-icon" />
              Motorway, Trunk.
            </li>
            <li>
              <img src="/icons/living-street.png" alt="Living Street" className="legend-icon" />
              Living street, Pedestrian zones.
            </li>
          </ul>

          <h4>Bicycle Routes</h4>
          <ul>
            <li>
              <img src="/icons/bike-route.png" alt="Bike Route" className="legend-icon" />
              International bike route.
            </li>
            <li>
              <img src="/icons/local-bike-route.png" alt="Local Bike Route" className="legend-icon" />
              Local bike route.
            </li>
          </ul>
        </div>
      )}
    </div>
  );
};

export default Legend;
