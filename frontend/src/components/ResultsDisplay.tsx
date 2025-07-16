import { useState } from 'react'
import { Download, Package, Grid, Copy, Check, FileImage, File } from 'lucide-react'
import { Button } from './ui/Button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/Card'
import type { ExtractionResult } from '@/types'
import { cn } from '@/lib/utils'

interface ResultsDisplayProps {
  result: ExtractionResult
  onStartNew: () => void
}

export function ResultsDisplay({ result, onStartNew }: ResultsDisplayProps) {
  const [copiedIcon, setCopiedIcon] = useState<string | null>(null)
  const [selectedIcons, setSelectedIcons] = useState<Set<string>>(new Set())
  
  // Handle both icon extraction results and AI processing results
  const isIconMode = result.icons && result.icons.length > 0
  const isAIMode = 'processedImage' in result
  
  console.log('ResultsDisplay rendering with:', {
    mode: isIconMode ? 'icon' : (isAIMode ? 'ai' : 'unknown'),
    gridInfo: result.gridInfo,
    iconCount: result.icons?.length || 0,
    processedImage: (result as any).processedImage
  })

  const handleCopyName = (name: string) => {
    navigator.clipboard.writeText(name)
    setCopiedIcon(name)
    setTimeout(() => setCopiedIcon(null), 2000)
  }

  const handleDownload = async (url: string, filename: string) => {
    console.log('Starting download:', { url, filename })
    try {
      // For data URLs, convert directly
      if (url.startsWith('data:')) {
        const link = document.createElement('a')
        link.href = url
        link.download = filename
        document.body.appendChild(link)
        link.click()
        document.body.removeChild(link)
        console.log('Downloaded data URL for:', filename)
        return
      }
      
      // For HTTP URLs, fetch the blob
      const response = await fetch(url)
      console.log('Fetch response:', response.status, response.statusText)
      if (!response.ok) throw new Error(`Download failed: ${response.status} ${response.statusText}`)
      
      const blob = await response.blob()
      console.log('Blob created:', blob.size, blob.type)
      
      const downloadUrl = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = downloadUrl
      link.download = filename
      link.style.display = 'none'
      document.body.appendChild(link)
      link.click()
      setTimeout(() => {
        document.body.removeChild(link)
        window.URL.revokeObjectURL(downloadUrl)
      }, 100)
      console.log('Download triggered for:', filename)
    } catch (error) {
      console.error('Download error:', error)
      alert(`Download failed: ${error instanceof Error ? error.message : 'Unknown error'}`)
    }
  }

  const toggleIconSelection = (name: string) => {
    setSelectedIcons(prev => {
      const newSet = new Set(prev)
      if (newSet.has(name)) {
        newSet.delete(name)
      } else {
        newSet.add(name)
      }
      return newSet
    })
  }

  const downloadSelected = async () => {
    if (selectedIcons.size === 0) {
      alert('Please select at least one icon to download')
      return
    }
    
    console.log('Downloading selected icons:', Array.from(selectedIcons))
    
    // Download each selected icon individually since we don't have a batch endpoint
    const selectedIconsArray = Array.from(selectedIcons)
    
    // Create a delay to avoid overwhelming the browser
    for (let i = 0; i < selectedIconsArray.length; i++) {
      const iconName = selectedIconsArray[i]
      const icon = result.icons?.find(ic => ic.name === iconName)
      
      if (icon && icon.downloadUrls.png) {
        // Use the existing handleDownload function
        await handleDownload(icon.downloadUrls.png, `${icon.name}.png`)
        
        // Add a small delay between downloads to avoid browser blocking
        if (i < selectedIconsArray.length - 1) {
          await new Promise(resolve => setTimeout(resolve, 200))
        }
      }
    }
  }

  const selectAll = () => {
    if (result.icons) {
      setSelectedIcons(new Set(result.icons.map(icon => icon.name)))
    }
  }

  const deselectAll = () => {
    setSelectedIcons(new Set())
  }

  // Render AI processing results
  if (isAIMode) {
    const aiResult = result as any
    return (
      <div className="max-w-4xl mx-auto p-6">
        <div className="mb-8">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h1 className="text-3xl font-bold mb-2">Processing Complete!</h1>
              <p className="text-muted-foreground">
                Your image has been processed successfully
              </p>
            </div>
            <Button onClick={onStartNew} variant="outline">
              Process Another Image
            </Button>
          </div>
          
          {/* Processed Image Display */}
          <Card>
            <CardContent className="p-6">
              <div className="space-y-4">
                <img
                  src={aiResult.processedImage.url}
                  alt="Processed result"
                  className="max-w-full h-auto mx-auto rounded-lg shadow-lg"
                  style={{ maxHeight: '600px' }}
                />
                
                <div className="flex justify-center gap-4">
                  <Button
                    onClick={() => handleDownload(aiResult.processedImage.url, 'processed_image.png')}
                    className="gap-2"
                  >
                    <Download className="h-4 w-4" />
                    Download Result
                  </Button>
                </div>
                
                {aiResult.processedImage.metadata && (
                  <div className="text-sm text-muted-foreground text-center">
                    Mode: {aiResult.processedImage.metadata.mode} • 
                    {aiResult.processedImage.metadata.ai_processing && ' AI Processed • '}
                    {aiResult.processedImage.metadata.model && `Model: ${aiResult.processedImage.metadata.model}`}
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    )
  }

  // Original icon extraction display
  return (
    <div className="max-w-7xl mx-auto p-6">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h1 className="text-3xl font-bold mb-2">Extraction Complete!</h1>
            <p className="text-muted-foreground">
              Successfully extracted {result.icons?.length || 0} icons from your {result.gridInfo?.rows || 0}×{result.gridInfo?.cols || 0} grid
            </p>
          </div>
          <Button onClick={onStartNew} variant="outline">
            Extract Another Image
          </Button>
        </div>

        {/* Quick Actions */}
        <div className="flex flex-wrap gap-3">
          {result.downloadUrls.zipAll && (
            <Button onClick={() => result.downloadUrls.zipAll && handleDownload(result.downloadUrls.zipAll, `${result.jobId}_icons.zip`)}>
              <Package className="h-4 w-4 mr-2" />
              Download All (ZIP)
            </Button>
          )}
          {result.downloadUrls.spriteSheet && (
            <Button variant="outline" asChild>
              <a href={result.downloadUrls.spriteSheet} download>
                <Grid className="h-4 w-4 mr-2" />
                Download Sprite Sheet
              </a>
            </Button>
          )}
          {selectedIcons.size > 0 && (
            <Button variant="outline" onClick={downloadSelected}>
              <Download className="h-4 w-4 mr-2" />
              Download Selected ({selectedIcons.size})
            </Button>
          )}
        </div>
      </div>

      {/* Grid Info */}
      <Card className="mb-8">
        <CardHeader>
          <CardTitle>Grid Information</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div>
              <p className="text-sm text-muted-foreground">Grid Size</p>
              <p className="font-semibold">{result.gridInfo.rows} × {result.gridInfo.cols}</p>
            </div>
            <div>
              <p className="text-sm text-muted-foreground">Total Icons</p>
              <p className="font-semibold">{result.icons?.length || 0}</p>
            </div>
            <div>
              <p className="text-sm text-muted-foreground">Background</p>
              <div className="flex items-center gap-2">
                <div 
                  className="w-6 h-6 rounded border"
                  style={{ backgroundColor: result.gridInfo.detectedBackground.color }}
                />
                <p className="font-semibold capitalize">
                  {result.gridInfo.detectedBackground.type}
                </p>
              </div>
            </div>
            <div>
              <p className="text-sm text-muted-foreground">Formats</p>
              <div className="flex gap-2">
                {result.icons[0]?.downloadUrls.png && (
                  <span className="text-xs bg-muted px-2 py-1 rounded">PNG</span>
                )}
                {result.icons[0]?.downloadUrls.svg && (
                  <span className="text-xs bg-muted px-2 py-1 rounded">SVG</span>
                )}
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Icon Grid */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>Extracted Icons</CardTitle>
              <CardDescription>
                Click to select icons for individual download
              </CardDescription>
            </div>
            <div className="flex gap-2">
              <Button variant="ghost" size="sm" onClick={selectAll}>
                Select All
              </Button>
              <Button variant="ghost" size="sm" onClick={deselectAll}>
                Deselect All
              </Button>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4">
            {result.icons?.map((icon) => {
              const isSelected = selectedIcons.has(icon.name)
              const isCopied = copiedIcon === icon.name

              return (
                <div
                  key={icon.name}
                  className={cn(
                    "group relative rounded-lg border-2 transition-all cursor-pointer",
                    isSelected 
                      ? "border-primary bg-primary/5" 
                      : "border-transparent hover:border-muted-foreground/25"
                  )}
                  onClick={() => toggleIconSelection(icon.name)}
                >
                  {/* Selection checkbox */}
                  <div className={cn(
                    "absolute top-2 right-2 w-5 h-5 rounded border-2 transition-all z-10",
                    isSelected 
                      ? "bg-primary border-primary" 
                      : "bg-background border-muted-foreground/50 group-hover:border-muted-foreground"
                  )}>
                    {isSelected && (
                      <Check className="h-3 w-3 text-primary-foreground absolute top-0.5 left-0.5" />
                    )}
                  </div>

                  {/* Icon Preview */}
                  <div className="aspect-square p-4 flex items-center justify-center bg-muted/5">
                    {icon.downloadUrls.png ? (
                      <>
                        <img
                          src={icon.downloadUrls.png}
                          alt={icon.name}
                          className="max-w-full max-h-full object-contain"
                          onError={(e) => {
                            console.error(`Failed to load image for ${icon.name}:`, icon.downloadUrls.png)
                            const parent = e.currentTarget.parentElement
                            if (parent) {
                              e.currentTarget.style.display = 'none'
                              const placeholder = parent.querySelector('.icon-placeholder')
                              if (placeholder) {
                                placeholder.classList.remove('hidden')
                              }
                            }
                          }}
                          onLoad={() => {
                            console.log(`Successfully loaded image for ${icon.name}`)
                          }}
                        />
                        <div className="icon-placeholder hidden flex flex-col items-center justify-center">
                          <FileImage className="h-12 w-12 text-muted-foreground/50 mb-2" />
                          <span className="text-xs text-muted-foreground">Failed to load</span>
                        </div>
                      </>
                    ) : (
                      <FileImage className="h-12 w-12 text-muted-foreground/50" />
                    )}
                  </div>

                  {/* Icon Info */}
                  <div className="p-3 border-t">
                    <div className="flex items-center justify-between mb-2">
                      <p className="text-sm font-medium truncate pr-2" title={icon.name}>
                        {icon.name}
                      </p>
                      <button
                        onClick={(e) => {
                          e.stopPropagation()
                          handleCopyName(icon.name)
                        }}
                        className="text-muted-foreground hover:text-foreground transition-colors"
                      >
                        {isCopied ? (
                          <Check className="h-3 w-3 text-green-500" />
                        ) : (
                          <Copy className="h-3 w-3" />
                        )}
                      </button>
                    </div>
                    
                    <p className="text-xs text-muted-foreground mb-2">
                      Position: {icon.position.row + 1}, {icon.position.col + 1}
                    </p>

                    {/* Download buttons */}
                    <div className="flex gap-1">
                      {icon.downloadUrls.png && (
                        <Button
                          size="sm"
                          variant="ghost"
                          className="flex-1 h-7 text-xs"
                          onClick={(e) => {
                            e.stopPropagation()
                            if (icon.downloadUrls.png) {
                              handleDownload(icon.downloadUrls.png, `${icon.name}.png`)
                            }
                          }}
                        >
                          <File className="h-3 w-3 mr-1" />
                          PNG
                        </Button>
                      )}
                      {icon.downloadUrls.svg && (
                        <Button
                          size="sm"
                          variant="ghost"
                          className="flex-1 h-7 text-xs"
                          onClick={(e) => {
                            e.stopPropagation()
                            if (icon.downloadUrls.svg) {
                              handleDownload(icon.downloadUrls.svg, `${icon.name}.svg`)
                            }
                          }}
                        >
                          <File className="h-3 w-3 mr-1" />
                          SVG
                        </Button>
                      )}
                    </div>
                  </div>
                </div>
              )
            })}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}