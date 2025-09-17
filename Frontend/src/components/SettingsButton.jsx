import React from "react";
import "./IconButton.css";
import SettingsIcon from "../assets/settings.svg"; 

const SettingsButton = () => {
  return (
    <button className="icon-button">
      <img src={SettingsIcon} alt="Settings" className="icon" /> 
    </button>
  );
};

export default SettingsButton;
