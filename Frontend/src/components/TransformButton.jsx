import React from "react";
import "./TransformButton.css";

const TransformButton = ({ onGenerateClick }) => {
  const handleClick = () => {
    if (onGenerateClick) {
      onGenerateClick();
    }
  };

  return (
    <div className="transform-btn-container">
      <button onClick={handleClick} className="transform-button">
        Generate
      </button>
    </div>
  );
};

export default TransformButton;
