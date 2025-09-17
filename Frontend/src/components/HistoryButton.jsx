import React from "react";
import "./IconButton.css";
import HistoryIcon from "../assets/history.svg";

const HistoryButton = ({ setIsSidebarOpen }) => {
  const handleClick = () => {
    setIsSidebarOpen((prev) => !prev);
  };

  return (
    <button className="icon-button" onClick={handleClick}> {/* Use icon-button styling */}
      <img src={HistoryIcon} alt="History" className="icon" /> {/* Keeps original icon size */}
    </button>
  );
};

export default HistoryButton;
