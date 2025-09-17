import React, { useState, useEffect } from "react";
import "./ContentSwitcher.css";
import FileUploader from "../components/FileUploader";
import TextArea from "../components/TextArea";
import DocumentIcon from "../assets/document.svg";
import ChatIcon from "../assets/chat.svg";
import TransformButton from "../components/TransformButton";
import GreenIcon from "../assets/sustainability.svg";
import FeatureButtons from "../components/FeatureButtons"; 
import { ArrowRight } from "@carbon/icons-react";

const ContentSwitcher = ({
  factCheck,
  setFactCheck,
  webSearch,
  setWebSearch,
  isGreenMode,
  setKbStatusMsg, 
  isFromHistory, 
  onGreenModeToggle,
  onGenerateMasterArticle,
  onLoadKbAndGetContent,
  setPodcastAudio,
  setArticle,
  isKbReady,
  kbStatusMsg,
  fileContent,
  setFileContent,
  setTextContent,
  model,
  onModelChange,
  activeView,
  knowledgeBaseGenerated,
  setKnowledgeBaseGenerated,
  onBack,
  onActiveViewChange,
  text,
  setText,
}) => {
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [isGenerating, setIsGenerating] = useState(false);
  const [articleStyle, setArticleStyle] = useState("twitter");
  const [podcastStyle, setPodcastStyle] = useState("one-speaker");

  const [isGeneratingArticle, setIsGeneratingArticle] = useState(false);
  const [isGeneratingPodcast, setIsGeneratingPodcast] = useState(false);
  const [elapsedTime, setElapsedTime] = useState(0);

  const [articleDots, setArticleDots] = useState("");
  const [podcastDots, setPodcastDots] = useState("");

  useEffect(() => {
    if (isKbReady) {
      setKnowledgeBaseGenerated(true);
    }
  }, [isKbReady]);

  useEffect(() => {
    console.log("knowledgeBaseGenerated updated:", knowledgeBaseGenerated);
  }, [knowledgeBaseGenerated]);

  useEffect(() => {
    if (isGeneratingArticle) {
      const interval = setInterval(() => {
        setArticleDots(prev => (prev.length < 3 ? prev + "." : ""));
      }, 500);
      return () => {
        clearInterval(interval);
      };
    } else {
      setArticleDots(""); 
    }
  }, [isGeneratingArticle]);

  useEffect(() => {
    let timer;
    if (isGenerating || isGeneratingArticle || isGeneratingPodcast) {
      setElapsedTime(0);
      timer = setInterval(() => {
        setElapsedTime((prev) => prev + 1);
      }, 1000);
    }
    return () => clearInterval(timer);
  }, [isGenerating, isGeneratingArticle, isGeneratingPodcast]);
  
  useEffect(() => {
    if (isGeneratingPodcast) {
      const interval = setInterval(() => {
        setPodcastDots(prev => (prev.length < 3 ? prev + "." : ""));
      }, 500);
      return () => {
        clearInterval(interval);
      };
    } else {
      setPodcastDots("");
    }
  }, [isGeneratingPodcast]);

  const handleGenerateMasterArticle = async () => {
    const trimmedText = text.trim();
    if (!trimmedText) {
      alert("Please enter some text first!");
      return;
    }
    setIsGenerating(true);
    setIsModalOpen(true);

    await onGenerateMasterArticle();

    setIsGenerating(false);
  };

  const handleModalConfirm = () => {
    setIsModalOpen(false);
    setKnowledgeBaseGenerated(true);
  };

  const handleGenerateArticle = async () => {
    setArticle("");
    setKbStatusMsg(""); 
    setIsModalOpen(true);
    setIsGenerating(true);    
    setIsGeneratingArticle(true);
  
    try {
      await onLoadKbAndGetContent("article", articleStyle);
    } catch (error) {
      console.error("Error generating article:", error);
      setKbStatusMsg("Failed to generate article. Please try again.");
    } finally {
      setIsGenerating(false);
      setIsGeneratingArticle(false);
      setIsModalOpen(false);
    }
  };
  
  const handleGeneratePodcast = async () => {
    setPodcastAudio("");
    setKbStatusMsg(""); 
    setIsModalOpen(true);
    setIsGenerating(true); 
    setIsGeneratingPodcast(true);
  
    try {
      await onLoadKbAndGetContent("podcast", podcastStyle);
    } catch (error) {
      console.error("Error generating podcast:", error);
      setKbStatusMsg("Failed to generate podcast. Please try again.");
    } finally {
      setIsGenerating(false);
      setIsModalOpen(false);
      setIsGeneratingPodcast(false);
    }
  };

  return (
    <div className="content-switcher">
      {/* Switch documents/text */}
      <div className="switch-options">
        <button
          className={`switch-option ${activeView === "documents" ? "active" : ""}`}
          onClick={() => onActiveViewChange("documents")}
        >
          <img src={DocumentIcon} alt="Documents Icon" className="switch-icon" />
          Documents
        </button>
        <button
          className={`switch-option ${activeView === "text" ? "active" : ""}`}
          onClick={() => onActiveViewChange("text")}
        >
          <img src={ChatIcon} alt="Chat Icon" className="switch-icon" />
          Text
        </button>
      </div>

      <div className="content-area">
        {/* Title row */}
        <div className="title-row">
          <h2 className="content-title">
            {activeView === "documents" ? "Upload Files" : "Input Text"}
          </h2>
          <button
            className={`green-mode-button ${isGreenMode ? "active" : ""}`}
            onClick={onGreenModeToggle}
          >
            <img
              src={GreenIcon}
              alt="Green Icon"
              className={`green-icon ${isGreenMode ? "green-active" : ""}`}
            />
            Green Mode
          </button>
        </div>

        {/* If documents => FileUploader, else => TextArea + FeatureButtons */}
        {activeView === "documents" ? (
          <div className="file-upload-container">
            <FileUploader fileContent={fileContent} setFileContent={setFileContent} />
          </div>
        ) : (
          <TextArea text={text} setText={setText} readOnly={isFromHistory}/>
        )}
{kbStatusMsg && isKbReady && text.trim() === "" && !isModalOpen && (
  <div className="kb-status-message">
    {kbStatusMsg}
  </div>
)}


        {!knowledgeBaseGenerated && (
          <>
            <FeatureButtons
              text={text}
              factActive={factCheck}
              setFactActive={setFactCheck}
              webActive={webSearch}
              setWebActive={setWebSearch}
            />

            <div className="bottom-controls">
              <div className="left-side">
                <div className="model-selection-container">
                  <select
                    id="modelSelect"
                    className="model-select-styled"
                    value={model}
                    onChange={(e) => onModelChange(e.target.value)}
                  >
                    <option value="" disabled>Select Model</option>
                    <option value="ChatGPT">ChatGPT</option>
                    <option value="WatsonX">WatsonX</option>
                    <option value="DeepSeek">DeepSeek</option>
                  </select>
                </div>
              </div>

              <div className="right-side">
                <TransformButton onGenerateClick={handleGenerateMasterArticle} />
              </div>
            </div>
          </>
        )}

        {knowledgeBaseGenerated && (
          <>
            <div className="content-type-selection">
              <div className="content-type-option">
                <h3>Article Style</h3>
                <div className="style-selection">
                  <select
                    value={articleStyle}
                    onChange={(e) => setArticleStyle(e.target.value)}
                    className="style-select"
                  >
                    <option value="twitter">Twitter</option>
                    <option value="blog">Blog</option>
                  </select>

                  <button 
                    className="confirm-style-btn" 
                    onClick={handleGenerateArticle}
                    disabled={isGeneratingArticle} 
                  >
                    {isGeneratingArticle 
                      ? `Generating${articleDots}` 
                      : "Generate Article"
                    }
                  </button>
                </div>
              </div>
              
              <div className="content-type-option">
                <h3>Podcast Style</h3>
                <div className="style-selection">
                  <select
                    value={podcastStyle}
                    onChange={(e) => setPodcastStyle(e.target.value)}
                    className="style-select"
                  >
                    <option value="one-speaker">One Speaker</option>
                    <option value="two-speaker">Two Speakers</option>
                  </select>

                  <button 
                    className="confirm-style-btn" 
                    onClick={handleGeneratePodcast}
                    disabled={isGeneratingPodcast}
                  >
                    {isGeneratingPodcast 
                      ? `Generating${podcastDots}` 
                      : "Generate Podcast"
                    }
                  </button>
                </div>
              </div>
            </div>
            
            <div className="back-button-container">
              <button className="back-button" onClick={onBack}>
                ← Back
              </button>
            </div>
          </>
        )}

        {/* Modal for knowledge base generation */}
        {isModalOpen && (
          <div className="modal-overlay">
            <div className="modal-content">
              {isGenerating ? (
                <div className="modal-generating">
                  <p className="elapsed-time">
                  ⏱ Generating... You've been waiting {elapsedTime} seconds
                  </p>
                  <div className="spinner"></div>
                  <p>{kbStatusMsg}</p>
                </div>
              ) : (
                <div className="modal-style-selection">
                  <h2>Knowledge base successfully generated!</h2>
                  <div className="modal-buttons">
                    <button
                      onClick={handleModalConfirm}
                      className="confirm-btn"
                    >
                      Continue
                      <ArrowRight size={16} className="confirm-btn-c" />
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default ContentSwitcher;
