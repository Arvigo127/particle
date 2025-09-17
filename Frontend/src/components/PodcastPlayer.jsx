import React, { useState, useRef, useEffect } from "react";
import "./PodcastPlayer.css";
import radioIcon from "../assets/radio.svg";
import DownloadButton from "../components/DownloadButton";
import skipBack from "../assets/skip-back.svg";
import skipForward from "../assets/skip-forward.svg";
import playIcon from "../assets/play.svg";
import pauseIcon from "../assets/pause.svg";

const PodcastPlayer = ({ audioSrc }) => {
  const audioRef = useRef(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);

  useEffect(() => {
    if (!audioSrc) {
      setIsPlaying(false);
      setCurrentTime(0);
      if (audioRef.current) {
        audioRef.current.pause();
        audioRef.current.currentTime = 0;
      }
    }
  }, [audioSrc]);

  const togglePlay = () => {
    if (!audioRef.current || !audioSrc) return; 
    if (isPlaying) {
      audioRef.current.pause();
    } else {
      audioRef.current
        .play()
        .catch((error) => console.error("⚠️ Audio play error:", error));
    }
    setIsPlaying(!isPlaying);
  };

  const handleTimeUpdate = () => {
    setCurrentTime(audioRef.current?.currentTime || 0);
  };

  const handleSeek = (event) => {
    if (!audioRef.current) return;
    const percentage = parseFloat(event.target.value); // 0-100
    const newTime = (percentage / 100) * audioRef.current.duration;
    audioRef.current.currentTime = newTime;
    setCurrentTime(newTime);
  };

  return (
    <div className="podcast-player">
      <div className="left-section">
        <img src={radioIcon} alt="Podcast Icon" className="radio-icon" />
      </div>
      <div className="right-section">
        <h2 className="podcast-title">Generated Podcast</h2>
        <div className="controls">
          <button
            className="control-button"
            onClick={() => {
              if (audioRef.current) {
                audioRef.current.currentTime -= 10;
              }
            }}
            disabled={!audioSrc} 
          >
            <img src={skipBack} alt="Skip Back" className="control-icon-2" />
          </button>
          <button
            className="play-button"
            onClick={togglePlay}
            disabled={!audioSrc} 
          >
            <img
              src={isPlaying ? pauseIcon : playIcon}
              alt={isPlaying ? "Pause" : "Play"}
              className="control-icon"
            />
          </button>
          <button
            className="control-button"
            onClick={() => {
              if (audioRef.current) {
                audioRef.current.currentTime += 10;
              }
            }}
            disabled={!audioSrc} 
          >
            <img src={skipForward} alt="Skip Forward" className="control-icon-2" />
          </button>
        </div>

        <input
          type="range"
          className="progress-bar"
          min="0"
          max="100"
          value={
            audioRef.current?.duration
              ? (currentTime / audioRef.current.duration) * 100
              : 0
          }
          onChange={handleSeek}
          disabled={!audioSrc} 
        />

        {audioSrc && (
          <div className="download-section">
            <DownloadButton downloadLink={audioSrc} fileName="GeneratedPodcast.mp3" />
          </div>
        )}
      </div>

      <audio
        ref={audioRef}
        src={audioSrc}
        onTimeUpdate={handleTimeUpdate}
        onEnded={() => setIsPlaying(false)}
      />
    </div>
  );
};

export default PodcastPlayer;
