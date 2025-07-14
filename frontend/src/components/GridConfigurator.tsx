import { useState, useRef, useEffect, useCallback } from 'react'
import { Button } from './ui/Button'
import { Input } from './ui/Input'
import { Label } from './ui/Label'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/Card'
import { LoadingSpinner } from './ui/LoadingSpinner'
import { 
  Grid3x3, 
  Grid2x2, 
  LayoutGrid, 
  RotateCcw, 
  Wand2,
  Info,
  ChevronLeft,
  ChevronRight,
  Save,
  Trash2,
  Check
} from 'lucide-react'
import type { GridConfig, GridLines } from '@/types'

interface GridConfiguratorProps {
  imageUrl: string
  onConfigComplete: (config: GridConfig) => void
  onBack: () => void
  isProcessing?: boolean
}

const PRESET_GRIDS = [
  { rows: 2, cols: 2, icon: Grid2x2, label: '2x2' },
  { rows: 3, cols: 3, icon: Grid3x3, label: '3x3' },
  { rows: 4, cols: 4, icon: LayoutGrid, label: '4x4' },
  { rows: 2, cols: 5, label: '2x5' },
  { rows: 5, cols: 2, label: '5x2' },
  { rows: 1, cols: 5, label: '1x5' },
  { rows: 5, cols: 1, label: '5x1' },
]

