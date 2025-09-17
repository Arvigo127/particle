import React, { useState, useEffect } from "react";
import "./App.css";
import FunctionPage from "./pages/FunctionPage";
import HomePage from "./pages/HomePage";
import HomeHeader from "./components/HomeHeader";
import Header from "./components/Header";
import LoginPage from "./pages/LoginPage";
import RegisterPage from "./pages/RegisterPage";
import AboutPage from "./pages/AboutPage";

function App() {
  const [isDarkMode, setIsDarkMode] = useState(false);
  const handleDarkModeToggle = () => setIsDarkMode((prev) => !prev);
  const [currentPage, setCurrentPage] = useState("home");
  const [isAuthenticated, setIsAuthenticated] = useState(
    JSON.parse(localStorage.getItem("isAuthenticated")) || false
  );

  useEffect(() => {
    localStorage.setItem("isAuthenticated", JSON.stringify(isAuthenticated));
  }, [isAuthenticated]);

  if (currentPage === "home") {
    return (
      <div className={`app home-wrapper ${isDarkMode ? "home-dark" : ""}`}>
        <HomeHeader
          currentPage={currentPage}
          setCurrentPage={setCurrentPage}
          isAuthenticated={isAuthenticated}
          setIsAuthenticated={setIsAuthenticated}
          isDarkMode={isDarkMode}
          onDarkModeToggle={handleDarkModeToggle}
        />
        <HomePage
          setCurrentPage={setCurrentPage}
          setIsAuthenticated={setIsAuthenticated}
          isLoggedIn={isAuthenticated}
        />
      </div>
    );
  } else if (currentPage === "login") {
    return (
      <div className="app">
        <LoginPage setCurrentPage={setCurrentPage}
        setIsAuthenticated={setIsAuthenticated} />
      </div>
    );
  } else if (currentPage === "register") {
    return (
      <div className="app">
        <RegisterPage setCurrentPage={setCurrentPage}
        setIsAuthenticated={setIsAuthenticated} />
      </div>
    );
  } else if (currentPage === "about") {
    return (
      <div className={`app about-wrapper ${isDarkMode ? "home-dark" : ""}`}>
        <AboutPage
          setCurrentPage={setCurrentPage}
          isAuthenticated={isAuthenticated}
          setIsAuthenticated={setIsAuthenticated}
          isDarkMode={isDarkMode}
          onDarkModeToggle={handleDarkModeToggle}
        />
      </div>
    );
  } else {
    return (
      <div className="app">
        <Header
          currentPage={currentPage}
          setCurrentPage={setCurrentPage}
          isAuthenticated={isAuthenticated}
          setIsAuthenticated={setIsAuthenticated}
        />
        <FunctionPage
          setCurrentPage={setCurrentPage}
          setIsAuthenticated={setIsAuthenticated}
        />
      </div>
    );
  }
}

export default App;
