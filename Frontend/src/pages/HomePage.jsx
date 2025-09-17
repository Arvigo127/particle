import React, { useState } from "react";
import { Theme, Button} from "@carbon/react";
import { motion } from "framer-motion";
import { DocumentAdd, Search, TextAlignLeft, Microphone } from "@carbon/icons-react";
import HomeHeader from "../components/HomeHeader";
import Loader from "../components/Loader";
import "./HomePage.css";

const HomePage = ({ setCurrentPage, isLoggedIn }) => {
  const [isDarkMode, setIsDarkMode] = useState(false);

  const handleDarkModeToggle = () => {
    setIsDarkMode((prev) => !prev);
  };

  const handleGetStarted = () => {
    if (isLoggedIn) {
      setCurrentPage("funcpage");
    } else {
      setCurrentPage("login");
    }
  };

  return (
    <Theme theme={isDarkMode ? "g100" : "white"}>
      <div className={`home-page ${isDarkMode ? "home-dark" : ""}`}>
        <HomeHeader
          currentPage="home"
          setCurrentPage={setCurrentPage}
          isDarkMode={isDarkMode}
          onDarkModeToggle={handleDarkModeToggle}
        />

        <main className="home-main">
          <motion.div
            className="hero-section"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 1 }}
          >
            <h1 className="main-title">AI-Powered Content Transformation</h1>

            <motion.p
              className="subtitle"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 1.5 }}
            >
              Seamlessly transform articles into engaging podcasts with our cutting-edge AI pipeline.
              From text summarization to natural-sounding speech synthesis.
            </motion.p>

            <div className="loader-container">
            <div className="loader-and-button">
              <Loader />
              <div className="cta-buttons">
              <div className="cta-button-wrapper">
              <Button
  kind="tertiary"
  className="start-button"
  onClick={handleGetStarted}
>
  Get Started
</Button>

    </div>
  </div>
              </div>
            </div>
          </motion.div>

          <motion.div
  className="pipeline-section"
  initial={{ opacity: 0 }}
  animate={{ opacity: 1 }}
  transition={{ duration: 1, delay: 0.8 }}
  >
  <h2 className="section-title-h">How It Works</h2>

  <div className="pipeline-steps">
    <div className="pipeline-step">
    <div className="step-icon article-icon">
    <DocumentAdd size={32} />
    </div>
      <h3>Article Ingestion</h3>
      <p>Upload or paste your article content for transformation</p>
    </div>

    <div className="pipeline-step">
    <div className="step-icon research-icon">
    <Search size={32} />
    </div>
      <h3>AI Research</h3>
      <p>Our system enriches content with relevant information</p>
    </div>

    <div className="pipeline-step">
    <div className="step-icon summary-icon">
    <TextAlignLeft size={32} />
   </div>
      <h3>Summarization</h3>
      <p>Content is refined and structured for audio format</p>
      </div>

     <div className="pipeline-step">
     <div className="step-icon voice-icon">
     <Microphone size={32} />
     </div>
       <h3>Voice Synthesis</h3>
       <p>Natural-sounding speech with emotion and proper pacing</p>
        </div>
        </div>
        </motion.div>

          <motion.div
            className="demo-section"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 1, delay: 1.8 }}
          >
            <h2 className="about-title">About</h2>
            <div className="demo-content">
              <div className="demo-text">
                <p>Experience the power of AI-driven content transformation. Our open-source platform leverages cutting-edge technologies to deliver high-quality podcast content.</p>
                <Button kind="primary" className="about-more-button" onClick={() => setCurrentPage("about")}>About More</Button>
              </div>

              <div className="demo-visual">
                <div className="audio-visualization">
                <div class="audio-wave">
               <div class="wave-bar"></div>
               <div class="wave-bar"></div>
               <div class="wave-bar"></div>
               <div class="wave-bar"></div>
               <div class="wave-bar"></div>
               <div class="wave-bar"></div>
               <div class="wave-bar"></div>
               <div class="wave-bar"></div>
               <div class="wave-bar"></div>
               <div class="wave-bar"></div>
               <div class="wave-bar"></div>
               <div class="wave-bar"></div>
               <div class="wave-bar"></div>
               <div class="wave-bar"></div>
               <div class="wave-bar"></div>
               <div class="wave-bar"></div>
               <div class="wave-bar"></div>
               <div class="wave-bar"></div>
               <div class="wave-bar"></div>
               <div class="wave-bar"></div>
               </div>
                </div>
              </div>
            </div>
          </motion.div>
        </main>

        <footer className="home-footer">
          <p>© 2025 Group 8 - Particle | IBM Project</p>
        </footer>
      </div>
    </Theme>
  );
};

export default HomePage;
