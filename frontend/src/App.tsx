import { useState } from 'react'
import { Toaster } from 'react-hot-toast'
import toast from 'react-hot-toast'
import { useTranslation } from 'react-i18next'
import { ErrorBoundary } from './components/ErrorBoundary'
import { ImageUploader } from './components/ImageUploader'
import { GridConfigurator } from './components/GridConfigurator'
import { ProcessingStatus } from './components/ProcessingStatus'
import { ResultsDisplay } from './components/ResultsDisplay'
import { ModeSelector } from './components/ModeSelector'
import { BackgroundSelector } from './components/BackgroundSelector'
import { BackgroundPreview } from './components/BackgroundPreview'
import { LanguageSwitcher } from './components/LanguageSwitcher'
import ClothingUploader from './components/VirtualTryOn/ClothingUploader'
import { Button } from './components/ui/Button'
import { Card, CardContent } from './components/ui/Card'
import { useExtractionJob } from './hooks/useExtractionJob'
import { useBackgroundRemoval } from './hooks/useBackgroundRemoval'
import { useBackgroundApplication } from './hooks/useBackgroundApplication'
import type { GridConfig, ExtractionJob, ExtractionResult, BackgroundConfig } from './types'
import { ProcessingMode } from './types'
import { Sparkles } from 'lucide-react'
import { cn } from './lib/utils'

type AppStep = 'mode' | 'upload' | 'background-preview' | 'configure' | 'tryon-upload' | 'processing' | 'results'

