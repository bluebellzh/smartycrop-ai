import React, { useState, useRef } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/Card'
import { Button } from './ui/Button'
import { Check, Palette, Upload, Grid3x3 } from 'lucide-react'
import { cn } from '@/lib/utils'
import { useTranslation } from 'node_modules/react-i18next'
import type { BackgroundConfig } from '@/types'

interface BackgroundSelectorProps {
  selected: BackgroundConfig
  onChange: (config: BackgroundConfig) => void
  previewImageUrl?: string
}

const backgroundPresets = [
  { name: 'White', value: '#FFFFFF', label: 'white' },
  { name: 'Blue', value: '#438EDB', label: 'blue' },
  { name: 'Red', value: '#C41E3A', label: 'red' },
  { name: 'Gray', value: '#A8A8A8', label: 'gray' },
]

const patternPresets = [
  { name: 'Stripes', value: 'stripes', icon: '|||' },
  { name: 'Dots', value: 'dots', icon: '•••' },
  { name: 'Grid', value: 'grid', icon: '⋮⋮⋮' },
]

const gradientPresets = [
  { name: 'Vertical', value: 'vertical', start: '#667eea', end: '#764ba2' },
  { name: 'Horizontal', value: 'horizontal', start: '#f093fb', end: '#f5576c' },
  { name: 'Diagonal', value: 'diagonal', start: '#4facfe', end: '#00f2fe' },
]

