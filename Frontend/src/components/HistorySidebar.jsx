import React, { useEffect, useState } from "react";
import "./HistorySidebar.css";
import ArticleIcon from "../assets/article.svg"; 
import HistorySearch from "./HistorySearch"; 

const HistorySidebar = ({ isOpen, setIsOpen, onLogout, onHistorySelect }) => {
  const [historyData, setHistoryData] = useState([]);
  const [error, setError] = useState("");
  const [searchTerm, setSearchTerm] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    if (isOpen && !error) {
      setIsLoading(true);
      fetch("/api/get_history", {
        method: "GET",
        credentials: "include", // Send session-cookie for authentication
      })
        .then((res) => res.json())
        .then((data) => {
          setIsLoading(false);
          if (!data.success) {
            // Handle token expiration or invalid token
            if (
              data.message === "No token provided" ||
              data.message === "Invalid token provided."
            ) {
              alert("Session expired or invalid. Please log in again.");
              onLogout && onLogout();
              setIsOpen(false);
              return;
            }
            setError("An error occurred while loading history.");
            return;
          }

          // data.success = true => data.message is an array of items
          // Example of each item: { id, nickname, time_created }
          const sorted = data.message.sort(
            (a, b) => new Date(b.time_created) - new Date(a.time_created)
          );
          setHistoryData(sorted);
        })
        .catch((err) => {
          setIsLoading(false);
          setError("Network error: " + err.message);
        });
    }
  }, [isOpen, historyData.length, error, setIsOpen, onLogout]);

  /**
   * Triggered when the user clicks a history item.
   * We'll load the knowledge base by calling /load_kb with the numeric ID,
   * then notify the parent component via onHistorySelect.
   */
  const handleEntryClick = (id, nickname) => {
    console.log("Loading master article ID:", id);
    setIsLoading(true);

        // Successfully loaded KB on the server side;
        // now notify the parent component so it can store the ID, etc.
        if (onHistorySelect) {
          console.log("id =", id, "nickname =", nickname, "prompt =");
          onHistorySelect(id, nickname);
        }
        setIsLoading(false); 

        // Close the sidebar after selection
        setIsOpen(false);
  };

  // Filter the list based on the nickname and the current search term
  const filteredHistory = historyData.filter((item) =>
    item.nickname.toLowerCase().includes(searchTerm.toLowerCase())
  );

  /**
   * Locally remove an entry from the UI (does NOT remove it from the server).
   * We identify the entry by its numeric ID to filter it out.
   */
  const handleDelete = (id, e) => {
    e.stopPropagation(); // prevent triggering onClick for the entire list item
    setHistoryData((prev) => prev.filter((item) => item.id !== id));
  };

  return (
    <div className={`history-sidebar ${isOpen ? "open" : ""}`}>
      {/* Search input component */}
      <HistorySearch searchTerm={searchTerm} setSearchTerm={setSearchTerm} />

      <div className="sidebar-content">
        {error ? (
          <div className="error-message">{error}</div>
        ) : isLoading ? (
          <div className="loading-message">Loading...</div>
        ) : filteredHistory.length === 0 ? (
          <div className="no-history">No matching history</div>
        ) : (
          <ul className="history-list">
            {filteredHistory.map((item) => (
              // Use item.id as the unique key
              <li
                key={item.id}
                className="history-item"
                onClick={() => handleEntryClick(item.id, item.nickname)}
              >
                <img
                  src={ArticleIcon}
                  alt="History Icon"
                  className="sidebar-history-icon"
                />

                {/* Display the nickname from the item */}
                <span className="history-nickname">{item.nickname}</span>

                {/* Button to locally delete this entry from the UI */}
                <button
                  className="delete-button"
                  onClick={(e) => handleDelete(item.id, e)}
                >
                  ✕
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>

      <button className="toggle-button" onClick={() => setIsOpen(false)}>
        Close History
      </button>
    </div>
  );
};

export default HistorySidebar;
