import React, { useState } from "react";
import "./FileUploader.css";

const FileUploader = ({ fileContent, setFileContent }) => {

  const handleDragOver = (e) => {
    e.preventDefault();
  };

  const handleDrop = (e) => {
    e.preventDefault();
    const droppedFiles = Array.from(e.dataTransfer.files);
    processFiles(droppedFiles);
  };

  const handleFileSelect = (e) => {
    const selectedFiles = Array.from(e.target.files);
    processFiles(selectedFiles);
  };

  // Process files: update local state and read file content
  const processFiles = (selectedFiles) => {
    setFileContent((prevFiles) => [...prevFiles, ...selectedFiles]);
  };

  const removeFile = (fileName) => {
    setFileContent((prevFiles) => prevFiles.filter((file) => file.name !== fileName));
  };

  return (
    <div className="shared-container">
      <div
        className={`file-uploader-container ${fileContent.length === 0 ? "no-files" : ""}`}
        onDragOver={handleDragOver}
        onDrop={handleDrop}
      >
        {fileContent.length === 0 ? (
          <>
            <p className="file-uploader-description">
              Max file size is 500 KB. Supported file types are .docx and .pdf.
            </p>
            <label htmlFor="file-upload" className="file-uploader-dropzone">
              Drag and drop files here or <span>click to upload</span>
            </label>
          </>
        ) : (
          <ul className="file-list">
            {fileContent.map((file) => (
              <li key={file.name} className="file-item">
                <span className="file-name">{file.name}</span>
                <button className="remove-file" onClick={() => removeFile(file.name)}>
                  ✕
                </button>
              </li>
            ))}
          </ul>
        )}
        <input
          id="file-upload"
          type="file"
          accept=".docx, .pdf"  // Adjust accepted types as needed
          multiple
          onChange={handleFileSelect}
          style={{ display: "none" }}
        />
      </div>
    </div>
  );
};

export default FileUploader;
