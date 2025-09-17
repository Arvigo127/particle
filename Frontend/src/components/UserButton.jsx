import React, { useState, useEffect } from "react";
import "./IconButton.css";
import UserIcon from "../assets/user.svg";

function UserButton({
  isAuthenticated = false,
  alwaysShowLogout = false,
  onMyAccountClick,
  onLogoutClick,
}) {
  const [isOpen, setIsOpen] = useState(false);

  const handleClickOutside = (event) => {
    if (!event.target.closest(".user-button-container")) {
      setIsOpen(false);
    }
  };

  useEffect(() => {
    document.addEventListener("mousedown", handleClickOutside);
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, []);

  const handleMyAccount = () => {
    setIsOpen(false);
    if (onMyAccountClick) {
      onMyAccountClick();
    }
  };

  const handleLogout = () => {
    setIsOpen(false);
    if (onLogoutClick) {
      onLogoutClick();
    }
  };

  const shouldShowLogout = alwaysShowLogout || isAuthenticated;

  return (
    <div className="user-button-container">

      <button className="icon-button" onClick={() => setIsOpen(!isOpen)}>
        <img src={UserIcon} alt="User" className="icon" />
      </button>

      {isOpen && (
        <div className="user-dropdown">
          <button className="account-button" onClick={handleMyAccount}>
            My Account
          </button>

          {shouldShowLogout && (
            <button className="logout-button" onClick={handleLogout}>
              Log Out
            </button>
          )}
        </div>
      )}
    </div>
  );
}

export default UserButton;