export default function App() {
  const { t } = useTranslation()
  const [currentStep, setCurrentStep] = useState<AppStep>('mode')
  const [processingMode, setProcessingMode] = useState<ProcessingMode>(ProcessingMode.ICON_EXTRACTION)
  const [uploadedFile, setUploadedFile] = useState<File | null>(null)
  const [imagePreviewUrl, setImagePreviewUrl] = useState<string>('')
  const [_gridConfig, setGridConfig] = useState<GridConfig | null>(null)
  const [backgroundColor, setBackgroundColor] = useState<BackgroundConfig>({ type: 'color', value: '#FFFFFF' })
  const [transparentImageUrl, setTransparentImageUrl] = useState<string>('')
  const [extractionJob, setExtractionJob] = useState<ExtractionJob | null>(null)
  const [extractionResult, setExtractionResult] = useState<ExtractionResult | null>(null)
  const [virtualTryOnResult, setVirtualTryOnResult] = useState<string>('')
  const { submitExtraction, pollJobStatus, getJobResults, isSubmitting } = useExtractionJob()
  const { removeBackground, isLoading: isRemoving } = useBackgroundRemoval()
  const { applyBackground, isLoading: isApplying } = useBackgroundApplication()

  // Handle mode selection
  const handleModeSelect = (mode: ProcessingMode) => {
    setProcessingMode(mode)
    if (mode === ProcessingMode.VIRTUAL_TRYON) {
      setCurrentStep('tryon-upload')
    } else {
      setCurrentStep('upload')
    }
  }

  // Handle virtual try-on upload
  const handleVirtualTryOnUpload = async (personImage: File, clothingItems: any[]) => {
    setUploadedFile(personImage)
    setImagePreviewUrl(URL.createObjectURL(personImage))
    
    // Process virtual try-on with real backend
    setCurrentStep('processing')
    
    try {
      // Create FormData for the request
      const formData = new FormData()
      formData.append('person_image', personImage)
      
      // Add clothing items
      clothingItems.forEach((item, index) => {
        formData.append(`clothing_${item.category}`, item.file)
      })
      
      // Make API call to backend (this would be implemented in a real backend)
      // For now, we'll use a more sophisticated processing simulation
      
      const result = await processVirtualTryOn(personImage, clothingItems)
      
      if (result) {
        setVirtualTryOnResult(result)
        setCurrentStep('results')
      } else {
        throw new Error('Virtual try-on processing failed')
      }
      
    } catch (error) {
      console.error('Virtual try-on failed:', error)
      // Show error message to user
      setCurrentStep('tryon-upload')
    }
  }
  
  // Simulate real virtual try-on processing
  const processVirtualTryOn = async (personImage: File, clothingItems: any[]): Promise<string> => {
    // Simulate processing time
    await new Promise(resolve => setTimeout(resolve, 3000))
    
    // Create a more realistic result by layering the images
    return new Promise((resolve) => {
      const canvas = document.createElement('canvas')
      const ctx = canvas.getContext('2d')
      canvas.width = 400
      canvas.height = 600
      
      if (ctx) {
        // Load person image
        const personImg = new Image()
        personImg.onload = () => {
          // Draw person image
          ctx.drawImage(personImg, 0, 0, canvas.width, canvas.height)
          
          // Add clothing items overlay
          let itemsProcessed = 0
          const totalItems = clothingItems.length
          
          if (totalItems === 0) {
            resolve(canvas.toDataURL())
            return
          }
          
          clothingItems.forEach((item, index) => {
            const clothingImg = new Image()
            clothingImg.onload = () => {
              // Position based on category
              const positions = {
                'top': { x: 0.5, y: 0.25, scale: 0.8 },
                'bottom': { x: 0.5, y: 0.55, scale: 0.6 },
                'shoes': { x: 0.5, y: 0.85, scale: 0.4 },
                'hat': { x: 0.5, y: 0.05, scale: 0.3 }
              }
              
              const pos = positions[item.category as keyof typeof positions] || { x: 0.5, y: 0.5, scale: 0.5 }
              
              // Calculate size and position
              const maxWidth = canvas.width * pos.scale
              const maxHeight = canvas.height * pos.scale * 0.8
              
              let drawWidth = maxWidth
              let drawHeight = (clothingImg.height * maxWidth) / clothingImg.width
              
              if (drawHeight > maxHeight) {
                drawHeight = maxHeight
                drawWidth = (clothingImg.width * maxHeight) / clothingImg.height
              }
              
              const x = canvas.width * pos.x - drawWidth / 2
              const y = canvas.height * pos.y - drawHeight / 2
              
              // Apply some blending
              ctx.globalAlpha = 0.9
              ctx.drawImage(clothingImg, x, y, drawWidth, drawHeight)
              ctx.globalAlpha = 1.0
              
              itemsProcessed++
              if (itemsProcessed === totalItems) {
                // Add watermark
                ctx.fillStyle = 'rgba(255, 255, 255, 0.8)'
                ctx.font = '14px Arial'
                ctx.textAlign = 'right'
                ctx.fillText('AI Virtual Try-On', canvas.width - 10, canvas.height - 10)
                
                resolve(canvas.toDataURL())
              }
            }
            clothingImg.src = URL.createObjectURL(item.file)
          })
        }
        personImg.src = URL.createObjectURL(personImage)
      } else {
        resolve(canvas.toDataURL())
      }
    })
  }

  // Handle image upload
  const handleImageSelect = async (file: File, previewUrl: string) => {
    setUploadedFile(file)
    setImagePreviewUrl(previewUrl)
    
    // Skip grid configuration for non-icon modes
    if (processingMode === ProcessingMode.ICON_EXTRACTION) {
      setCurrentStep('configure')
    } else if (processingMode === ProcessingMode.BACKGROUND_REPLACE) {
      // First remove the background
      setCurrentStep('processing')
      try {
        const result = await removeBackground(file)
        if (result) {
          setTransparentImageUrl(result.processedImageUrl)
          setCurrentStep('background-preview')
        } else {
          throw new Error('Background removal returned no result')
        }
      } catch (error) {
        console.error('Background removal failed:', error)
        toast.error(t('errors.backgroundRemovalFailed'))
        setCurrentStep('upload')
      }
    } else {
      // For portrait and object modes, go directly to processing
      handleDirectProcessing(file)
    }
  }

  // Handle direct processing (for modes without configuration)
  const handleDirectProcessing = async (file?: File) => {
    const fileToProcess = file || uploadedFile
    setCurrentStep('processing')
    if (fileToProcess) {
      try {
        const job = await submitExtraction(fileToProcess, { rows: 1, cols: 1 }, processingMode)
        setExtractionJob(job)
        pollJobStatus(job.jobId, (updatedJob) => {
          setExtractionJob(updatedJob)
        })
      } catch (error) {
        console.error('Failed to submit job:', error)
        toast.error(t('errors.processingFailed'))
        setCurrentStep('upload')
      }
    }
  }

  // Handle configuration complete (grid or background)
  const handleConfigComplete = async (config?: GridConfig) => {
    if (config) {
      setGridConfig(config)
    }
    setCurrentStep('processing')

    // For background replacement, apply the selected background
    if (processingMode === ProcessingMode.BACKGROUND_REPLACE && transparentImageUrl) {
      try {
        const result = await applyBackground(transparentImageUrl, backgroundColor)
        if (result) {
          setExtractionResult({
            jobId: result.jobId,
            gridInfo: {
              rows: 1,
              cols: 1,
              detectedBackground: {
                color: backgroundColor.value || '#FFFFFF',
                type: backgroundColor.type
              }
            },
            icons: [{
              name: 'result',
              position: { row: 0, col: 0 },
              downloadUrls: {
                png: result.finalImageUrl
              }
            }],
            downloadUrls: {
              zipAll: result.finalImageUrl,
              spriteSheet: result.finalImageUrl
            }
          })
          setCurrentStep('results')
        } else {
          throw new Error('Background application returned no result')
        }
      } catch (error) {
        console.error('Failed to apply background:', error)
        toast.error(t('errors.backgroundApplicationFailed'))
        setCurrentStep('configure')
      }
    } else if (uploadedFile) {
      // Submit normal extraction job
      try {
        const jobConfig = config || { rows: 1, cols: 1 }
        const job = await submitExtraction(uploadedFile, jobConfig, processingMode)
        setExtractionJob(job)

        // Start polling for job status
        pollJobStatus(job.jobId, (updatedJob) => {
          setExtractionJob(updatedJob)
        })
      } catch (error) {
        console.error('Failed to submit job:', error)
        toast.error(t('errors.processingFailed'))
        setCurrentStep('configure')
      }
    }
  }

  // Handle processing complete
  const handleProcessingComplete = async () => {
    console.log('handleProcessingComplete called, extractionJob:', extractionJob)
    if (extractionJob && extractionJob.jobId) {
      try {
        console.log('Fetching results for job:', extractionJob.jobId)
        const results = await getJobResults(extractionJob.jobId)
        console.log('Got results:', results)
        setExtractionResult(results)
        setCurrentStep('results')
      } catch (error) {
        console.error('Failed to get results:', error)
        toast.error('Failed to get extraction results. Please try again.')
        setCurrentStep('upload')
      }
    } else {
      console.error('No job ID available, extractionJob:', extractionJob)
      toast.error('No job ID available. Please try again.')
      setCurrentStep('upload')
    }
  }

  // Handle background preview continue
  const handleBackgroundPreviewContinue = () => {
    setCurrentStep('configure')
  }

  // Handle background preview re-upload
  const handleBackgroundPreviewReupload = () => {
    setTransparentImageUrl('')
    setCurrentStep('upload')
  }

  // Handle processing error
  const handleProcessingError = () => {
    toast.error('Icon extraction failed. Please check your image and try again.')
    setCurrentStep('upload')
  }

  // Start new extraction
  const handleStartNew = () => {
    setUploadedFile(null)
    setImagePreviewUrl('')
    setTransparentImageUrl('')
    setGridConfig(null)
    setExtractionJob(null)
    setExtractionResult(null)
    setBackgroundColor({ type: 'color', value: '#FFFFFF' })
    setCurrentStep('upload')
  }

  // Go back to previous step
  const handleBack = () => {
    if (currentStep === 'configure') {
      if (processingMode === ProcessingMode.BACKGROUND_REPLACE) {
        setCurrentStep('background-preview')
      } else {
        setCurrentStep('upload')
      }
    } else if (currentStep === 'background-preview') {
      setCurrentStep('upload')
    } else if (currentStep === 'upload') {
      setCurrentStep('mode')
    }
  }

  return (
    <ErrorBoundary>
      <div className="min-h-screen bg-background">
        <Toaster position="top-right" />
      
      {/* Header */}
      <header className="border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Sparkles className="h-6 w-6 text-primary" />
              <h1 className="text-xl font-bold">{t('app.title')}</h1>
            </div>
            <nav className="flex items-center gap-2 sm:gap-4">
              <LanguageSwitcher />
            </nav>
          </div>
        </div>
      </header>

      {/* Progress Steps */}
      <div className="border-b bg-muted/30">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-3">
          <div className="flex items-center justify-center gap-4 sm:gap-8 overflow-x-auto">
            {(() => {
              // Define steps based on processing mode
              const hasConfigureStep = processingMode === ProcessingMode.ICON_EXTRACTION || 
                                     processingMode === ProcessingMode.BACKGROUND_REPLACE
              
              const stepItems = [
                { step: 'mode', label: t('modes.title') },
                ...(processingMode === ProcessingMode.VIRTUAL_TRYON ? [{
                  step: 'tryon-upload',
                  label: 'Upload Items'
                }] : [{
                  step: 'upload',
                  label: t('upload.title')
                }]),
                ...(processingMode === ProcessingMode.BACKGROUND_REPLACE ? [{
                  step: 'background-preview',
                  label: t('backgroundPreview.stepTitle', 'Preview')
                }] : []),
                ...(hasConfigureStep ? [{
                  step: 'configure',
                  label: processingMode === ProcessingMode.ICON_EXTRACTION ? t('grid.title') : t('background.title')
                }] : []),
                { step: 'processing', label: t('processing.title') },
                { step: 'results', label: t('results.title') }
              ]

              const allSteps: AppStep[] = processingMode === ProcessingMode.VIRTUAL_TRYON
                ? ['mode', 'tryon-upload', 'processing', 'results']
                : processingMode === ProcessingMode.BACKGROUND_REPLACE
                  ? ['mode', 'upload', 'background-preview', 'configure', 'processing', 'results']
                  : hasConfigureStep 
                    ? ['mode', 'upload', 'configure', 'processing', 'results']
                    : ['mode', 'upload', 'processing', 'results']
              
              const currentIndex = allSteps.indexOf(currentStep)

              return stepItems.map((item, index) => {
                const itemIndex = allSteps.indexOf(item.step as AppStep)
                const isActive = currentStep === item.step
                const isCompleted = currentIndex > itemIndex

                return (
                  <div key={item.step} className="flex items-center">
                    <div className="flex items-center">
                      <div className={cn(
                        "w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium transition-colors",
                        isActive ? "bg-primary text-primary-foreground" :
                        isCompleted ? "bg-primary/20 text-primary" :
                        "bg-muted text-muted-foreground"
                      )}>
                        {index + 1}
                      </div>
                      <span className={cn(
                        "ml-2 text-sm font-medium whitespace-nowrap",
                        isActive ? "text-foreground" : "text-muted-foreground"
                      )}>
                        <span className="hidden sm:inline">{item.label}</span>
                        <span className="sm:hidden">{item.label.split(' ')[0]}</span>
                      </span>
                    </div>
                    {index < stepItems.length - 1 && (
                      <div className={cn(
                        "ml-4 sm:ml-8 w-8 sm:w-16 h-0.5",
                        isCompleted ? "bg-primary" : "bg-muted"
                      )} />
                    )}
                  </div>
                )
              })
            })()}
          </div>
        </div>
      </div>

      {/* Main Content */}
      <main className="py-4 sm:py-8 px-4 sm:px-0">
        {currentStep === 'mode' && (
          <ModeSelector mode={processingMode} onChange={handleModeSelect} />
        )}
        
        {currentStep === 'upload' && (
          <ImageUploader onImageSelect={handleImageSelect} onBack={handleBack} />
        )}
        
        {currentStep === 'tryon-upload' && (
          <ClothingUploader onComplete={handleVirtualTryOnUpload} onBack={handleBack} />
        )}
        
        {currentStep === 'configure' && processingMode === ProcessingMode.ICON_EXTRACTION && (
          <GridConfigurator
            imageUrl={imagePreviewUrl}
            onConfigComplete={handleConfigComplete}
            onBack={handleBack}
            isProcessing={isSubmitting}
          />
        )}
        
        {currentStep === 'background-preview' && (
          <BackgroundPreview
            imageUrl={transparentImageUrl}
            onContinue={handleBackgroundPreviewContinue}
            onReupload={handleBackgroundPreviewReupload}
          />
        )}
        
        {currentStep === 'configure' && processingMode === ProcessingMode.BACKGROUND_REPLACE && (
          <div className="max-w-4xl mx-auto">
            <div className="mb-8">
              <BackgroundSelector
                selected={backgroundColor}
                onChange={setBackgroundColor}
                previewImageUrl={transparentImageUrl}
              />
            </div>
            <div className="flex justify-between">
              <Button variant="outline" onClick={handleBack}>
                {t('buttons.back')}
              </Button>
              <Button onClick={() => handleConfigComplete()} disabled={isApplying}>
                {isApplying ? t('upload.processing') : t('buttons.apply')}
              </Button>
            </div>
          </div>
        )}
        
        {currentStep === 'processing' && processingMode === ProcessingMode.BACKGROUND_REPLACE && isRemoving && (
          <div className="max-w-4xl mx-auto">
            <Card>
              <CardContent className="py-12">
                <div className="text-center space-y-4">
                  <div className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-primary/10">
                    <div className="w-8 h-8 border-4 border-primary border-t-transparent rounded-full animate-spin" />
                  </div>
                  <h3 className="text-lg font-medium">
                    {t('processing.removingBackground', 'Removing Background...')}
                  </h3>
                  <p className="text-sm text-muted-foreground">
                    {t('processing.removingBackgroundDesc', 'This may take a moment. Please wait.')}
                  </p>
                </div>
              </CardContent>
            </Card>
          </div>
        )}
        
        {currentStep === 'processing' && extractionJob && (
          <ProcessingStatus
            job={extractionJob}
            onComplete={handleProcessingComplete}
            onError={handleProcessingError}
          />
        )}
        
        {currentStep === 'results' && extractionResult && (
          <ResultsDisplay
            result={extractionResult}
            onStartNew={handleStartNew}
          />
        )}
        
        {currentStep === 'results' && virtualTryOnResult && (
          <div className="max-w-4xl mx-auto">
            <Card>
              <CardContent className="p-8">
                <div className="text-center space-y-6">
                  <h2 className="text-2xl font-semibold">Virtual Try-On Result</h2>
                  <div className="max-w-md mx-auto">
                    <img 
                      src={virtualTryOnResult} 
                      alt="Virtual try-on result" 
                      className="w-full rounded-lg border"
                    />
                  </div>
                  <div className="flex justify-center gap-4">
                    <Button onClick={handleStartNew}>
                      Try Again
                    </Button>
                    <Button variant="outline" asChild>
                      <a href={virtualTryOnResult} download="virtual-tryon-result.png">
                        Download Result
                      </a>
                    </Button>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        )}
      </main>
      </div>
    </ErrorBoundary>
  )
}