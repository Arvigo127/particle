import React from "react";
import "./HistorySidebar.css";
import SearchIcon from "../assets/search.svg";

const HistorySearch = ({ searchTerm, setSearchTerm }) => {
  return (
    <div className="history-search">
      <img src={SearchIcon} alt="Search" className="search-icon" />
      <input
        type="text"
        placeholder="Search history..."
        value={searchTerm}
        onChange={(e) => setSearchTerm(e.target.value)}
        className="search-input"
      />
    </div>
  );
};

export default HistorySearch;
