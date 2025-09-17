import React, { useState, useEffect, useRef } from "react";
import { Document, Page, pdfjs } from "react-pdf";
import { InlineNotification, Tile, Tag, Loading } from "@carbon/react";
import DownloadButton from "../components/DownloadButton";
import "./ArticleDisplay.css";

pdfjs.GlobalWorkerOptions.workerSrc = '/pdf.worker.min.js';

const ArticleDisplay = ({ article, isGreenMode }) => {
  const containerRef = useRef(null);
  const [pdfUrl, setPdfUrl] = useState(null);
  const [numPages, setNumPages] = useState(null);
  const [containerWidth, setContainerWidth] = useState(600);

  const [error, setError] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    if (!article) {
      setPdfUrl(null);
      setNumPages(null);
      setError(null);
      return;
    }

    let urlCandidate = article;

    if (typeof article === "object" && article.url) {
      urlCandidate = article.url;
    }

    else if (typeof article === "string" && article.includes('"url"')) {
      try {
        const parsed = JSON.parse(article);
        if (parsed.url) {
          urlCandidate = parsed.url;
        }
      } catch (e) {
        console.log("Failed to parse article JSON:", e);
      }
    }

    if (typeof urlCandidate === "string" && urlCandidate.startsWith("http")) {
      setPdfUrl(urlCandidate);
    } else {
      setPdfUrl(null);
    }

    setNumPages(null);
    setError(null);
  }, [article]);

  const onDocumentLoadSuccess = (pdf) => {
    setNumPages(pdf.numPages);
    setIsLoading(false);
  };

  const onDocumentLoadError = (err) => {
    console.error("Failed to load PDF:", err);
    setError("Failed to load PDF content. Please try again.");
    setIsLoading(false);
  };

  const onDocumentLoadStart = () => {
    setIsLoading(true);
    setError(null);
  };

  useEffect(() => {
    const handleResize = () => {
      if (containerRef.current) {
        const width = containerRef.current.offsetWidth;
        setContainerWidth(width);
      }
    };
    handleResize();

    const resizeObserver = new ResizeObserver(handleResize);
    if (containerRef.current) {
      resizeObserver.observe(containerRef.current);
    }

    return () => {
      if (containerRef.current) {
        resizeObserver.unobserve(containerRef.current);
      }
    };
  }, []);

  const handleDownloadPdf = () => {
    if (pdfUrl) {
      window.open(pdfUrl, "_blank");
    }
  };

  return (
    <div className="article-display">
      <div className="article-header">
        <Tag
          type="blue"
          style={{
            color: isGreenMode ? "#0e6027" : "#0043ce",
            fontSize: "1.05rem",
            fontWeight: "500",
            background: "none",
            display: "flex",
            margin: "0.5rem",
          }}
        >
          Generated Article
        </Tag>
      </div>

      <Tile className="article-content" ref={containerRef}>
        {isLoading && (
          <Loading description="Loading PDF content..." withOverlay={false} />
        )}

        {error && (
          <InlineNotification
            kind="error"
            title="Error"
            subtitle={error}
            onClose={() => setError(null)}
          />
        )}

        {!article && (
          <p className="placeholder">
            Article will appear here after it is generated.
          </p>
        )}

        {pdfUrl && !error && (
          <Document
            file={pdfUrl}
            onLoadStart={onDocumentLoadStart}
            onLoadSuccess={onDocumentLoadSuccess}
            onLoadError={onDocumentLoadError}
          >
            {Array.from(new Array(numPages), (_, index) => (
              <Page 
                key={index}
                pageNumber={index + 1}
                width={containerWidth - 40}
                renderTextLayer={false}
              />
            ))}
          </Document>
        )}
      </Tile>

      {pdfUrl && (
        <DownloadButton onClick={handleDownloadPdf} fileName="GeneratedArticle.pdf" />
      )}
    </div>
  );
};

export default ArticleDisplay;
