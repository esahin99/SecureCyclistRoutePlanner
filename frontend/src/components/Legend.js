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
          <ul>
            <li>Cycleways, Bike Lanes, Shared Lanes</li>
            <li>Highways, Living Streets</li>
          </ul>
        </div>
      )}
    </div>
  );
};

export default Legend;
