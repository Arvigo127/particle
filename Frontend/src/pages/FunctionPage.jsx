import React, { useState } from "react";
import ContentSwitcher from "../components/ContentSwitcher";
import Header from "../components/Header";
import ArticleDisplay from "../components/ArticleDisplay";
import HistorySidebar from "../components/HistorySidebar";
import PodcastPlayer from "../components/PodcastPlayer";
import CarbonTracker from "../components/CarbonTracker";
import "./FunctionPage.css";

const FunctionPage = ({ setCurrentPage, setIsAuthenticated }) => {
  const [article, setArticle] = useState("");
  const [podcastAudio, setPodcastAudio] = useState("");
  const [knowledgeBaseGenerated, setKnowledgeBaseGenerated] = useState(false);
  const [isFromHistory, setIsFromHistory] = useState(false);

  // The numeric ID of the master article returned by the server
  const [masterArticleId, setMasterArticleId] = useState(null);
  const [isKbReady, setIsKbReady] = useState(false);
  const [kbStatusMsg, setKbStatusMsg] = useState("");

  // Fact/Web check toggles
  const [factCheck, setFactCheck] = useState(false);     
  const [webSearch, setWebSearch] = useState(false); 

  // File or text content
  const [fileContent, setFileContent] = useState("");
  const [textContent, setTextContent] = useState("");

  // Model selection (["ChatGPT", "WatsonX", "DeepSeek"])
  const [model, setModel] = useState("ChatGPT");

  // "documents" or "text"
  const [activeView, setActiveView] = useState("text");

  // Green Mode
  const [isGreenMode, setIsGreenMode] = useState(false);
  // Dark Mode
  const [isDarkMode, setIsDarkMode] = useState(false);

  const [carbonSaved, setCarbonSaved] = useState(0);
  const [totalEmissions, setTotalEmissions] = useState(0);
  const [lastEmissions, setLastEmissions] = useState(0);

  const handleGreenModeToggle = () => {
    setIsDarkMode(false);
    setIsGreenMode(prev => !prev);
  };

 const handleJobSuccess = (emissionsKg) => {
    const emissionsGrams = emissionsKg * 1000;
    setTotalEmissions(prev => prev + emissionsGrams);
    setLastEmissions(emissionsGrams);
  };

    const handleDarkModeToggle = () => {
      setIsGreenMode(false);
      setIsDarkMode((prev) => !prev);
    };

  // Sidebar
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const [notification, setNotification] = useState("");

    const showNotification = (message) => {
        setNotification(message);
        setTimeout(() => {
            setNotification("");
        }, 3000); 
    };

  // Logout
  const handleLogout = () => {
    setIsAuthenticated(false);
    localStorage.removeItem("isAuthenticated");
    setCurrentPage("home");
  };

  // Helper to pick content
  const getUserPrompt = () => {
    return activeView === "documents" ? fileContent : textContent;
  };

  /**
   * 1) Generate Master Article (/generate => poll => set ID)
   */
  const handleGenerateMasterArticle = async () => {
    setKbStatusMsg("Generating Knowledge Base...");
    setIsKbReady(false);
    setMasterArticleId(null);

    const prompt = getUserPrompt().trim();
    if (!prompt) {
      alert(
        activeView === "documents"
          ? "File content is empty!"
          : "Please enter some text first!"
      );
      setKbStatusMsg("");
      return;
    }

    const allowedModels = ["ChatGPT", "WatsonX", "DeepSeek"];
    const finalModel = allowedModels.includes(model) ? model : "ChatGPT";

    const formData = new FormData();

    formData.append("model", finalModel);
    formData.append("user_prompt", prompt);
    formData.append("fact_check", factCheck ? "true" : "false");
    formData.append("web_search", webSearch ? "true" : "false");
    formData.append("green_mode", isGreenMode ? "true" : "false");

    if (fileContent.length != 0) {
      fileContent.forEach((file, index) => {
        formData.append("files", file);
      });
    }

    try {
      const res = await fetch("/api/generate", {
        method: "POST",
        credentials: "include",
        body: formData
      });
      const data = await res.json();

      if (!data.success) {
        if (data.message === "No token provided" || data.message === "Invalid token provided.") {
          alert("Session expired or invalid. Please log in again.");
          handleLogout();
          return;
        }
        alert("Error: " + JSON.stringify(data.message));
        setKbStatusMsg("");
        return;
      }

      // Start polling
      await pollStatusForMasterArticle();
      setIsKbReady(true);
      setKbStatusMsg("Knowledge base successfully generated");

      // Reset fact/web toggles
      setFactCheck(false);
      setWebSearch(false);

    } catch (err) {
      console.error("Error generating Master Article:", err);
      setKbStatusMsg("Failed to generate Knowledge Base");
    }
  };

  // 2) Poll main-article generation
  const pollStatusForMasterArticle = () => {
    return new Promise((resolve, reject) => {
      const interval = setInterval(async () => {
        try {
          const res = await fetch("/api/get_status", {
            method: "GET",
            credentials: "include",
          });
          const data = await res.json();

          if (!data.success) {
            if (data.message === "No token provided" || data.message === "Invalid token provided.") {
              alert("Session expired or invalid. Please log in again.");
              clearInterval(interval);
              handleLogout();
              reject(new Error(data.message));
              return;
            }

            if (data.message === "Nothing in progress" || data.message === "Job not found") {
              clearInterval(interval);
              reject(new Error(data.message));
              return;
            }

            if (data.status) {
              setKbStatusMsg(`Generating Knowledge Base: ${data.status}`);
            }
            return;
          }

          // success = true => done
          clearInterval(interval);
          console.log("Master article generation result:", data.message);
          if (data.message.emissions) {
            handleJobSuccess(data.message.emissions); 
          }
          // Save the ID
          setMasterArticleId(data.message.id);
          resolve(data.message);
        } catch (err) {
          clearInterval(interval);
          reject(err);
        }
      }, 1000);
    });
  };

  /**
   * 3) pollStatusForContent => used for article or podcast transformations
   */
  const pollStatusForContent = (contentType) => {
    return new Promise((resolve, reject) => {
      const interval = setInterval(async () => {
        try {
          const res = await fetch("/api/get_status", {
            method: "GET",
            credentials: "include",
          });
          const data = await res.json();

          if (!data.success) {
            if (data.message === "No token provided" || data.message === "Invalid token provided.") {
              alert("Session expired or invalid. Please log in again.");
              clearInterval(interval);
              handleLogout();
              reject(new Error(data.message));
              return;
            }

            if (data.message === "Nothing in progress" || data.message === "Job not found") {
              clearInterval(interval);
              reject(new Error(data.message));
              return;
            }
          }
            // In-progress => update kbStatusMsg
            if (data.status) {
                setKbStatusMsg(`Generating ${contentType}: ${data.status}`);
            }

          // success => content generation done
          if (data.success) {
            clearInterval(interval);
            setKbStatusMsg(`${contentType} generation complete`);
            if (contentType === "article") {
              setArticle(data.message.url || data.message);
            } else {
              setPodcastAudio(data.message.url || data.message);
            }
            if (data.message.emissions) {
              handleJobSuccess(data.message.emissions); 
            }
            resolve(data.message);
          }
        } catch (err) {
          clearInterval(interval);
          reject(err);
        }
      }, 1000);
    });
  };

  /**
   * 4) handleLoadKbAndGetContent => calls /load_kb => /get_content => poll
   */
  const handleLoadKbAndGetContent = async (type, format) => {
    if (!isKbReady || !masterArticleId) {
      alert("Please generate Knowledge Base first!");
      return;
    }
    if (type === "article") {
      setArticle("");
    } else {
      setPodcastAudio("");
    }

    try {
      const loadUrl = new URL("/api/load_kb", window.location.origin);
      loadUrl.searchParams.append("main_article_id", masterArticleId);
      loadUrl.searchParams.append("green_mode", isGreenMode ? "true" : "false");

      let res = await fetch(loadUrl, { method: "GET", credentials: "include" });
      let data = await res.json();

      if (data.success && data.emissions) {
        handleJobSuccess(data.emissions);
      }

      if (!data.success) {
        if (data.message === "No token provided" || data.message === "Invalid token provided.") {
          alert("Session expired or invalid. Please log in again.");
          handleLogout();
          return;
        }
        return alert("Failed to load KB: " + JSON.stringify(data.message));
      }

      // next => get_content
      const contentUrl = new URL("/api/get_content", window.location.origin);
      contentUrl.searchParams.append("type", type);   // "article" or "podcast"
      contentUrl.searchParams.append("format", format); 
      contentUrl.searchParams.append("model", model);
      contentUrl.searchParams.append("green_mode", isGreenMode ? "true" : "false");

      res = await fetch(contentUrl, { method: "GET", credentials: "include" });
      data = await res.json();

      if (data.message === "began generation") {
        await pollStatusForContent(type);
        return;
      }

      if (!data.success) {
        if (data.message === "No token provided" || data.message === "Invalid token provided.") {
          alert("Session expired or invalid. Please log in again.");
          handleLogout();
          return;
        }
        return alert("Failed to get content: " + JSON.stringify(data.message));
      }

      // content is ready
      if (type === "article") {
        setArticle(data.url || data.message);
      } else {
        setPodcastAudio(data.url || data.message);
      }
      if (data.emissions) {
        handleJobSuccess(data.emissions);
      }
    } catch (err) {
      console.error("Error in handleLoadKbAndGetContent:", err);
      alert("Failed to get final content. Check console for details.");
    }
  };

  /**
   * 5) handleHistorySelect => user picks existing KB => load + reset content
   */
  const handleHistorySelect = async (selectedId, nickname, loadedPrompt) => {
    console.log(`FunctionPage: ID = ${selectedId}, Prompt = ${loadedPrompt}`);
    setArticle("");
    setPodcastAudio("");
    setMasterArticleId(selectedId);
    setIsKbReady(true);

    setKnowledgeBaseGenerated(true);

    const newText = loadedPrompt || nickname;
    showNotification(`Knowledge base "${nickname}" loaded successfully`);
    setTextContent(""); 
    setTextContent(newText);

    setKbStatusMsg(newText);

    setArticle("");
    setPodcastAudio("");
    setIsFromHistory(true);
  };

  const handleBackButton = () => {
    // Clear the entire knowledge base state
    setKnowledgeBaseGenerated(false);
    setIsKbReady(false);
    setKbStatusMsg("");

    // Clear text and file content so the user can re-enter
    setTextContent("");
    setFileContent("");

    // Clear generated content in the article display and podcast player
    setArticle("");
    setPodcastAudio("");

     setModel("ChatGPT");
    setFactCheck(false);
    setWebSearch(false);
    setIsFromHistory(false);
  };

  return (
    <div className={`function-page ${isGreenMode ? "function-page-green" : ""}
    ${isDarkMode ? "function-page-dark" : ""}`}>
      <main>
      {isGreenMode && (
    <CarbonTracker
        isGreenMode={isGreenMode}
        totalEmissions={totalEmissions} 
        lastEmissions={lastEmissions}
      />
  )}
        <Header
          setCurrentPage={setCurrentPage}
          setIsSidebarOpen={setIsSidebarOpen}
          onLogout={handleLogout}
          isDarkMode={isDarkMode}
          isGreenMode={isGreenMode} 
          onDarkModeToggle={handleDarkModeToggle}
        />
      {notification && <div className="notification">{notification}</div>}
        <div className="main-container">
          <div className="left-container">
            <ContentSwitcher
              factCheck={factCheck}
              setFactCheck={setFactCheck}
              webSearch={webSearch}
              setWebSearch={setWebSearch}
              isGreenMode={isGreenMode}
              setKbStatusMsg={setKbStatusMsg} 
              onGreenModeToggle={handleGreenModeToggle}
              onGenerateMasterArticle={handleGenerateMasterArticle}
              onLoadKbAndGetContent={handleLoadKbAndGetContent}
              isKbReady={isKbReady}
              knowledgeBaseGenerated={knowledgeBaseGenerated}
              setKnowledgeBaseGenerated={setKnowledgeBaseGenerated}
              kbStatusMsg={kbStatusMsg}
              fileContent={fileContent}
              setFileContent={setFileContent}
              setTextContent={setTextContent}
              model={model}
              onModelChange={setModel}
              activeView={activeView}
              onActiveViewChange={setActiveView}
              text={textContent}
              onBack={handleBackButton}
              setText={setTextContent}
              setPodcastAudio={setPodcastAudio}
              setArticle={setArticle}
              isFromHistory={isFromHistory}
              carbonSaved={carbonSaved} 
            />

         <PodcastPlayer audioSrc={podcastAudio} />
          </div>

          <ArticleDisplay article={article} 
          carbonSaved={carbonSaved} 
          isGreenMode={isGreenMode} />

        </div>
      </main>

      <HistorySidebar
        isOpen={isSidebarOpen}
        setIsOpen={setIsSidebarOpen}
        onLogout={handleLogout}
        onHistorySelect={handleHistorySelect}
      />
    </div>
  );
};

export default FunctionPage;