export const BackgroundSelector: React.FC<BackgroundSelectorProps> = ({ 
  selected, 
  onChange,
  previewImageUrl
}) => {
  const { t } = useTranslation()
  const [activeTab, setActiveTab] = useState<'color' | 'gradient' | 'pattern' | 'image'>('color')
  const [showColorPicker, setShowColorPicker] = useState(false)
  const [customColor, setCustomColor] = useState(
    selected.type === 'color' ? selected.value : '#FFFFFF'
  )
  const [uploadedImageUrl, setUploadedImageUrl] = useState<string | null>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleCustomColorChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const color = e.target.value
    setCustomColor(color)
    onChange({ type: 'color', value: color })
  }

  const handlePatternSelect = (pattern: string) => {
    onChange({ 
      type: 'pattern', 
      patternType: pattern as 'stripes' | 'dots' | 'grid',
      patternColor: '#e0e0e0',
      patternSize: 20
    })
  }

  const handleImageUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) {
      const reader = new FileReader()
      reader.onload = (event) => {
        const imageUrl = event.target?.result as string
        setUploadedImageUrl(imageUrl)
        onChange({ 
          type: 'image', 
          imageFile: file,
          imageBlur: 0 
        })
      }
      reader.readAsDataURL(file)
    }
  }


  return (
    <Card className="w-full">
      <CardHeader>
        <CardTitle className="text-lg flex items-center gap-2">
          <Palette className="h-5 w-5" />
          {t('background.title', 'Select Background')}
        </CardTitle>
        <CardDescription>
          {t('background.description', 'Choose a color, pattern, or upload an image')}
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-6">
        {/* Tab Navigation */}
        <div className="flex gap-2 p-1 bg-muted rounded-lg">
          <Button
            variant={activeTab === 'color' ? 'default' : 'ghost'}
            size="sm"
            onClick={() => setActiveTab('color')}
            className="flex-1"
          >
            <Palette className="h-4 w-4 mr-2" />
            {t('background.colorTab', 'Color')}
          </Button>
          <Button
            variant={activeTab === 'gradient' ? 'default' : 'ghost'}
            size="sm"
            onClick={() => setActiveTab('gradient')}
            className="flex-1"
          >
            <Palette className="h-4 w-4 mr-2" />
            {t('background.gradientTab', 'Gradient')}
          </Button>
          <Button
            variant={activeTab === 'pattern' ? 'default' : 'ghost'}
            size="sm"
            onClick={() => setActiveTab('pattern')}
            className="flex-1"
          >
            <Grid3x3 className="h-4 w-4 mr-2" />
            {t('background.patternTab', 'Pattern')}
          </Button>
          <Button
            variant={activeTab === 'image' ? 'default' : 'ghost'}
            size="sm"
            onClick={() => setActiveTab('image')}
            className="flex-1"
          >
            <Upload className="h-4 w-4 mr-2" />
            {t('background.imageTab', 'Image')}
          </Button>
        </div>

        {/* Color Selection */}
        {activeTab === 'color' && (
          <div className="space-y-4">
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
          {backgroundPresets.map((preset) => (
            <button
              key={preset.value}
              onClick={() => {
                onChange({ type: 'color', value: preset.value })
                setShowColorPicker(false)
              }}
              className={cn(
                "relative p-4 rounded-lg border-2 transition-all",
                "hover:scale-105 hover:shadow-md",
                "focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2",
                (selected.type === 'color' && selected.value === preset.value) ? (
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
              {(selected.type === 'color' && selected.value === preset.value) && (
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
          </div>
        )}

        {/* Gradient Selection */}
        {activeTab === 'gradient' && (
          <div className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              {gradientPresets.map((gradient) => (
                <button
                  key={gradient.value}
                  onClick={() => onChange({
                    type: 'gradient',
                    gradientStart: gradient.start,
                    gradientEnd: gradient.end,
                    gradientDirection: gradient.value as 'vertical' | 'horizontal' | 'diagonal'
                  })}
                  className={cn(
                    "relative p-4 rounded-lg border-2 transition-all",
                    "hover:scale-105 hover:shadow-md",
                    "focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2",
                    (selected.type === 'gradient' && selected.gradientDirection === gradient.value) ? (
                      "border-primary shadow-sm"
                    ) : (
                      "border-gray-200 hover:border-gray-300"
                    )
                  )}
                >
                  <div className="space-y-2">
                    <div 
                      className="w-full h-16 rounded"
                      style={{
                        background: `linear-gradient(${
                          gradient.value === 'diagonal' ? '135deg' : 
                          gradient.value === 'horizontal' ? 'to right' : 
                          'to bottom'
                        }, ${gradient.start}, ${gradient.end})`
                      }}
                    />
                    <span className="text-sm font-medium block">
                      {gradient.name}
                    </span>
                  </div>
                  {(selected.type === 'gradient' && selected.gradientDirection === gradient.value) && (
                    <div className="absolute top-2 right-2 bg-primary text-white rounded-full p-1">
                      <Check className="w-3 h-3" />
                    </div>
                  )}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Pattern Selection */}
        {activeTab === 'pattern' && (
          <div className="space-y-4">
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              {patternPresets.map((pattern) => (
                <button
                  key={pattern.value}
                  onClick={() => handlePatternSelect(pattern.value)}
                  className={cn(
                    "relative p-4 rounded-lg border-2 transition-all",
                    "hover:scale-105 hover:shadow-md",
                    "focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2",
                    (selected.type === 'pattern' && selected.patternType === pattern.value) ? (
                      "border-primary shadow-sm"
                    ) : (
                      "border-gray-200 hover:border-gray-300"
                    )
                  )}
                >
                  <div className="space-y-2">
                    <div className="text-3xl font-mono text-center">
                      {pattern.icon}
                    </div>
                    <span className="text-sm font-medium block">
                      {pattern.name}
                    </span>
                  </div>
                  {(selected.type === 'pattern' && selected.value === pattern.value) && (
                    <div className="absolute top-2 right-2 bg-primary text-white rounded-full p-1">
                      <Check className="w-3 h-3" />
                    </div>
                  )}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Image Upload */}
        {activeTab === 'image' && (
          <div className="space-y-4">
            <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center">
              <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                onChange={handleImageUpload}
                className="hidden"
              />
              
              {uploadedImageUrl ? (
                <div className="space-y-4">
                  <img
                    src={uploadedImageUrl}
                    alt="Uploaded background"
                    className="max-h-40 mx-auto rounded"
                  />
                  <Button
                    variant="outline"
                    onClick={() => fileInputRef.current?.click()}
                  >
                    {t('background.changeImage', 'Change Image')}
                  </Button>
                </div>
              ) : (
                <div className="space-y-4">
                  <Upload className="h-12 w-12 mx-auto text-gray-400" />
                  <div>
                    <p className="text-sm text-gray-600">
                      {t('background.uploadPrompt', 'Click to upload a background image')}
                    </p>
                    <p className="text-xs text-gray-500 mt-1">
                      {t('background.uploadHint', 'PNG, JPG, WEBP up to 10MB')}
                    </p>
                  </div>
                  <Button
                    variant="outline"
                    onClick={() => fileInputRef.current?.click()}
                  >
                    {t('background.selectImage', 'Select Image')}
                  </Button>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Preview Section */}
        <div className="pt-4 border-t">
          <h4 className="text-sm font-medium mb-3">
            {t('background.preview', 'Preview')}
          </h4>
          <div className="relative rounded-xl overflow-hidden border border-gray-200 bg-gradient-to-br from-gray-50 to-gray-100 p-6">
            {/* Preview Container with Checkered Background */}
            <div 
              className="relative mx-auto max-w-sm rounded-lg overflow-hidden shadow-lg"
              style={{
                backgroundImage: `
                  linear-gradient(45deg, #f0f0f0 25%, transparent 25%, transparent 75%, #f0f0f0 75%),
                  linear-gradient(45deg, #f0f0f0 25%, transparent 25%, transparent 75%, #f0f0f0 75%)
                `,
                backgroundSize: '20px 20px',
                backgroundPosition: '0 0, 10px 10px'
              }}
            >
              {/* Selected Background Layer */}
              <div 
                className="absolute inset-0"
                style={{
                  ...(selected.type === 'color' && { backgroundColor: selected.value }),
                  ...(selected.type === 'gradient' && {
                    background: `linear-gradient(${
                      selected.gradientDirection === 'diagonal' ? '135deg' : 
                      selected.gradientDirection === 'horizontal' ? 'to right' : 
                      'to bottom'
                    }, ${selected.gradientStart || '#667eea'}, ${selected.gradientEnd || '#764ba2'})`
                  }),
                  ...(selected.type === 'pattern' && {
                    backgroundImage: getPatternStyle(selected.patternType || 'stripes'),
                    backgroundSize: '20px 20px'
                  }),
                  ...(selected.type === 'image' && uploadedImageUrl && {
                    backgroundImage: `url(${uploadedImageUrl})`,
                    backgroundSize: 'cover',
                    backgroundPosition: 'center'
                  })
                }}
              />
              
              {/* Portrait Image Container */}
              <div className="relative z-10 flex items-center justify-center min-h-[280px]">
                {previewImageUrl ? (
                  <img
                    src={previewImageUrl}
                    alt="Preview"
                    className="w-full h-full object-contain drop-shadow-md"
                    onError={(e) => {
                      console.error('Preview image failed to load:', previewImageUrl);
                      e.currentTarget.style.display = 'none';
                    }}
                  />
                ) : (
                  <div className="text-gray-400">
                    <div className="text-center">
                      <div className="text-4xl mb-2">🖼️</div>
                      <p className="text-sm">No preview image available</p>
                      <p className="text-xs mt-1">Upload and process an image to see preview</p>
                    </div>
                  </div>
                )}
              </div>
            </div>
            
            {/* Preview Label */}
            <div className="text-center mt-3">
              <span className="text-xs text-gray-500 bg-white px-2 py-1 rounded-full">
                Live Preview
              </span>
            </div>
          </div>
        </div>

        {/* Current selection display */}
        <div className="pt-4 border-t">
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-600">Current selection:</span>
            <div className="flex items-center gap-2">
              {selected.type === 'color' && (
                <>
                  <div 
                    className="w-6 h-6 rounded border border-gray-300"
                    style={{ backgroundColor: selected.value }}
                  />
                  <span className="text-sm font-mono">{selected.value}</span>
                </>
              )}
              {selected.type === 'gradient' && (
                <span className="text-sm font-medium capitalize">{selected.gradientDirection} gradient</span>
              )}
              {selected.type === 'pattern' && (
                <span className="text-sm font-medium capitalize">{selected.patternType} pattern</span>
              )}
              {selected.type === 'image' && (
                <span className="text-sm font-medium">Custom image</span>
              )}
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}

function getPatternStyle(pattern: string): string {
  switch (pattern) {
    case 'stripes':
      return 'repeating-linear-gradient(45deg, #f0f0f0, #f0f0f0 10px, #e0e0e0 10px, #e0e0e0 20px)'
    case 'dots':
      return 'radial-gradient(circle, #e0e0e0 2px, transparent 2px)'
    case 'grid':
      return 'linear-gradient(#e0e0e0 1px, transparent 1px), linear-gradient(90deg, #e0e0e0 1px, transparent 1px)'
    case 'gradient':
      return 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
    default:
      return 'none'
  }
}