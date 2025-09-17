import React, { useState, useRef, useEffect } from "react";
import "./Header.css";
import UserButton from "./UserButton";
import Logo from "../assets/logoF.svg";
import InstagramIcon from "../assets/logo--instagram.svg";
import AnimatedLogo from "./AnimatedLogo";
import DarkIcon from "../assets/contrast.svg";

const HomeHeader = ({
  currentPage,
  setCurrentPage,
  isAuthenticated,
  setIsAuthenticated,
  isDarkMode,
  onDarkModeToggle
}) => {
  const [showTransformModal, setShowTransformModal] = useState(false);
  const [showContactPopup, setShowContactPopup] = useState(false);
  const contactRef = useRef(null);

  useEffect(() => {
    const handleClickOutside = (e) => {
      if (contactRef.current && !contactRef.current.contains(e.target)) {
        setShowContactPopup(false);
      }
    };
    document.addEventListener("click", handleClickOutside);
    return () => {
      document.removeEventListener("click", handleClickOutside);
    };
  }, []);

  const getGradientColors = () => {
    if (isDarkMode) return { start: "#ffffff", end: "#cccccc" };
    return { start: "#0043CE", end: "#0043CE" };
  };

  const { start, end } = getGradientColors();

  const handleTransformClick = (e) => {
    e.preventDefault();
    if (!isAuthenticated) {
      setShowTransformModal(true);
    } else {
      setCurrentPage("transform");
    }
  };

  const handleLogout = () => {
    setIsAuthenticated(false);
    localStorage.removeItem("isAuthenticated");
    setCurrentPage("home");
  };

  const handleContactClick = (e) => {
    e.preventDefault();
    setShowContactPopup((prev) => !prev);
  };

  const handleMyAccount = () => {
    if (!isAuthenticated) {
      console.log("User not logged in, go login");
      setCurrentPage("login");
    } else {
      console.log("User logged in, do nothing or go to account page");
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
              onClick={() => setCurrentPage("home")}
              className={currentPage === "home" ? "active-tab" : ""}
            >
              Home
            </button>
          </li>
          <li>
            <button
              onClick={handleTransformClick}
              className={currentPage === "transform" ? "active-tab" : ""}
            >
              Generate
            </button>
          </li>
          <li>
            <button
              onClick={() => setCurrentPage("about")}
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
        {!isAuthenticated && (
          <button className="login-button" onClick={() => setCurrentPage("login")}>
            Log In
          </button>
        )}

        <UserButton
          isAuthenticated={isAuthenticated}
          alwaysShowLogout={false}
          onMyAccountClick={handleMyAccount}
          onLogoutClick={handleLogout}
        />

        {/* Dark Mode Toggle Button */}
        <button
          className={`icon-button dark-toggle-button ${isDarkMode ? "active" : ""}`}
          onClick={onDarkModeToggle}
        >
          <img src={DarkIcon} alt="Dark Mode" className="icon" />
        </button>
      </div>

      {showTransformModal && (
        <div className="transform-modal-overlay">
          <div className="transform-modal">
            <h2>Access Restricted</h2>
            <p>You need to sign up or log in to use Particle.</p>
            <div className="transform-modal-buttons">
              <button
                className="transform-login-button"
                onClick={() => {
                  setShowTransformModal(false);
                  setCurrentPage("login");
                }}
              >
                OK
              </button>
            </div>
          </div>
        </div>
      )}
    </header>
  );
};

export default HomeHeader;
