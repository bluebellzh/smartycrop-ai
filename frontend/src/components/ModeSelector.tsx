import React from 'react'
import { Grid3x3, User, Box, Palette, Shirt } from 'lucide-react'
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
    description: 'Extract icons from grid layouts'
  },
  { 
    id: ProcessingMode.PORTRAIT_REMOVAL, 
    icon: User, 
    label: 'Portrait Removal',
    description: 'Remove background from portraits'
  },
  { 
    id: ProcessingMode.OBJECT_SEGMENTATION, 
    icon: Box, 
    label: 'Object Segmentation',
    description: 'Extract objects from images'
  },
  { 
    id: ProcessingMode.BACKGROUND_REPLACE, 
    icon: Palette, 
    label: 'Background Replace',
    description: 'Replace image backgrounds'
  },
  { 
    id: ProcessingMode.VIRTUAL_TRYON, 
    icon: Shirt, 
    label: 'Virtual Try-On',
    description: 'Try on clothes virtually'
  }
]

export const ModeSelector: React.FC<ModeSelectorProps> = ({ mode, onChange }) => {
  return (
    <div className="w-full p-6">
      <h2 className="text-2xl font-semibold mb-6 text-center">Select Processing Mode</h2>
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-4">
        {modes.map(({ id, icon: Icon, label, description }) => (
          <button
            key={id}
            onClick={() => onChange(id)}
            className={cn(
              "relative p-6 rounded-xl border-2 transition-all duration-300",
              "hover:scale-105 hover:shadow-lg",
              "focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2",
              mode === id ? (
                "border-primary bg-primary/5 shadow-md"
              ) : (
                "border-gray-200 hover:border-gray-300 bg-white"
              )
            )}
          >
            <div className="flex flex-col items-center text-center space-y-3">
              <div className={cn(
                "p-4 rounded-lg transition-colors",
                mode === id ? "bg-primary/10" : "bg-gray-100"
              )}>
                <Icon className={cn(
                  "w-8 h-8",
                  mode === id ? "text-primary" : "text-gray-600"
                )} />
              </div>
              <div>
                <h3 className={cn(
                  "font-semibold text-sm md:text-base",
                  mode === id ? "text-primary" : "text-gray-900"
                )}>
                  {label}
                </h3>
                <p className="text-xs text-gray-500 mt-1 hidden md:block">
                  {description}
                </p>
              </div>
            </div>
            {mode === id && (
              <div className="absolute top-2 right-2">
                <div className="w-3 h-3 bg-primary rounded-full animate-pulse" />
              </div>
            )}
          </button>
        ))}
      </div>
    </div>
  )
}