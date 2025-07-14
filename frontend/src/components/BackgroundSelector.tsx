import React, { useState } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/Card'
import { Button } from './ui/Button'
import { Check, Palette } from 'lucide-react'
import { cn } from '@/lib/utils'

interface BackgroundSelectorProps {
  selected: string
  onChange: (color: string) => void
}

const backgroundPresets = [
  { name: 'White', value: '#FFFFFF', label: 'white' },
  { name: 'Blue', value: '#438EDB', label: 'blue' },
  { name: 'Red', value: '#C41E3A', label: 'red' },
  { name: 'Gray', value: '#A8A8A8', label: 'gray' },
]

export const BackgroundSelector: React.FC<BackgroundSelectorProps> = ({ 
  selected, 
  onChange 
}) => {
  const [showColorPicker, setShowColorPicker] = useState(false)
  const [customColor, setCustomColor] = useState(selected)

  const handleCustomColorChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const color = e.target.value
    setCustomColor(color)
    onChange(color)
  }


  return (
    <Card className="w-full">
      <CardHeader>
        <CardTitle className="text-lg flex items-center gap-2">
          <Palette className="h-5 w-5" />
          Select Background Color
        </CardTitle>
        <CardDescription>
          Choose a background color for your image
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
          {backgroundPresets.map((preset) => (
            <button
              key={preset.value}
              onClick={() => {
                onChange(preset.value)
                setShowColorPicker(false)
              }}
              className={cn(
                "relative p-4 rounded-lg border-2 transition-all",
                "hover:scale-105 hover:shadow-md",
                "focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2",
                selected === preset.value ? (
                  "border-primary shadow-sm"
                ) : (
                  "border-gray-200 hover:border-gray-300"
                )
              )}
            >
              <div className="space-y-2">
                <div 
                  className="w-full h-16 rounded border border-gray-200"
                  style={{ backgroundColor: preset.value }}
                />
                <span className="text-sm font-medium block">
                  {preset.name}
                </span>
              </div>
              {selected === preset.value && (
                <div className="absolute top-2 right-2 bg-primary text-white rounded-full p-1">
                  <Check className="w-3 h-3" />
                </div>
              )}
            </button>
          ))}
        </div>

        <div className="pt-4 border-t">
          <Button
            variant={showColorPicker ? "default" : "outline"}
            onClick={() => setShowColorPicker(!showColorPicker)}
            className="w-full"
          >
            {showColorPicker ? "Hide" : "Show"} Custom Color Picker
          </Button>
          
          {showColorPicker && (
            <div className="mt-4 space-y-4">
              <div className="flex items-center gap-4">
                <input
                  type="color"
                  value={customColor}
                  onChange={handleCustomColorChange}
                  className="h-12 w-12 rounded cursor-pointer"
                />
                <input
                  type="text"
                  value={customColor}
                  onChange={handleCustomColorChange}
                  className="flex-1 px-3 py-2 border rounded-md"
                  placeholder="#000000"
                />
              </div>
              <div 
                className="w-full h-20 rounded border-2 border-gray-200"
                style={{ backgroundColor: customColor }}
              />
            </div>
          )}
        </div>

        {/* Current selection display */}
        <div className="pt-4 border-t">
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-600">Current selection:</span>
            <div className="flex items-center gap-2">
              <div 
                className="w-6 h-6 rounded border border-gray-300"
                style={{ backgroundColor: selected }}
              />
              <span className="text-sm font-mono">{selected}</span>
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}