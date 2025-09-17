import React from "react";

const AnimatedLogo = ({ startColor = "#2DD4BF", endColor = "#0EA5E9", gradientId = "logo-gradient" }) => {
  return (
    <svg width="50" height="50" viewBox="0 0 100 80" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id={gradientId} x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stopColor={startColor} />
          <stop offset="100%" stopColor={endColor} />
        </linearGradient>
      </defs>

      {/* Middle */}
      <rect x="48" y="10" width="4" height="60" rx="1" fill={`url(#${gradientId})`}>
        <animate attributeName="height" values="60;45;60" dur="1.8s" repeatCount="indefinite" />
        <animate attributeName="y" values="10;17.5;10" dur="1.8s" repeatCount="indefinite" />
      </rect>

      {/* Inner */}
      <rect x="39" y="20" width="4" height="40" rx="1" fill={`url(#${gradientId})`}>
        <animate attributeName="height" values="40;28;40" dur="1.6s" repeatCount="indefinite" begin="0.1s" />
        <animate attributeName="y" values="20;26;20" dur="1.6s" repeatCount="indefinite" begin="0.1s" />
      </rect>

      <rect x="57" y="20" width="4" height="40" rx="1" fill={`url(#${gradientId})`}>
        <animate attributeName="height" values="40;28;40" dur="1.7s" repeatCount="indefinite" begin="0.15s" />
        <animate attributeName="y" values="20;26;20" dur="1.7s" repeatCount="indefinite" begin="0.15s" />
      </rect>

      {/* Outer */}
      <rect x="30" y="25" width="4" height="30" rx="1" fill={`url(#${gradientId})`}>
        <animate attributeName="height" values="30;18;30" dur="1.5s" repeatCount="indefinite" begin="0.2s" />
        <animate attributeName="y" values="25;31;25" dur="1.5s" repeatCount="indefinite" begin="0.2s" />
      </rect>

      <rect x="66" y="25" width="4" height="30" rx="1" fill={`url(#${gradientId})`}>
        <animate attributeName="height" values="30;18;30" dur="1.4s" repeatCount="indefinite" begin="0.25s" />
        <animate attributeName="y" values="25;31;25" dur="1.4s" repeatCount="indefinite" begin="0.25s" />
      </rect>

      {/* Outermost */}
      <rect x="21" y="30" width="4" height="20" rx="1" fill={`url(#${gradientId})`}>
        <animate attributeName="height" values="20;10;20" dur="1.3s" repeatCount="indefinite" begin="0.3s" />
        <animate attributeName="y" values="30;35;30" dur="1.3s" repeatCount="indefinite" begin="0.3s" />
      </rect>

      <rect x="75" y="30" width="4" height="20" rx="1" fill={`url(#${gradientId})`}>
        <animate attributeName="height" values="20;10;20" dur="1.2s" repeatCount="indefinite" begin="0.35s" />
        <animate attributeName="y" values="30;35;30" dur="1.2s" repeatCount="indefinite" begin="0.35s" />
      </rect>
    </svg>
  );
};

export default AnimatedLogo;
