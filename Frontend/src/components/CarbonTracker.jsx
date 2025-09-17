import React from 'react';
import GreenVine from './GreenVine';

const CarbonTracker = ({ isGreenMode, totalEmissions, lastEmissions }) => {
  return (
    <div className="carbon-tracker">
      <GreenVine
        isGreenMode={isGreenMode}
        carbonUsed={totalEmissions}
        lastRequestUsed={lastEmissions} 
      />
    </div>
  );
};

export default CarbonTracker;
