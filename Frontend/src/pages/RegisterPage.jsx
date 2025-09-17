import React, { useState } from "react";
import "./RegisterPage.css"; 
import AnimatedLogo from "../components/AnimatedLogo";
import { ArrowRight } from "@carbon/icons-react";
import { Button } from "@carbon/react";

const RegisterPage = ({ setIsAuthenticated, setCurrentPage }) => {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setIsLoading(true);

    if (password.length < 6) {
      setError("Password must be at least 6 characters long.");
      setIsLoading(false);
      return;
    }

    const formData = new FormData();
    formData.append("email", email);
    formData.append("password", password);

    try {
      const response = await fetch("/api/register", {
        method: "POST",
        body: formData,
        credentials: "include",
      });
      const data = await response.json();

      if (data.success) {
        setIsAuthenticated(true);
        localStorage.setItem("isAuthenticated", "true");
        setCurrentPage("function"); 
      } else {
        setError(data.message || "Registration failed");
      }
    } catch (err) {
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
          <h2>Sign Up for Particle</h2>
        </div>

        <form onSubmit={handleSubmit} className="auth-form">
          <div className="form-group">
            <label htmlFor="email">Email</label>
            <input
              id="email"
              type="email"
              name="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="Enter your email"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              id="password"
              type="password"
              name="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter your password"
              required
            />
            {error && <div className="error-message">{error}</div>}
          </div>

          <Button
           kind="primary"
           disabled={isLoading}
           renderIcon={ArrowRight}
           iconDescription="Submit"
           type="submit"
           className="custom-register-btn"
           >
          {isLoading ? "..." : "Create Account"}
         </Button>

          <button
              type="button"
              className="back-home-button"
              onClick={() => setCurrentPage("home")}
             >
              Back to Home
            <ArrowRight size={16} className="back-home-icon" />
           </button>

        </form>
      </div>
    </div>
  );
};

export default RegisterPage;