export function GridConfigurator({ imageUrl, onConfigComplete, onBack, isProcessing = false }: GridConfiguratorProps) {
  // Create image-specific storage key
  const getImageKey = (url: string) => {
    // Extract filename or create hash for the image URL
    const filename = url.split('/').pop()?.split('?')[0] || url
    return `iconExtractor_grid_${filename.replace(/[^a-zA-Z0-9]/g, '_')}`
  }

  const imageKey = getImageKey(imageUrl)

  // Load saved settings for this specific image
  const loadSavedSettings = () => {
    try {
      const saved = localStorage.getItem(imageKey)
      if (saved) {
        const settings = JSON.parse(saved)
        return {
          gridConfig: settings.gridConfig || { rows: 3, cols: 3, isAutoDetected: false },
          gridLines: settings.gridLines || { horizontal: [], vertical: [] },
          showGuides: settings.showGuides !== undefined ? settings.showGuides : true,
          lastUsed: settings.lastUsed
        }
      }
    } catch (error) {
      console.warn('Failed to load saved grid settings for image:', error)
    }
    return {
      gridConfig: { rows: 3, cols: 3, isAutoDetected: false },
      gridLines: { horizontal: [], vertical: [] },
      showGuides: true,
      lastUsed: null
    }
  }

  const savedSettings = loadSavedSettings()
  
  const [gridConfig, setGridConfig] = useState<GridConfig>(savedSettings.gridConfig)
  const [gridLines, setGridLines] = useState<GridLines>(savedSettings.gridLines)
  const [isDragging, setIsDragging] = useState<string | null>(null)
  const [imageSize, setImageSize] = useState({ width: 0, height: 0 })
  const [showGuides, setShowGuides] = useState(savedSettings.showGuides)
  const [settingsSaved, setSettingsSaved] = useState(false)
  
  const imageRef = useRef<HTMLImageElement>(null)
  const containerRef = useRef<HTMLDivElement>(null)

  // Save settings to localStorage for this specific image
  const saveSettings = useCallback(() => {
    try {
      const settings = {
        gridConfig,
        gridLines,
        showGuides,
        lastUsed: new Date().toISOString(),
        imageUrl: imageUrl
      }
      localStorage.setItem(imageKey, JSON.stringify(settings))
      setSettingsSaved(true)
      setTimeout(() => setSettingsSaved(false), 2000) // Hide indicator after 2s
    } catch (error) {
      console.warn('Failed to save grid settings for image:', error)
    }
  }, [gridConfig, gridLines, showGuides, imageKey, imageUrl])

  // Clear saved settings for this image
  const clearSavedSettings = () => {
    localStorage.removeItem(imageKey)
    setGridConfig({ rows: 3, cols: 3, isAutoDetected: false })
    generateGridLines(3, 3, false)
    setShowGuides(true)
    setSettingsSaved(false)
  }

  // Check if we have saved settings for this image
  const hasSavedSettings = savedSettings.lastUsed !== null

  // Auto-save settings when they change
  useEffect(() => {
    const timeoutId = setTimeout(saveSettings, 500) // Debounce saves
    return () => clearTimeout(timeoutId)
  }, [saveSettings])

  // Generate grid lines based on grid configuration
  const generateGridLines = useCallback((rows: number, cols: number, preserveCustomPositions = false) => {
    const horizontal: GridLines['horizontal'] = []
    const vertical: GridLines['vertical'] = []
    
    // If preserving custom positions and we have saved lines with matching count, keep them
    if (preserveCustomPositions && 
        gridLines.horizontal.length === rows - 1 && 
        gridLines.vertical.length === cols - 1) {
      return // Keep existing custom positions
    }
    
    // Generate horizontal lines (exclude top and bottom edges)
    for (let i = 1; i < rows; i++) {
      horizontal.push({
        id: `h-${i}`,
        position: (i / rows) * 100
      })
    }
    
    // Generate vertical lines (exclude left and right edges)
    for (let i = 1; i < cols; i++) {
      vertical.push({
        id: `v-${i}`,
        position: (i / cols) * 100
      })
    }
    
    setGridLines({ horizontal, vertical })
  }, [gridLines])

  // Update grid lines when config changes
  useEffect(() => {
    generateGridLines(gridConfig.rows, gridConfig.cols, true)
  }, [gridConfig.rows, gridConfig.cols, generateGridLines])

  // Initialize grid lines if we loaded empty ones
  useEffect(() => {
    if (gridLines.horizontal.length === 0 && gridLines.vertical.length === 0) {
      generateGridLines(gridConfig.rows, gridConfig.cols, false)
    }
  }, []) // Only run once on mount

  // Handle preset selection
  const handlePresetSelect = (rows: number, cols: number) => {
    setGridConfig({ rows, cols, isAutoDetected: false })
  }

  // Handle manual input
  const handleManualInput = (field: 'rows' | 'cols', value: string) => {
    const num = parseInt(value) || 1
    const clamped = Math.max(1, Math.min(20, num))
    setGridConfig(prev => ({ ...prev, [field]: clamped, isAutoDetected: false }))
  }

  // Handle auto-detect (mock implementation)
  const handleAutoDetect = () => {
    // In a real implementation, this would call the backend API
    // For now, we'll just set a default grid
    setGridConfig({ rows: 4, cols: 4, isAutoDetected: true })
  }

  // Handle grid line dragging
  const handleMouseDown = (lineId: string) => {
    setIsDragging(lineId)
  }

  const handleMouseMove = useCallback((e: MouseEvent) => {
    if (!isDragging || !containerRef.current) return

    const rect = containerRef.current.getBoundingClientRect()
    const isHorizontal = isDragging.startsWith('h-')
    
    if (isHorizontal) {
      const relativeY = ((e.clientY - rect.top) / rect.height) * 100
      const clampedY = Math.max(5, Math.min(95, relativeY))
      
      setGridLines(prev => ({
        ...prev,
        horizontal: prev.horizontal.map(line =>
          line.id === isDragging ? { ...line, position: clampedY } : line
        )
      }))
    } else {
      const relativeX = ((e.clientX - rect.left) / rect.width) * 100
      const clampedX = Math.max(5, Math.min(95, relativeX))
      
      setGridLines(prev => ({
        ...prev,
        vertical: prev.vertical.map(line =>
          line.id === isDragging ? { ...line, position: clampedX } : line
        )
      }))
    }
  }, [isDragging])

  const handleMouseUp = useCallback(() => {
    setIsDragging(null)
  }, [])

  // Add mouse event listeners
  useEffect(() => {
    if (isDragging) {
      document.addEventListener('mousemove', handleMouseMove)
      document.addEventListener('mouseup', handleMouseUp)
      return () => {
        document.removeEventListener('mousemove', handleMouseMove)
        document.removeEventListener('mouseup', handleMouseUp)
      }
    }
  }, [isDragging, handleMouseMove, handleMouseUp])

  // Handle image load
  const handleImageLoad = () => {
    if (imageRef.current) {
      setImageSize({
        width: imageRef.current.naturalWidth,
        height: imageRef.current.naturalHeight
      })
    }
  }

  // Reset grid lines
  const handleReset = () => {
    generateGridLines(gridConfig.rows, gridConfig.cols)
  }

  // Continue to processing
  const handleContinue = () => {
    // Include custom grid lines in the configuration
    const configWithLines = {
      ...gridConfig,
      customGridLines: gridLines
    }
    onConfigComplete(configWithLines)
  }

  return (
    <div className="max-w-7xl mx-auto p-6">
      <div className="mb-6 flex items-center justify-between">
        <div className="flex items-center gap-4">
          <Button variant="ghost" size="icon" onClick={onBack}>
            <ChevronLeft className="h-4 w-4" />
          </Button>
          <div>
            <h1 className="text-2xl font-bold">Configure Grid</h1>
            <div className="flex items-center gap-2">
              <p className="text-muted-foreground">
                Adjust the grid to match your icon layout
              </p>
              
              {hasSavedSettings && (
                <div className="flex items-center gap-1 text-sm text-green-600 bg-green-50 px-2 py-1 rounded">
                  <Save className="h-3 w-3" />
                  Settings saved for this image
                </div>
              )}
              
              {settingsSaved && (
                <div className="flex items-center gap-1 text-sm text-green-600 bg-green-50 px-2 py-1 rounded animate-pulse">
                  <Check className="h-3 w-3" />
                  Auto-saved
                </div>
              )}
            </div>
          </div>
        </div>
        <Button onClick={handleContinue} size="lg" disabled={isProcessing}>
          {isProcessing ? (
            <>
              <LoadingSpinner size="sm" className="mr-2" />
              Processing...
            </>
          ) : (
            <>
              Continue <ChevronRight className="h-4 w-4 ml-2" />
            </>
          )}
        </Button>
      </div>

      <div className="grid lg:grid-cols-[1fr_400px] gap-6">
        {/* Image Preview with Grid Overlay */}
        <Card className="overflow-hidden">
          <CardContent className="p-0">
            <div className="relative bg-muted/10">
              <div 
                ref={containerRef}
                className="relative inline-block"
                style={{ cursor: isDragging ? 'grabbing' : 'default' }}
              >
                <img
                  ref={imageRef}
                  src={imageUrl}
                  alt="Grid preview"
                  className="max-w-full h-auto"
                  onLoad={handleImageLoad}
                />
                
                {/* Grid Overlay */}
                <div className="absolute inset-0 pointer-events-none">
                  {/* Background grid cells for visual feedback */}
                  {showGuides && (
                    <div className="absolute inset-0 grid"
                      style={{
                        gridTemplateRows: `repeat(${gridConfig.rows}, 1fr)`,
                        gridTemplateColumns: `repeat(${gridConfig.cols}, 1fr)`
                      }}
                    >
                      {Array.from({ length: gridConfig.rows * gridConfig.cols }).map((_, i) => (
                        <div
                          key={i}
                          className="border border-primary/20 bg-primary/5"
                        />
                      ))}
                    </div>
                  )}
                  
                  {/* Draggable Grid Lines */}
                  <div className="absolute inset-0 pointer-events-auto">
                    {/* Horizontal lines */}
                    {gridLines.horizontal.map(line => (
                      <div
                        key={line.id}
                        className="grid-line grid-line-horizontal"
                        style={{ top: `${line.position}%` }}
                        onMouseDown={() => handleMouseDown(line.id)}
                      >
                        <div className="grid-handle" style={{ left: '50%' }} />
                      </div>
                    ))}
                    
                    {/* Vertical lines */}
                    {gridLines.vertical.map(line => (
                      <div
                        key={line.id}
                        className="grid-line grid-line-vertical"
                        style={{ left: `${line.position}%` }}
                        onMouseDown={() => handleMouseDown(line.id)}
                      >
                        <div className="grid-handle" style={{ top: '50%' }} />
                      </div>
                    ))}
                  </div>
                </div>
              </div>
              
              {/* Image info */}
              <div className="absolute bottom-4 left-4 bg-background/90 backdrop-blur-sm rounded-md px-3 py-2 text-sm">
                {imageSize.width} × {imageSize.height}px
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Configuration Panel */}
        <div className="space-y-6">
          {/* Auto-detect */}
          <Card>
            <CardHeader>
              <CardTitle className="text-lg flex items-center gap-2">
                <Wand2 className="h-5 w-5" />
                Auto-Detect Grid
              </CardTitle>
              <CardDescription>
                Let AI detect the grid automatically
              </CardDescription>
            </CardHeader>
            <CardContent>
              <Button 
                onClick={handleAutoDetect} 
                className="w-full"
                variant={gridConfig.isAutoDetected ? "default" : "outline"}
              >
                {gridConfig.isAutoDetected ? "Grid Auto-Detected" : "Auto-Detect Grid"}
              </Button>
              {gridConfig.isAutoDetected && (
                <p className="text-sm text-muted-foreground mt-2 flex items-center gap-1">
                  <Info className="h-3 w-3" />
                  You can still adjust the grid manually
                </p>
              )}
            </CardContent>
          </Card>

          {/* Preset Grids */}
          <Card>
            <CardHeader>
              <CardTitle className="text-lg">Preset Grid Sizes</CardTitle>
              <CardDescription>
                Choose from common grid layouts
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-3 gap-2">
                {PRESET_GRIDS.map(preset => (
                  <Button
                    key={preset.label}
                    variant={
                      gridConfig.rows === preset.rows && 
                      gridConfig.cols === preset.cols && 
                      !gridConfig.isAutoDetected 
                        ? "default" 
                        : "outline"
                    }
                    size="sm"
                    onClick={() => handlePresetSelect(preset.rows, preset.cols)}
                    className="flex items-center gap-1"
                  >
                    {preset.icon && <preset.icon className="h-4 w-4" />}
                    {preset.label}
                  </Button>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Manual Input */}
          <Card>
            <CardHeader>
              <CardTitle className="text-lg">Manual Grid Size</CardTitle>
              <CardDescription>
                Specify exact grid dimensions
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="rows">Rows</Label>
                  <Input
                    id="rows"
                    type="number"
                    min="1"
                    max="20"
                    value={gridConfig.rows}
                    onChange={(e) => handleManualInput('rows', e.target.value)}
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="cols">Columns</Label>
                  <Input
                    id="cols"
                    type="number"
                    min="1"
                    max="20"
                    value={gridConfig.cols}
                    onChange={(e) => handleManualInput('cols', e.target.value)}
                  />
                </div>
              </div>
              
              <div className="flex items-center justify-between pt-2">
                <Label htmlFor="show-guides" className="flex items-center gap-2 cursor-pointer">
                  <input
                    id="show-guides"
                    type="checkbox"
                    checked={showGuides}
                    onChange={(e) => setShowGuides(e.target.checked)}
                    className="rounded border-gray-300"
                  />
                  Show grid guides
                </Label>
                
                <div className="flex gap-1">
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={handleReset}
                    className="gap-1"
                  >
                    <RotateCcw className="h-3 w-3" />
                    Reset
                  </Button>
                  
                  {hasSavedSettings && (
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={clearSavedSettings}
                      className="gap-1 text-destructive hover:text-destructive"
                    >
                      <Trash2 className="h-3 w-3" />
                      Clear Saved
                    </Button>
                  )}
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Tips */}
          <Card className="bg-muted/50">
            <CardHeader>
              <CardTitle className="text-lg flex items-center gap-2">
                <Info className="h-5 w-5" />
                Tips
              </CardTitle>
            </CardHeader>
            <CardContent>
              <ul className="space-y-2 text-sm text-muted-foreground">
                <li className="flex items-start gap-2">
                  <span className="text-primary mt-1">•</span>
                  Drag the grid lines to fine-tune their positions
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-primary mt-1">•</span>
                  Settings are automatically saved for each image
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-primary mt-1">•</span>
                  Use preset sizes for common icon grids
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-primary mt-1">•</span>
                  Auto-detect works best with clear grid boundaries
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-primary mt-1">•</span>
                  Toggle grid guides for better visibility
                </li>
              </ul>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}