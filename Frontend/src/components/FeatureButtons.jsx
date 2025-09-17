import React from "react";
import "./FeatureButtons.css";
import FactIcon from "../assets/fact.svg";
import WebIcon from "../assets/web.svg";

const FeatureButtons = ({ 
  text,
  factActive,            
  setFactActive,        
  webActive,
  setWebActive,
  onFactCheckChange,    
  onWebSearchChange
}) => {
  const handleFactCheck = () => {
    const trimmedText = text.trim();
    
    setFactActive((prev) => !prev);

    onFactCheckChange && onFactCheckChange(!factActive);

    console.log("Fact checking toggled for:", trimmedText.substring(0, 50) + "...");
  };

  const handleWebSearch = () => {
    const trimmedText = text.trim();
    
    setWebActive((prev) => !prev);

    onWebSearchChange && onWebSearchChange(!webActive);

    console.log("Web search toggled for:", trimmedText.substring(0, 50) + "...");
  };

  return (
    <div className="feature-buttons-container">
      <button
        className={`feature-button fact-check-button ${factActive ? "active" : ""}`}
        onClick={handleFactCheck}
        title="Check facts in your content"
      >
        <img src={FactIcon} alt="Fact Check Icon" className="feature-icon" />
        Fact Check
      </button>

      <button
        className={`feature-button web-search-button ${webActive ? "active" : ""}`}
        onClick={handleWebSearch}
        title="Search the web for related information"
      >
        <img src={WebIcon} alt="Web Search Icon" className="feature-icon" />
        Web Search
      </button>
    </div>
  );
};

export default FeatureButtons;
