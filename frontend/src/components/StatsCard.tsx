import React from 'react';
import './StatsCard.css';

function StatsCard({ title, value, color }) {
  return (
    <div className="stats-card" style={{ borderLeftColor: color }}>
      <div className="stats-content">
        <h3 className="stats-title">{title}</h3>
        <p className="stats-value" style={{ color }}>{value}</p>
      </div>
    </div>
  );
}

export default StatsCard;
