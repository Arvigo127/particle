import React from "react";
import "./TextArea.css";

const TextArea = ({ text, setText, readOnly }) => {
  return (
    <div className="text-area-container shared-container"> 

      <textarea
        id="text-area"
        className="text-area"
        placeholder="Enter your text here..."
        maxLength={255}
        value={text}
        readOnly={readOnly}
        onChange={(e) => setText(e.target.value)}
      />

<div className="text-area-footer">
        <span className="helper-text">Max 255 characters</span>
        <span className="char-count">{text.length}/255</span>
      </div>
    </div>
  );
};

export default TextArea;
