import React from 'react'

interface SmartyCropLogoProps {
  className?: string
  size?: number
}

export function SmartyCropLogo({ className = "", size = 24 }: SmartyCropLogoProps) {
  return (
    <svg 
      width={size} 
      height={size} 
      viewBox="0 0 32 32" 
      className={className}
      xmlns="http://www.w3.org/2000/svg"
    >
      <defs>
        <linearGradient id={`gradient-${size}`} x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" style={{stopColor: '#6366F1', stopOpacity: 1}} />
          <stop offset="100%" style={{stopColor: '#8B5CF6', stopOpacity: 1}} />
        </linearGradient>
      </defs>
      <rect width="32" height="32" rx="8" fill={`url(#gradient-${size})`} />
      <path d="M16 8 L24 12 L24 20 L16 24 L8 20 L8 12 Z" fill="white" opacity="0.9"/>
      <circle cx="16" cy="16" r="3" fill={`url(#gradient-${size})`} />
    </svg>
  )
}