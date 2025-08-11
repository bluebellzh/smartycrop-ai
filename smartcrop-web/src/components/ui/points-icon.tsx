import React from "react";

interface PointsIconProps {
  className?: string;
}

export function PointsIcon({ className = "w-4 h-4" }: PointsIconProps) {
  return (
    <svg 
      className={className} 
      viewBox="0 0 20 20" 
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
    >
      {/* Outer circle */}
      <circle 
        cx="10" 
        cy="10" 
        r="8.5" 
        stroke="currentColor" 
        strokeWidth="1.5"
        opacity="0.3"
      />
      {/* Inner circle with gradient effect */}
      <circle 
        cx="10" 
        cy="10" 
        r="6" 
        fill="currentColor"
        opacity="0.1"
      />
      {/* S-shaped coin symbol */}
      <path 
        d="M12.5 7C12.5 5.9 11.5 5.5 10 5.5S7.5 5.9 7.5 7C7.5 8.1 8.5 8.5 10 8.5C11.5 8.5 12.5 9 12.5 10.5C12.5 11.6 11.5 12.5 10 12.5S7.5 11.6 7.5 10.5" 
        stroke="currentColor" 
        strokeWidth="1.5" 
        strokeLinecap="round"
        fill="none"
      />
      {/* Vertical lines for dollar/credit symbol */}
      <line 
        x1="10" 
        y1="4" 
        x2="10" 
        y2="6" 
        stroke="currentColor" 
        strokeWidth="1.5" 
        strokeLinecap="round"
        opacity="0.6"
      />
      <line 
        x1="10" 
        y1="14" 
        x2="10" 
        y2="16" 
        stroke="currentColor" 
        strokeWidth="1.5" 
        strokeLinecap="round"
        opacity="0.6"
      />
    </svg>
  );
}