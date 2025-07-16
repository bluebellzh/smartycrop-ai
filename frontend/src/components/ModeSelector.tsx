import React from 'react'
import { Grid3x3, User, Box } from 'lucide-react'
import { ProcessingMode } from '@/types'
import { cn } from '@/lib/utils'

interface ModeSelectorProps {
  mode: ProcessingMode
  onChange: (mode: ProcessingMode) => void
}

const modes = [
  { 
    id: ProcessingMode.ICON_EXTRACTION, 
    icon: Grid3x3, 
    label: 'Icon Extract',
    description: 'Extract icons from layouts',
    emoji: '🎯'
  },
  { 
    id: ProcessingMode.OBJECT_SEGMENTATION, 
    icon: Box, 
    label: 'Object Segmentation',
    description: 'Extract objects from images',
    emoji: '📦'
  },
  { 
    id: ProcessingMode.PORTRAIT_REMOVAL, 
    icon: User, 
    label: 'Portrait Removal',
    description: 'Remove portrait backgrounds',
    emoji: '👤'
  }
]

export const ModeSelector: React.FC<ModeSelectorProps> = ({ mode, onChange }) => {
  return (
    <div className="w-full max-w-4xl mx-auto p-6">
      <h1 className="text-3xl font-bold text-center mb-8 text-gray-900">
        Select Processing Mode
      </h1>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {modes.map(({ id, label, description, emoji }) => (
          <button
            key={id}
            onClick={() => onChange(id)}
            className={cn(
              "relative p-8 rounded-2xl transition-all duration-200",
              "hover:transform hover:-translate-y-1 hover:shadow-lg",
              "cursor-pointer flex flex-col items-center gap-4",
              "focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2",
              mode === id ? (
                "ring-2 ring-primary-500 bg-primary-50 shadow-md"
              ) : (
                "bg-white shadow-sm border border-gray-200 hover:border-gray-300"
              )
            )}
          >
            <span className="text-5xl mb-2">{emoji}</span>
            <h3 className={cn(
              "text-lg font-semibold",
              mode === id ? "text-primary-700" : "text-gray-900"
            )}>
              {label}
            </h3>
            <p className="text-sm text-gray-600 text-center">
              {description}
            </p>
            {mode === id && (
              <div className="absolute top-4 right-4">
                <div className="w-3 h-3 bg-primary-500 rounded-full animate-pulse" />
              </div>
            )}
          </button>
        ))}
      </div>
    </div>
  )
}