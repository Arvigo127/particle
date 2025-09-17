import React, { useState } from "react";
import "./LoginPage.css";
import AnimatedLogo from "../components/AnimatedLogo";
import { Button } from "@carbon/react";
import { ArrowRight } from "@carbon/icons-react";

const LoginPage = ({setCurrentPage, setIsAuthenticated }) => {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  const handleEmailChange = (e) => {
    setEmail(e.target.value);
  };

  const handlePasswordChange = (e) => {
    setPassword(e.target.value);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setIsLoading(true);

    const formData = new FormData();
    formData.append("email", email);
    formData.append("password", password);

    try {
      const response = await fetch("/api/login", {
        method: "POST",
        body: formData,
        credentials: "include"
      });

      const data = await response.json();

      if (data.success) {
        setIsAuthenticated(true);
        localStorage.setItem("isAuthenticated", "true");
        setCurrentPage("function");
      } else {
        if (typeof data.message === "string") {
          setError(data.message);
        } else if (typeof data.message === "object") {
          const errorMessages = [];
          if (data.message.email) errorMessages.push(data.message.email[0]);
          if (data.message.password) errorMessages.push(data.message.password[0]);
          setError(errorMessages.join(" "));
        } else {
          setError("An unknown error occurred.");
        }
      }
    } catch (err) {
      console.error("Login error:", err);
      setError("Server error, please try again later.");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="auth-container">
      <div className="auth-page">
        <div className="auth-logo" style={{ width: "4.5rem", height: "4rem" }}>
        <AnimatedLogo startColor="#2DD4BF" endColor="#0EA5E9" />
        </div>

        <div className="auth-title">
          <h2>Log In to Particle</h2>
        </div>

        <form onSubmit={handleSubmit} className="auth-form">
          <div className="form-group">
            <label htmlFor="email">Email</label>
            <input
              id="email"
              type="email"
              name="email"
              value={email}
              onChange={handleEmailChange}
              placeholder="Enter your email"
              required
              disabled={isLoading}
            />
          </div>

          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              id="password"
              type="password"
              name="password"
              value={password}
              onChange={handlePasswordChange}
              placeholder="Enter your password"
              required
              disabled={isLoading}
            />
            {error && <div className="error-message">{error}</div>}
          </div>

          <div className="auth-actions">
          <Button
           kind="primary"
           disabled={isLoading}
           renderIcon={ArrowRight}
           iconDescription="Submit"
           type="submit"
           className="custom-login-btn"
          >
         {isLoading ? "..." : "Log In"}
        </Button>

            <button
              type="button"
              className="sign-up-button"
              onClick={() => setCurrentPage("register")}
            >
              Sign Up Now
            </button>

            <button
              type="button"
              className="back-home-button-log"
              onClick={() => setCurrentPage("home")}
             >
              Back to Home
            <ArrowRight size={16} className="back-home-icon-log" />
           </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default LoginPage;