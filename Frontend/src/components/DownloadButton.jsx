import React from "react";
import "./IconButton.css";
import download from "../assets/download.svg";

const DownloadButton = ({ downloadLink, onClick, fileName }) => {
  const handleClick = (event) => {
    if (onClick) {
      event.preventDefault(); // Prevent downloading an empty HTML file
      onClick();
    }
  };

  return (
    <a
      href={downloadLink && !onClick ? downloadLink : "#"}
      download={downloadLink && !onClick ? fileName : false}
      className="download-button"
      onClick={handleClick}
    >
      <img src={download} alt="Download" className="download-icon" />
    </a>
  );
};

export default DownloadButton;
