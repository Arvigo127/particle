import React from 'react';
import './GreenVine.css';

const GreenVine = ({ isGreenMode,  carbonUsed = 0, lastRequestUsed = 0 }) => {
  const fixedLeafPositions = [6, 12, 20, 28, 36, 44, 52, 60, 72, 84, 90, 98];
  const branchLeafPositions = [40, 120, 200, 280, 360, 440];

  const cubicBezier = (p0, p1, p2, p3, t) => {
    const oneMinusT = 1 - t;
    const oneMinusTSquared = oneMinusT * oneMinusT;
    const oneMinusTCubed = oneMinusTSquared * oneMinusT;
    const tSquared = t * t;
    const tCubed = tSquared * t;
    
    return {
      x: oneMinusTCubed * p0.x + 3 * oneMinusTSquared * t * p1.x + 3 * oneMinusT * tSquared * p2.x + tCubed * p3.x,
      y: oneMinusTCubed * p0.y + 3 * oneMinusTSquared * t * p1.y + 3 * oneMinusT * tSquared * p2.y + tCubed * p3.y
    };
  };

  const getLeftBranchPoint = (distance) => {
    const t = 1 - distance / 500; 
    
    if (t > 0.5) {
      const adjustedT = (t - 0.5) * 2;
      return cubicBezier(
        {x: 500, y: 0},    // P0
        {x: 400, y: -20},  // P1
        {x: 300, y: 30},   // P2
        {x: 200, y: -10},  // P3
        adjustedT
      );
    } 

    else {
      const adjustedT = t * 2; 
      return cubicBezier(
        {x: 200, y: -10},  // P0
        {x: 100, y: 20},   // P1
        {x: 50, y: -15},   // P2
        {x: 0, y: 5},      // P3
        adjustedT
      );
    }
  };

  const getRightBranchPoint = (distance) => {
    const t = distance / 500;
    
    if (t < 0.5) {
      const adjustedT = t * 2; 
      return cubicBezier(
        {x: 0, y: 0},      // P0
        {x: 100, y: -20},  // P1
        {x: 200, y: 30},   // P2
        {x: 300, y: -10},  // P3
        adjustedT
      );
    } 

    else {
      const adjustedT = (t - 0.5) * 2; 
      return cubicBezier(
        {x: 300, y: -10},  // P0
        {x: 400, y: 20},   // P1
        {x: 450, y: -15},  // P2
        {x: 500, y: 5},    // P3
        adjustedT
      );
    }
  };

  return (
    <div className="vine-container">
      <svg className="vine-left-path">
        <path
          className="vine-path-line"
          d="M500,0 C400,-20 300,30 200,-10 C100,20 50,-15 0,5"
        />
      </svg>

      <svg className="vine-right-path">
        <path
          className="vine-path-line"
          d="M0,0 C100,-20 200,30 300,-10 C400,20 450,-15 500,5"
        />
      </svg>

      {isGreenMode && branchLeafPositions.map((position, index) => {
        const { x, y } = getLeftBranchPoint(position);
        const isUpLeaf = index % 2 === 0;
        return (
          <div
            key={`left-leaf-${index}`}
            className={`vine-leaf growing`}
            style={{
              top: `${y - 8}px`,
              left: `calc(50% - 500px + ${x}px)`,
              transform: isUpLeaf ? 'rotate(-30deg)' : 'rotate(30deg)',
              borderRadius: isUpLeaf ? '10px 0 10px 0' : '0 10px 0 10px',
              animationDelay: `${index * 0.1}s, ${index * 0.15}s`,
            }}
          />
        );
      })}

      {isGreenMode && branchLeafPositions.map((position, index) => {
        const { x, y } = getRightBranchPoint(position);
        const isUpLeaf = index % 2 === 1;
        return (
          <div
            key={`right-leaf-${index}`}
            className={`vine-leaf growing`}
            style={{
              top: `${y - 8}px`,
              left: `calc(50% + ${x}px)`,
              transform: isUpLeaf ? 'rotate(30deg)' : 'rotate(-30deg)',
              borderRadius: isUpLeaf ? '0 10px 0 10px' : '10px 0 10px 0',
              animationDelay: `${index * 0.1}s, ${index * 0.15}s`,
            }}
          />
        );
      })}

      <div className="vine-stem" />

      {fixedLeafPositions.map((position, index) => {
        const isLeftSide = index % 2 === 0;
        return (
          <div
            key={index}
            className={`vine-leaf ${isGreenMode ? 'growing' : ''} ${isLeftSide ? 'left' : 'right'}`}
            style={{ top: `${position}%` }}
          />
        );
      })}

      {isGreenMode && (
        <div className="carbon-stats">
        <div className="carbon-title">
        <strong>♻️ Carbon Usage</strong>
       </div>
       <div className="carbon-data">
        <div>Last request used: {lastRequestUsed.toFixed(3)} g 🌱</div>
        <div>Total used: {carbonUsed.toFixed(3)} g 🌱</div>
      </div>
     </div>
    )} 
    </div>
  );
};

export default GreenVine;
