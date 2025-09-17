import React from "react";
import { Theme } from "@carbon/react";
import { motion } from "framer-motion";
import HomeHeader from "../components/HomeHeader";
import Loader from "../components/Loader";

// Import your images
import isabelle from "../assets/isabelle.jpg";
import jialin from "../assets/jialin.jpg";
import henry from "../assets/henry.jpg";
import conor from "../assets/conor.jpg";
import bhudhav from "../assets/bhudhav.jpg";
import jake from "../assets/jake.jpg";
import ted from "../assets/ted.jpg";
import liam from "../assets/liam.jpg";
import mihai from "../assets/mihai.jpg";
import panpan from "../assets/panpan.jpg";

import "./AboutPage.css";

const AboutPage = ({
    setCurrentPage,
    isDarkMode,
    onDarkModeToggle,
    isAuthenticated,
    setIsAuthenticated
  }) => {
  return (
    <Theme theme={isDarkMode ? "g100" : "white"}>
      <div className={`about-page ${isDarkMode ? "about-dark" : ""}`}>
        <HomeHeader
          currentPage="about"
          setCurrentPage={setCurrentPage}
          isAuthenticated={isAuthenticated}
          setIsAuthenticated={setIsAuthenticated}
          isDarkMode={isDarkMode}
          onDarkModeToggle={onDarkModeToggle}
        />

        <main className="about-main">
          {/* Top Hero/Loader Section */}
          <motion.div
            className="about-hero"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 1 }}
          >
            <h1 className="about-page-title">About Us</h1>
            <div className="loader-container">
              <Loader />
            </div>
          </motion.div>

          {/* About Particle Section */}
          <motion.div
            className="about-section project-section"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 1, delay: 0.2 }}
          >
            <h2 className="section-title">Our Project</h2>
            <p className="section-text">
              Particle is an open-source AI initiative focusing on transforming written text into
              compelling audio content. Inspired by real-world industry needs, our platform harnesses
              cutting-edge technologies such as large language models, text summarisation, and
              natural-sounding speech synthesis to create high-quality articles and podcast episodes.
            </p>
            <p className="section-text">
              By unifying multiple agents—ranging from fact-checking and formatting, to image
              retrieval—Particle offers a flexible, user-friendly environment for content generation.
              Additionally, sustainability underpins our design through optional “green mode,”
              enabling environmentally conscious usage.
            </p>
          </motion.div>

{/* Our Client Section */}
<motion.div
  className="about-section client-section"
  initial={{ opacity: 0, y: 20 }}
  animate={{ opacity: 1, y: 0 }}
  transition={{ duration: 1, delay: 0.3 }}
>
  <h2 className="section-title">Our Clients</h2>

  {/* Mihai */}
  <div className="client-info-row">
    <div className="client-image-container team-image-container">
      <img src={mihai} alt="Mihai Criveti" />
    </div>
    <div className="client-info">
      <h3 className="client-name">Mihai Criveti</h3>
      <p className="client-subtitle">
      Distinguished Engineer at IBM. Leads AI Agents, Tools, Integrations, Extensions and Standards for IBM Advantage - the AI Services Platform supporting 160,000 users in client delivery with consistency and speed.
      </p>
    </div>
  </div>

  {/* Panpan */}
  <div className="client-info-row">
    <div className="client-image-container team-image-container">
      <img src={panpan} alt="Panpan Lin" />
    </div>
    <div className="client-info">
      <h3 className="client-name">Panpan Lin</h3>
      <p className="client-subtitle">
        Advisory Software Engineer at IBM | Co-organiser of Dublin Open Source Meetup
      </p>
    </div>
  </div>
</motion.div>

          {/* Our Team Section */}
          <motion.div
            className="about-section team-section"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 1, delay: 0.4 }}
          >
            <h2 className="section-title">Our Team</h2>

            {/* Third Years */}
            <h3 className="team-year-title">Third Years</h3>
            <div className="team-row">
              <div className="team-member">
                <div className="team-image-container">
                  <img src={conor} alt="Conor" />
                </div>
                <p className="member-name">Conor Daly</p>
                <p className="member-role">Project Lead</p>
                <p className="member-role">Product Owner</p>
              </div>

              <div className="team-member">
                <div className="team-image-container">
                  <img src={henry} alt="Henry" />
                </div>
                <p className="member-name">Henry Synnott</p>
                <p className="member-role">Backend Team Lead</p>
              </div>

              <div className="team-member">
                <div className="team-image-container">
                  <img src={jialin} alt="Jialin" />
                </div>
                <p className="member-name">Jialin Liu</p>
                <p className="member-role">Frontend Team Lead</p>
              </div>

              <div className="team-member">
                <div className="team-image-container">
                  <img src={ted} alt="Ted" />
                </div>
                <p className="member-name">Edward Corry</p>
                <p className="member-role">Documentation Lead</p>
                <p className="member-role">Backend Team Member</p>
              </div>
            </div>

            {/* Second Years */}
            <h3 className="team-year-title">Second Years</h3>
            <div className="team-row">
              <div className="team-member">
                <div className="team-image-container">
                  <img src={bhudhav} alt="Bhudhav" />
                </div>
                <p className="member-name">Bhudhav Singh</p>
                <p className="member-role">Backend Team Member</p>
                <p className="member-role">Social Media Manager</p>
              </div>

              <div className="team-member">
                <div className="team-image-container">
                  <img src={liam} alt="Liam" />
                </div>
                <p className="member-name">Liam Power</p>
                <p className="member-role">Backend Team Member</p>
              </div>

              <div className="team-member">
                <div className="team-image-container">
                  <img src={isabelle} alt="Isabelle" />
                </div>
                <p className="member-name">Yiyue Xiao</p>
                <p className="member-role">Frontend Team Member</p>
              </div>

              <div className="team-member">
                <div className="team-image-container">
                  <img src={jake} alt="Jake" className="jake-img" />
                </div>
                <p className="member-name">Jake Brennan</p>
                <p className="member-role">Backend Team Member</p>
              </div>
            </div>
          </motion.div>
        </main>

        <footer className="about-footer">
          <p>© 2025 Group 8 - Particle | IBM Project</p>
        </footer>
      </div>
    </Theme>
  );
};

export default AboutPage;
