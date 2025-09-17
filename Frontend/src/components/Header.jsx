import React, { useState, useRef, useEffect } from "react";
import "./Header.css";
import HistoryButton from "./HistoryButton";
import UserButton from "./UserButton";
import Logo from "../assets/logoF.svg";
import InstagramIcon from "../assets/logo--instagram.svg";
import AnimatedLogo from "./AnimatedLogo";
import DarkIcon from "../assets/contrast.svg";

const Header = ({
  currentPage,
  setCurrentPage,
  isAuthenticated,
  setIsAuthenticated,
  setIsSidebarOpen,
  onLogout,
  isGreenMode,
  isDarkMode,
  onDarkModeToggle
}) => {
  const [showContactPopup, setShowContactPopup] = useState(false);
  const contactRef = useRef(null);

  useEffect(() => {
    const handleClickOutside = (e) => {
      if (contactRef.current && !contactRef.current.contains(e.target)) {
        setShowContactPopup(false);
      }
    };

    document.addEventListener("click", handleClickOutside);
    return () => document.removeEventListener("click", handleClickOutside);
  }, []);

  const getGradientColors = () => {
    if (isGreenMode) return { start: "#0e6027", end: "#0e6027" };
    if (isDarkMode) return { start: "#ffffff", end: "#cccccc" };
    return { start: "#0043CE", end: "#0043CE" };
  };

  const { start, end } = getGradientColors();

  const handleHomeClick = (e) => {
    e.preventDefault();
    setCurrentPage("home");
  };

  const handleTransformClick = (e) => {
    e.preventDefault();
    setCurrentPage("transform");
  };

  const handleContactClick = (e) => {
    e.preventDefault();
    setShowContactPopup((prev) => !prev);
  };

  const handleMyAccount = () => {
    console.log("My Account clicked -> no effect here.");
  };

  const handleLogout = () => {
    if (onLogout) {
      onLogout();
    } else {
      setIsAuthenticated(false);
      setCurrentPage("home");
    }
  };

  return (
    <header className="header">
      <div className="logo-container">
        <AnimatedLogo startColor={start} endColor={end} />
        <span className="logo-text">Particle</span>
      </div>

      {/* Navigation Bar */}
      <nav className="nav-bar">
        <ul>
          <li>
            <button
              onClick={handleHomeClick}
              // Conditionally add "active-tab" if currentPage === "home"
              className={currentPage === "home" ? "active-tab" : ""}
            >
              Home
            </button>
          </li>
          <li>
            <button
              onClick={handleTransformClick}
              // Conditionally add "active-tab" if currentPage === "transform"
              className={currentPage === "transform" ? "active-tab" : ""}
            >
              Generate
            </button>
          </li>
          <li>
            <button
              onClick={() => setCurrentPage("about")}
              // Conditionally add "active-tab" if currentPage === "about"
              className={currentPage === "about" ? "active-tab" : ""}
            >
              About
            </button>
          </li>
          <li className="contact-nav-item" ref={contactRef}>
            <button className="contact-nav-button" onClick={handleContactClick}>
              Contact
            </button>
            {showContactPopup && (
              <div className="contact-popup">
                <a
                  href="https://www.instagram.com/ibmparticle/"
                  target="_blank"
                  rel="noreferrer"
                >
                  <img
                    src={InstagramIcon}
                    alt="Instagram Icon"
                    className="contact-insta-icon"
                  />
                  Instagram
                </a>
              </div>
            )}
          </li>
        </ul>
      </nav>

      <div className="header-buttons">
        <HistoryButton setIsSidebarOpen={setIsSidebarOpen} />
        <UserButton
          isAuthenticated={isAuthenticated}
          alwaysShowLogout={true}
          onMyAccountClick={handleMyAccount}
          onLogoutClick={handleLogout}
        />
        <button
          className={`icon-button dark-toggle-button ${isDarkMode ? "active" : ""}`}
          onClick={onDarkModeToggle}
        >
          <img src={DarkIcon} alt="Dark Mode" className="icon" />
        </button>
      </div>
    </header>
  );
};

export default Header;
