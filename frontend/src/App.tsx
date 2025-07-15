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
import { Button } from './components/ui/Button'
import { Card, CardContent } from './components/ui/Card'
import { useExtractionJob } from './hooks/useExtractionJob'
import { useBackgroundRemoval } from './hooks/useBackgroundRemoval'
import { useBackgroundApplication } from './hooks/useBackgroundApplication'
import type { GridConfig, ExtractionJob, ExtractionResult, BackgroundConfig } from './types'
import { ProcessingMode } from './types'
import { Sparkles } from 'lucide-react'
import { cn } from './lib/utils'

type AppStep = 'mode' | 'upload' | 'background-preview' | 'configure' | 'processing' | 'results'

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
  const { submitExtraction, pollJobStatus, getJobResults, isSubmitting } = useExtractionJob()
  const { removeBackground, isLoading: isRemoving } = useBackgroundRemoval()
  const { applyBackground, isLoading: isApplying } = useBackgroundApplication()

  // Handle mode selection
  const handleModeSelect = (mode: ProcessingMode) => {
    setProcessingMode(mode)
    setCurrentStep('upload')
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
                { step: 'upload', label: t('upload.title') },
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

              const allSteps: AppStep[] = processingMode === ProcessingMode.BACKGROUND_REPLACE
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
      </main>
      </div>
    </ErrorBoundary>
  )
}