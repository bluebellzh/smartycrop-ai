import React from "react";

interface PointsIconProps {
  className?: string;
}

export function PointsIcon({ className = "w-4 h-4" }: PointsIconProps) {
  // Create a unique ID for each instance to avoid gradient conflicts
  const gradientId = `points-gradient-${Math.random().toString(36).substr(2, 9)}`;
  
  return (
    <svg 
      className={className} 
      viewBox="0 0 32 32" 
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
    >
      <defs>
        <linearGradient id={gradientId} x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" style={{stopColor: '#6366F1', stopOpacity: 1}} />
          <stop offset="100%" style={{stopColor: '#8B5CF6', stopOpacity: 1}} />
        </linearGradient>
      </defs>
      {/* Rounded square background */}
      <rect width="32" height="32" rx="8" fill={`url(#${gradientId})`} />
      {/* Hexagon shape */}
      <path d="M16 8 L24 12 L24 20 L16 24 L8 20 L8 12 Z" fill="white" opacity="0.9"/>
      {/* Center circle */}
      <circle cx="16" cy="16" r="3" fill={`url(#${gradientId})`} />
    </svg>
  );
}