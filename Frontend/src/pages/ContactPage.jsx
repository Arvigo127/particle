// ContactPage.jsx
import React from "react";
import "./ContactPage.css";
import IbmParticleQr from "../assets/ibmparticle_qr.png"; // Example QR code

const ContactPage = () => {
  return (
    <div className="contact-page">
      <h2>Contact Us</h2>

      <div className="contact-info">
        <p>
          Follow us on Instagram: 
          <a 
            href="https://www.instagram.com/ibmparticle/" 
            target="_blank" 
            rel="noopener noreferrer"
          >
            @ibmparticle
          </a>
        </p>

        <div className="qr-container">
          <img src={IbmParticleQr} alt="IBM Particle QR" />
          <p>Scan the QR Code to visit our Instagram!</p>
        </div>
      </div>
    </div>
  );
};

export default ContactPage;
