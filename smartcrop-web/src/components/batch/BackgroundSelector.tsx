'use client'

import React, { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { 
  Grid3X3, 
  Wand2,
  Loader2,
  Upload,
  X
} from 'lucide-react'
import { BackgroundConfig } from '@/lib/backgroundService'
import { cn } from '@/lib/utils'
import { useDropzone } from 'react-dropzone'
import Image from 'next/image'

interface BackgroundSelectorProps {
  backgroundConfig: BackgroundConfig
  setBackgroundConfig: (config: BackgroundConfig) => void
  onApply: () => Promise<void>
  isApplying: boolean
  selectedCount: number
  selectedFiles?: Array<{ id: string; name: string; resultUrl?: string; status?: string }>
}

// Preset colors - professional and commonly used
const presetColors = [
  { name: 'White', value: '#FFFFFF' },
  { name: 'Black', value: '#000000' },
  { name: 'Blue', value: '#438EDB' },
  { name: 'Red', value: '#C41E3A' },
  { name: 'Green', value: '#4CAF50' },
  { name: 'Yellow', value: '#FFD700' },
  { name: 'Purple', value: '#9B59B6' },
  { name: 'Orange', value: '#FF6B35' },
  { name: 'Pink', value: '#FF69B4' },
  { name: 'Gray', value: '#A8A8A8' },
  { name: 'Navy', value: '#001F3F' },
  { name: 'Teal', value: '#008080' }
]

// Morandi colors for sophisticated backgrounds
const morandiColors = [
  { name: 'Dusty Rose', value: '#D4A5A5' },
  { name: 'Sage', value: '#A8BFAA' },
  { name: 'Warm Gray', value: '#C4B5A0' },
  { name: 'Soft Beige', value: '#E8DCC4' },
  { name: 'Muted Blue', value: '#9BA8B5' },
  { name: 'Terracotta', value: '#C9705F' },
  { name: 'Olive', value: '#8B9474' },
  { name: 'Mauve', value: '#B8A1B6' }
]

// Preset gradients
const presetGradients = [
  { name: 'Sunset', start: '#FF6B6B', end: '#4ECDC4', direction: 'vertical' as const },
  { name: 'Ocean', start: '#667EEA', end: '#764BA2', direction: 'horizontal' as const },
  { name: 'Fire', start: '#F093FB', end: '#F5576C', direction: 'diagonal' as const },
  { name: 'Forest', start: '#A8BFAA', end: '#8B9474', direction: 'diagonal' as const },
  { name: 'Dawn', start: '#D4A5A5', end: '#E8DCC4', direction: 'vertical' as const },
  { name: 'Dusk', start: '#B8A1B6', end: '#9BA8B5', direction: 'horizontal' as const },
  { name: 'Desert', start: '#D6C4A8', end: '#C9705F', direction: 'vertical' as const },
  { name: 'Aurora', start: '#00F260', end: '#0575E6', direction: 'diagonal' as const }
]

// Pattern presets
const patternPresets = [
  { name: 'Dots', type: 'dots' as const, color: '#E0E0E0', size: 20 },
  { name: 'Stripes', type: 'stripes' as const, color: '#E0E0E0', size: 20 },
  { name: 'Grid', type: 'grid' as const, color: '#E0E0E0', size: 30 },
  { name: 'Fine Dots', type: 'dots' as const, color: '#D0D0D0', size: 10 },
  { name: 'Wide Stripes', type: 'stripes' as const, color: '#F0F0F0', size: 40 },
  { name: 'Subtle Grid', type: 'grid' as const, color: '#F5F5F5', size: 50 }
]

export function BackgroundSelector({
  backgroundConfig,
  setBackgroundConfig,
  onApply,
  isApplying,
  selectedCount,
  selectedFiles = []
}: BackgroundSelectorProps) {
  const [backgroundImagePreview, setBackgroundImagePreview] = useState<string>('')
  const [uploadedBackgroundFile, setUploadedBackgroundFile] = useState<File | null>(null)
  const [previewUrls, setPreviewUrls] = useState<{ [key: string]: string }>({})
  
  // Generate preview URLs when background config changes
  React.useEffect(() => {
    const generatePreviews = async () => {
      if (!selectedFiles || selectedFiles.length === 0) return
      
      const newPreviews: { [key: string]: string } = {}
      
      // Only generate previews for the first 2 files for performance
      const filesToPreview = selectedFiles.slice(0, 2)
      
      for (const file of filesToPreview) {
        if (file.resultUrl) {
          try {
            // Import BackgroundService dynamically to avoid circular dependency
            const { BackgroundService } = await import('@/lib/backgroundService')
            
            // Handle image background if it's a File object
            let configToUse = backgroundConfig
            if (backgroundConfig.type === 'image' && backgroundConfig.backgroundImage instanceof File) {
              // Convert File to data URL for canvas processing
              const reader = new FileReader()
              const dataUrl = await new Promise<string>((resolve) => {
                reader.onload = (e) => resolve(e.target?.result as string)
                reader.readAsDataURL(backgroundConfig.backgroundImage as File)
              })
              configToUse = { ...backgroundConfig, backgroundImage: dataUrl }
            }
            
            const previewUrl = await BackgroundService.applyBackgroundClient(
              file.resultUrl,
              configToUse
            )
            newPreviews[file.id] = previewUrl
          } catch (error) {
            console.error('Failed to generate preview:', error)
            // Fallback to original URL if preview generation fails
            newPreviews[file.id] = file.resultUrl
          }
        }
      }
      
      setPreviewUrls(newPreviews)
    }
    
    generatePreviews()
  }, [backgroundConfig, selectedFiles])

  const onDropBackground = (acceptedFiles: File[]) => {
    const file = acceptedFiles[0]
    if (file) {
      setUploadedBackgroundFile(file)
      const url = URL.createObjectURL(file)
      setBackgroundImagePreview(url)
      setBackgroundConfig({ 
        type: 'image', 
        backgroundImage: file 
      })
    }
  }

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop: onDropBackground,
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg', '.webp']
    },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024 // 10MB
  })

  const clearBackgroundImage = () => {
    if (backgroundImagePreview) {
      URL.revokeObjectURL(backgroundImagePreview)
    }
    setBackgroundImagePreview('')
    setUploadedBackgroundFile(null)
    setBackgroundConfig({ type: 'transparent' })
  }

  return (
    <Card className="p-6 bg-gradient-to-br from-indigo-50 to-purple-50">
      <div className="mb-4">
        <h3 className="text-lg font-semibold text-gray-900">Apply Background to {selectedCount} Selected Images</h3>
        <p className="text-sm text-gray-600 mt-1">Choose a background style to apply to all selected images</p>
      </div>

      <Tabs defaultValue="transparent" value={backgroundConfig.type} onValueChange={(value) => {
        // Handle tab changes - set the type but preserve existing values if switching back
        if (value === 'transparent') {
          setBackgroundConfig({ type: 'transparent' })
        } else if (value === 'color') {
          setBackgroundConfig({ 
            type: 'color', 
            value: backgroundConfig.type === 'color' ? backgroundConfig.value : '#ffffff' 
          })
        } else if (value === 'gradient') {
          setBackgroundConfig({ 
            type: 'gradient',
            gradientStart: backgroundConfig.type === 'gradient' ? backgroundConfig.gradientStart : '#667eea',
            gradientEnd: backgroundConfig.type === 'gradient' ? backgroundConfig.gradientEnd : '#764ba2',
            gradientDirection: backgroundConfig.type === 'gradient' ? backgroundConfig.gradientDirection : 'vertical'
          })
        } else if (value === 'pattern') {
          setBackgroundConfig({ 
            type: 'pattern',
            patternType: backgroundConfig.type === 'pattern' ? backgroundConfig.patternType : 'dots',
            patternColor: backgroundConfig.type === 'pattern' ? backgroundConfig.patternColor : '#e5e7eb',
            patternSize: backgroundConfig.type === 'pattern' ? backgroundConfig.patternSize : 20
          })
        } else if (value === 'image') {
          setBackgroundConfig({ 
            type: 'image',
            backgroundImage: uploadedBackgroundFile || backgroundImagePreview || ''
          })
        }
      }}>
        <TabsList className="grid grid-cols-5 w-full mb-4">
          <TabsTrigger value="transparent">None</TabsTrigger>
          <TabsTrigger value="color">Color</TabsTrigger>
          <TabsTrigger value="gradient">Gradient</TabsTrigger>
          <TabsTrigger value="pattern">Pattern</TabsTrigger>
          <TabsTrigger value="image">Image</TabsTrigger>
        </TabsList>

        {/* Transparent/None */}
        <TabsContent value="transparent" className="space-y-4">
          <div className="text-center py-8">
            <div className="inline-flex p-4 bg-gray-100 rounded-full mb-4">
              <X className="h-8 w-8 text-gray-400" />
            </div>
            <p className="text-gray-600">Keep transparent background (PNG format)</p>
          </div>
        </TabsContent>

        {/* Solid Color */}
        <TabsContent value="color" className="space-y-4">
          <div>
            <h4 className="text-sm font-medium text-gray-700 mb-3">Preset Colors</h4>
            <div className="grid grid-cols-6 gap-2">
              {presetColors.map((color) => (
                <button
                  key={color.name}
                  onClick={() => setBackgroundConfig({ type: 'color', value: color.value })}
                  className={cn(
                    "p-3 rounded-lg border-2 transition-all group relative",
                    backgroundConfig.type === 'color' && backgroundConfig.value === color.value
                      ? "border-indigo-500 shadow-md"
                      : "border-gray-200 hover:border-gray-300"
                  )}
                  title={color.name}
                >
                  <div 
                    className="w-full h-8 rounded"
                    style={{ backgroundColor: color.value }}
                  />
                  <span className="text-xs mt-1 block text-gray-600">{color.name}</span>
                </button>
              ))}
            </div>
          </div>

          <div>
            <h4 className="text-sm font-medium text-gray-700 mb-3">Morandi Palette</h4>
            <div className="grid grid-cols-4 gap-2">
              {morandiColors.map((color) => (
                <button
                  key={color.name}
                  onClick={() => setBackgroundConfig({ type: 'color', value: color.value })}
                  className={cn(
                    "p-3 rounded-lg border-2 transition-all",
                    backgroundConfig.type === 'color' && backgroundConfig.value === color.value
                      ? "border-indigo-500 shadow-md"
                      : "border-gray-200 hover:border-gray-300"
                  )}
                  title={color.name}
                >
                  <div 
                    className="w-full h-8 rounded"
                    style={{ backgroundColor: color.value }}
                  />
                  <span className="text-xs mt-1 block text-gray-600">{color.name}</span>
                </button>
              ))}
            </div>
          </div>

          <div className="flex items-center gap-3">
            <label className="text-sm font-medium text-gray-700">Custom Color:</label>
            <input
              type="color"
              value={backgroundConfig.type === 'color' ? backgroundConfig.value || '#ffffff' : '#ffffff'}
              onChange={(e) => setBackgroundConfig({ type: 'color', value: e.target.value })}
              className="w-20 h-10 rounded cursor-pointer border border-gray-300"
            />
            <span className="text-sm text-gray-500">
              {backgroundConfig.type === 'color' ? backgroundConfig.value : ''}
            </span>
          </div>
        </TabsContent>

        {/* Gradient */}
        <TabsContent value="gradient" className="space-y-4">
          <div>
            <h4 className="text-sm font-medium text-gray-700 mb-3">Preset Gradients</h4>
            <div className="grid grid-cols-4 gap-3">
              {presetGradients.map((gradient) => (
                <button
                  key={gradient.name}
                  onClick={() => setBackgroundConfig({ 
                    type: 'gradient', 
                    gradientStart: gradient.start,
                    gradientEnd: gradient.end,
                    gradientDirection: gradient.direction
                  })}
                  className={cn(
                    "p-3 rounded-lg border-2 transition-all",
                    backgroundConfig.type === 'gradient' && 
                    backgroundConfig.gradientStart === gradient.start &&
                    backgroundConfig.gradientEnd === gradient.end
                      ? "border-indigo-500 shadow-md"
                      : "border-gray-200 hover:border-gray-300"
                  )}
                >
                  <div 
                    className="w-full h-12 rounded"
                    style={{
                      background: `linear-gradient(${
                        gradient.direction === 'horizontal' ? '90deg' :
                        gradient.direction === 'diagonal' ? '45deg' : '180deg'
                      }, ${gradient.start}, ${gradient.end})`
                    }}
                  />
                  <span className="text-xs mt-1 block text-gray-600">{gradient.name}</span>
                </button>
              ))}
            </div>
          </div>

          <div className="space-y-3">
            <h4 className="text-sm font-medium text-gray-700">Custom Gradient</h4>
            <div className="flex items-center gap-3">
              <label className="text-sm text-gray-600">Start:</label>
              <input
                type="color"
                value={backgroundConfig.type === 'gradient' ? backgroundConfig.gradientStart || '#667eea' : '#667eea'}
                onChange={(e) => setBackgroundConfig({ 
                  type: 'gradient', 
                  gradientStart: e.target.value,
                  gradientEnd: backgroundConfig.gradientEnd || '#764ba2',
                  gradientDirection: backgroundConfig.gradientDirection || 'vertical'
                })}
                className="w-16 h-8 rounded cursor-pointer border border-gray-300"
              />
              <label className="text-sm text-gray-600">End:</label>
              <input
                type="color"
                value={backgroundConfig.type === 'gradient' ? backgroundConfig.gradientEnd || '#764ba2' : '#764ba2'}
                onChange={(e) => setBackgroundConfig({ 
                  type: 'gradient', 
                  gradientStart: backgroundConfig.gradientStart || '#667eea',
                  gradientEnd: e.target.value,
                  gradientDirection: backgroundConfig.gradientDirection || 'vertical'
                })}
                className="w-16 h-8 rounded cursor-pointer border border-gray-300"
              />
            </div>
            <div className="flex items-center gap-2">
              <label className="text-sm text-gray-600">Direction:</label>
              {(['vertical', 'horizontal', 'diagonal'] as const).map((dir) => (
                <button
                  key={dir}
                  onClick={() => setBackgroundConfig({
                    type: 'gradient',
                    gradientStart: backgroundConfig.gradientStart || '#667eea',
                    gradientEnd: backgroundConfig.gradientEnd || '#764ba2',
                    gradientDirection: dir
                  })}
                  className={cn(
                    "px-3 py-1 text-sm rounded-md border transition-all",
                    backgroundConfig.type === 'gradient' && backgroundConfig.gradientDirection === dir
                      ? "border-indigo-500 bg-indigo-50 text-indigo-700"
                      : "border-gray-300 hover:border-gray-400"
                  )}
                >
                  {dir}
                </button>
              ))}
            </div>
          </div>
        </TabsContent>

        {/* Pattern */}
        <TabsContent value="pattern" className="space-y-4">
          <div>
            <h4 className="text-sm font-medium text-gray-700 mb-3">Pattern Styles</h4>
            <div className="grid grid-cols-3 gap-3">
              {patternPresets.map((pattern) => (
                <button
                  key={`${pattern.name}-${pattern.size}`}
                  onClick={() => setBackgroundConfig({ 
                    type: 'pattern', 
                    patternType: pattern.type,
                    patternColor: pattern.color,
                    patternSize: pattern.size
                  })}
                  className={cn(
                    "p-4 rounded-lg border-2 transition-all",
                    backgroundConfig.type === 'pattern' && 
                    backgroundConfig.patternType === pattern.type &&
                    backgroundConfig.patternSize === pattern.size
                      ? "border-indigo-500 shadow-md"
                      : "border-gray-200 hover:border-gray-300"
                  )}
                >
                  <div className="flex items-center justify-center mb-2">
                    <Grid3X3 className="h-8 w-8 text-gray-400" />
                  </div>
                  <span className="text-xs block text-gray-600">{pattern.name}</span>
                </button>
              ))}
            </div>
          </div>

          <div className="space-y-3">
            <h4 className="text-sm font-medium text-gray-700">Customize Pattern</h4>
            <div className="flex items-center gap-3">
              <label className="text-sm text-gray-600">Type:</label>
              {(['dots', 'stripes', 'grid'] as const).map((type) => (
                <button
                  key={type}
                  onClick={() => setBackgroundConfig({
                    type: 'pattern',
                    patternType: type,
                    patternColor: backgroundConfig.patternColor || '#E0E0E0',
                    patternSize: backgroundConfig.patternSize || 20
                  })}
                  className={cn(
                    "px-3 py-1 text-sm rounded-md border transition-all capitalize",
                    backgroundConfig.type === 'pattern' && backgroundConfig.patternType === type
                      ? "border-indigo-500 bg-indigo-50 text-indigo-700"
                      : "border-gray-300 hover:border-gray-400"
                  )}
                >
                  {type}
                </button>
              ))}
            </div>
            <div className="flex items-center gap-3">
              <label className="text-sm text-gray-600">Color:</label>
              <input
                type="color"
                value={backgroundConfig.type === 'pattern' ? backgroundConfig.patternColor || '#E0E0E0' : '#E0E0E0'}
                onChange={(e) => setBackgroundConfig({ 
                  type: 'pattern', 
                  patternType: backgroundConfig.patternType || 'dots',
                  patternColor: e.target.value,
                  patternSize: backgroundConfig.patternSize || 20
                })}
                className="w-16 h-8 rounded cursor-pointer border border-gray-300"
              />
              <label className="text-sm text-gray-600">Size:</label>
              <input
                type="range"
                min="10"
                max="100"
                value={backgroundConfig.type === 'pattern' ? backgroundConfig.patternSize || 20 : 20}
                onChange={(e) => setBackgroundConfig({ 
                  type: 'pattern', 
                  patternType: backgroundConfig.patternType || 'dots',
                  patternColor: backgroundConfig.patternColor || '#E0E0E0',
                  patternSize: parseInt(e.target.value)
                })}
                className="w-32"
              />
              <span className="text-sm text-gray-500">
                {backgroundConfig.type === 'pattern' ? backgroundConfig.patternSize || 20 : 20}px
              </span>
            </div>
          </div>
        </TabsContent>

        {/* Image Background */}
        <TabsContent value="image" className="space-y-4">
          {!backgroundImagePreview ? (
            <div
              {...getRootProps()}
              className={cn(
                "border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-all",
                isDragActive
                  ? "border-indigo-500 bg-indigo-50"
                  : "border-gray-300 hover:border-gray-400"
              )}
            >
              <input {...getInputProps()} />
              <Upload className="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <p className="text-sm font-medium text-gray-700">
                {isDragActive ? 'Drop image here' : 'Drag & drop background image'}
              </p>
              <p className="text-xs text-gray-500 mt-1">
                or click to browse - PNG, JPG, WEBP (Max 10MB)
              </p>
            </div>
          ) : (
            <div className="space-y-4">
              <div className="relative">
                <div className="aspect-video rounded-lg overflow-hidden bg-gray-100">
                  <Image
                    src={backgroundImagePreview}
                    alt="Background preview"
                    fill
                    className="object-cover"
                  />
                </div>
                <button
                  onClick={clearBackgroundImage}
                  className="absolute top-2 right-2 p-2 bg-red-500 text-white rounded-full hover:bg-red-600 transition-colors"
                >
                  <X className="h-4 w-4" />
                </button>
              </div>
              <p className="text-sm text-gray-600">
                {uploadedBackgroundFile?.name} ({((uploadedBackgroundFile?.size || 0) / 1024 / 1024).toFixed(2)} MB)
              </p>
            </div>
          )}
        </TabsContent>
      </Tabs>

      {/* Preview Section */}
      {selectedFiles.length > 0 && Object.keys(previewUrls).length > 0 && (
        <div className="mt-6 p-4 bg-gray-50 rounded-lg">
          <p className="text-sm font-medium text-gray-700 mb-3">Preview</p>
          <div className="flex gap-4">
            {selectedFiles.slice(0, 2).map((file) => (
              <div key={file.id} className="relative">
                <div className="w-32 h-32 rounded-lg overflow-hidden bg-white shadow-sm">
                  {previewUrls[file.id] ? (
                    <img
                      src={previewUrls[file.id]}
                      alt={`Preview of ${file.name}`}
                      className="w-full h-full object-cover"
                    />
                  ) : (
                    <div className="w-full h-full flex items-center justify-center">
                      <Loader2 className="h-6 w-6 text-gray-400 animate-spin" />
                    </div>
                  )}
                </div>
                <p className="text-xs text-gray-600 mt-1 truncate w-32">{file.name}</p>
              </div>
            ))}
            {selectedFiles.length > 2 && (
              <div className="w-32 h-32 rounded-lg bg-gray-100 flex items-center justify-center">
                <p className="text-sm text-gray-500">+{selectedFiles.length - 2} more</p>
              </div>
            )}
          </div>
        </div>
      )}

      <div className="mt-6 flex justify-end">
        <Button
          onClick={onApply}
          disabled={isApplying || selectedCount === 0}
          className="bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700"
        >
          {isApplying ? (
            <>
              <Loader2 className="mr-2 h-4 w-4 animate-spin" />
              Applying to {selectedCount} images...
            </>
          ) : (
            <>
              <Wand2 className="mr-2 h-4 w-4" />
              Apply Background to {selectedCount} Images
            </>
          )}
        </Button>
      </div>
    </Card>
  )
}