import { useState, useEffect } from 'react'
import { Toaster } from 'react-hot-toast'
import toast from 'react-hot-toast'
import { useTranslation } from 'node_modules/react-i18next'
import { ErrorBoundary } from './components/ErrorBoundary'
import { ImageUploader } from './components/ImageUploader'
import { GridConfigurator } from './components/GridConfigurator'
import { ProcessingStatus } from './components/ProcessingStatus'
import { ResultsDisplay } from './components/ResultsDisplay'
import { ModeSelector } from './components/ModeSelector'
import { BackgroundSelector } from './components/BackgroundSelector'
import { LanguageSwitcher } from './components/LanguageSwitcher'
import { LoginPage } from './components/LoginPage'
import { UserDashboard } from './components/UserDashboard'
import { useExtractionJob } from './hooks/useExtractionJob'
import { useBackgroundApplication } from './hooks/useBackgroundApplication'
import { useAuth } from './hooks/useAuth'
import type { GridConfig, ExtractionJob, ExtractionResult, BackgroundConfig } from './types'
import { ProcessingMode } from './types'
import { Sparkles, User, LogOut } from 'lucide-react'
import { cn } from './lib/utils'

type AppStep = 'mode' | 'upload' | 'configure' | 'processing' | 'background' | 'results' | 'login' | 'dashboard'

export default function App() {
  const { t } = useTranslation()
  const { user, logout, refreshUser } = useAuth()
  const [currentStep, setCurrentStep] = useState<AppStep>('mode')
  const [processingMode, setProcessingMode] = useState<ProcessingMode>(ProcessingMode.ICON_EXTRACTION)
  const [uploadedFile, setUploadedFile] = useState<File | null>(null)
  const [imagePreviewUrl, setImagePreviewUrl] = useState<string>('')
  const [_gridConfig, setGridConfig] = useState<GridConfig | null>(null)
  const [backgroundConfig, setBackgroundConfig] = useState<BackgroundConfig>({ type: 'color', value: '#FFFFFF' })
  const [extractionJob, setExtractionJob] = useState<ExtractionJob | null>(null)
  const [extractionResult, setExtractionResult] = useState<ExtractionResult | null>(null)
  const [showUserMenu, setShowUserMenu] = useState(false)
  const { submitExtraction, pollJobStatus, getJobResults, isSubmitting } = useExtractionJob()
  const { applyBackground, isLoading: isApplyingBackground } = useBackgroundApplication()

  // Close user menu when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      const target = event.target as HTMLElement
      if (!target.closest('.user-menu-container')) {
        setShowUserMenu(false)
      }
    }

    if (showUserMenu) {
      document.addEventListener('click', handleClickOutside)
      return () => document.removeEventListener('click', handleClickOutside)
    }
  }, [showUserMenu])

  // Handle OAuth redirect
  useEffect(() => {
    const urlParams = new URLSearchParams(window.location.search)
    const authSuccess = urlParams.get('auth')
    if (authSuccess === 'success') {
      toast.success('Login successful!')
      window.history.replaceState({}, document.title, window.location.pathname)
    }
  }, [])

  // Handle mode selection
  const handleModeSelect = (mode: ProcessingMode) => {
    setProcessingMode(mode)
    setCurrentStep('upload')
  }


  // Handle image upload
  const handleImageSelect = async (file: File, previewUrl: string) => {
    setUploadedFile(file)
    setImagePreviewUrl(previewUrl)
    
    // Grid configuration only for icon extraction mode
    if (processingMode === ProcessingMode.ICON_EXTRACTION) {
      setCurrentStep('configure')
    } else {
      // For portrait and object modes, go directly to processing
      await handleDirectProcessing(file)
    }
  }

  // Handle direct processing (for modes without configuration)
  const handleDirectProcessing = async (file?: File) => {
    const fileToProcess = file || uploadedFile
    console.log('handleDirectProcessing called with mode:', processingMode, 'file:', fileToProcess?.name)
    setCurrentStep('processing')
    if (fileToProcess) {
      try {
        const job = await submitExtraction(fileToProcess, { rows: 1, cols: 1 }, processingMode)
        console.log('Direct processing job submitted:', job)
        console.log('Job type:', typeof job, 'Has jobId:', !!job?.jobId)
        console.log('Job jobId value:', job?.jobId)
        console.log('Job job_id value:', (job as any)?.job_id)
        setExtractionJob(job)
        
        if (job && job.jobId) {
          pollJobStatus(job.jobId, (updatedJob) => {
            console.log('Direct processing job update:', updatedJob)
            setExtractionJob(updatedJob)
          })
        } else {
          console.error('Job submitted but no jobId found:', job)
          toast.error('Failed to get job ID from server response')
        }
      } catch (error) {
        console.error('Failed to submit job:', error)
        toast.error(t('errors.processingFailed'))
        setCurrentStep('upload')
      }
    }
  }

  // Handle configuration complete (grid configuration for icon extraction)
  const handleConfigComplete = async (config?: GridConfig) => {
    if (config) {
      setGridConfig(config)
    }
    setCurrentStep('processing')

    if (uploadedFile) {
      try {
        const jobConfig = config || { rows: 1, cols: 1 }
        const job = await submitExtraction(uploadedFile, jobConfig, processingMode)
        console.log('Grid config job submitted:', job)
        console.log('Job jobId value:', job?.jobId)
        console.log('Job job_id value:', (job as any)?.job_id)
        setExtractionJob(job)

        // Start polling for job status
        if (job && job.jobId) {
          pollJobStatus(job.jobId, (updatedJob) => {
            setExtractionJob(updatedJob)
          })
        } else {
          console.error('Job submitted but no jobId found:', job)
          toast.error('Failed to get job ID from server response')
        }
      } catch (error) {
        console.error('Failed to submit job:', error)
        toast.error(t('errors.processingFailed'))
        setCurrentStep('configure')
      }
    }
  }

  // Handle processing complete - goes to background selection for portrait/object modes, directly to results for icon extraction
  const handleProcessingComplete = async () => {
    console.log('handleProcessingComplete called, extractionJob:', extractionJob)
    if (extractionJob && extractionJob.jobId) {
      try {
        console.log('Fetching results for job:', extractionJob.jobId)
        const results = await getJobResults(extractionJob.jobId)
        console.log('Got results:', results)
        
        // Since the API might not return the mode, we need to preserve it from our local state
        const resultsWithMode = {
          ...results,
          mode: processingMode
        }
        console.log('Results with mode:', resultsWithMode)
        setExtractionResult(resultsWithMode)
        
        // Refresh user data to update points balance after successful extraction
        if (user) {
          try {
            await refreshUser()
            console.log('User points refreshed after extraction')
          } catch (error) {
            console.error('Failed to refresh user points:', error)
          }
        }
        
        // Skip background selection for icon extraction mode
        if (processingMode === ProcessingMode.ICON_EXTRACTION) {
          setCurrentStep('results')
        } else {
          setCurrentStep('background')
        }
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

  // Handle background selection
  const handleBackgroundSelect = async (config: BackgroundConfig) => {
    setBackgroundConfig(config)
    
    if (!extractionResult) {
      toast.error('No processed image available')
      return
    }

    try {
      // Get the job ID for background application
      const jobId = extractionResult.jobId
      
      if (!jobId) {
        toast.error('No job ID available')
        return
      }

      console.log('Applying background to job:', jobId, 'with config:', config)
      
      // Get the processed image URL from the extraction result
      // For portrait/object modes, the result is in the first icon
      let processedImageUrl = null
      
      if (extractionResult.icons && extractionResult.icons.length > 0) {
        // Portrait/Object modes return a single icon
        processedImageUrl = extractionResult.icons[0].downloadUrls?.png
      } else if (extractionResult.processedImageUrl) {
        processedImageUrl = extractionResult.processedImageUrl
      } else if (extractionResult.processedImage?.url) {
        processedImageUrl = extractionResult.processedImage.url
      }
      
      // Convert full URL to relative path if needed
      if (processedImageUrl && processedImageUrl.startsWith('http')) {
        const url = new URL(processedImageUrl)
        processedImageUrl = url.pathname
      }
      
      console.log('Using processed image URL:', processedImageUrl)
      
      if (!processedImageUrl) {
        toast.error('No processed image available')
        return
      }
      
      // Apply the background
      const result = await applyBackground(jobId, config, processedImageUrl, processingMode)
      
      if (result) {
        // Update the extraction result with the new combined image
        // Update processedImage to display the new result
        setExtractionResult({
          ...extractionResult,
          finalImageUrl: result.finalImageUrl,
          processedImage: {
            url: result.finalImageUrl,
            metadata: extractionResult.processedImage?.metadata || {
              width: 0,
              height: 0,
              format: 'png'
            }
          },
          downloadUrls: {
            ...extractionResult.downloadUrls,
            processed: result.finalImageUrl
          }
        })
        
        toast.success('Background applied successfully!')
        setCurrentStep('results')
      } else {
        throw new Error('Background application returned no result')
      }
    } catch (error) {
      console.error('Failed to apply background:', error)
      toast.error('Failed to apply background. Please try again.')
    }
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
    setGridConfig(null)
    setExtractionJob(null)
    setExtractionResult(null)
    setBackgroundConfig({ type: 'color', value: '#FFFFFF' })
    setCurrentStep('mode')
  }

  // Go back to previous step
  const handleBack = () => {
    if (currentStep === 'configure') {
      setCurrentStep('upload')
    } else if (currentStep === 'background') {
      setCurrentStep('processing')
    } else if (currentStep === 'upload') {
      setCurrentStep('mode')
    } else if (currentStep === 'results') {
      // For icon extraction, go back to processing (skipping background)
      // For other modes, go back to background
      if (processingMode === ProcessingMode.ICON_EXTRACTION) {
        setCurrentStep('processing')
      } else {
        setCurrentStep('background')
      }
    }
  }

  return (
    <ErrorBoundary>
      <div className="min-h-screen bg-background">
        <Toaster position="top-right" />
      
      {/* Header */}
      <header className={cn("border-b", currentStep === 'mode' && "border-transparent")}>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-4">
          <div className="flex items-center justify-between">
            <div 
              className="flex items-center gap-3 cursor-pointer"
              onClick={() => setCurrentStep('mode')}
            >
              <Sparkles className="h-6 w-6 text-primary" />
              <h1 className="text-xl font-bold">{t('app.title')}</h1>
            </div>
            <nav className="flex items-center gap-2 sm:gap-4">
              <LanguageSwitcher />
              {user ? (
                <div className="relative user-menu-container">
                  <button
                    onClick={() => setShowUserMenu(!showUserMenu)}
                    className="flex items-center gap-2 px-3 py-2 rounded-lg hover:bg-gray-100 transition-colors"
                  >
                    <User className="h-5 w-5" />
                    <span className="hidden sm:inline text-sm font-medium">
                      {user.points_balance} points
                    </span>
                  </button>
                  {showUserMenu && (
                    <div className="absolute right-0 mt-2 w-48 bg-white rounded-lg shadow-lg border border-gray-200 py-1 z-50">
                      <button
                        onClick={() => {
                          setCurrentStep('dashboard')
                          setShowUserMenu(false)
                        }}
                        className="w-full text-left px-4 py-2 text-sm hover:bg-gray-100"
                      >
                        Dashboard
                      </button>
                      <button
                        onClick={() => {
                          logout()
                          setShowUserMenu(false)
                        }}
                        className="w-full text-left px-4 py-2 text-sm hover:bg-gray-100 flex items-center gap-2"
                      >
                        <LogOut className="h-4 w-4" />
                        Sign out
                      </button>
                    </div>
                  )}
                </div>
              ) : (
                <button
                  onClick={() => setCurrentStep('login')}
                  className="px-4 py-2 text-sm font-medium text-white bg-gradient-to-r from-purple-500 to-primary rounded-lg hover:shadow-lg transform hover:-translate-y-0.5 transition-all duration-200"
                >
                  Sign in
                </button>
              )}
            </nav>
          </div>
        </div>
      </header>

      {/* Progress Steps - Only show when not on mode selection, login, or dashboard */}
      {currentStep !== 'mode' && currentStep !== 'login' && currentStep !== 'dashboard' && (
        <div className="border-b bg-muted/30">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 py-3">
            <div className="flex items-center justify-center gap-4 sm:gap-8 overflow-x-auto">
            {(() => {
              // Define steps based on processing mode
              const hasConfigureStep = processingMode === ProcessingMode.ICON_EXTRACTION
              
              const stepItems = [
                { step: 'mode', label: t('modes.title') },
                { step: 'upload', label: t('upload.title') },
                ...(hasConfigureStep ? [{
                  step: 'configure',
                  label: t('grid.title')
                }] : []),
                { step: 'processing', label: t('processing.title') },
                ...(processingMode === ProcessingMode.ICON_EXTRACTION 
                  ? [{ step: 'results', label: 'Download' }]
                  : [
                      { step: 'background', label: 'Background' },
                      { step: 'results', label: t('results.title') }
                    ]
                )
              ]

              const allSteps: AppStep[] = processingMode === ProcessingMode.ICON_EXTRACTION
                ? ['mode', 'upload', 'configure', 'processing', 'results']
                : ['mode', 'upload', 'processing', 'background', 'results']
              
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
      )}

      {/* Main Content */}
      <main className="py-4 sm:py-8 px-4 sm:px-0">
        {currentStep === 'login' && (
          <LoginPage onClose={() => setCurrentStep('mode')} />
        )}
        
        {currentStep === 'dashboard' && (
          <UserDashboard onBack={() => setCurrentStep('mode')} />
        )}
        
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
        
        {currentStep === 'background' && extractionResult && (
          <div className="max-w-4xl mx-auto">
            <div className="text-center mb-8">
              <h2 className="text-2xl font-semibold text-gray-900 mb-2">
                Choose Background
              </h2>
              <p className="text-gray-600">
                Select a background for your processed image
              </p>
            </div>
            <BackgroundSelector 
              selected={backgroundConfig}
              onChange={setBackgroundConfig}
              previewImageUrl={(() => {
                // For portrait and object modes, use the processed image without background
                if (processingMode === ProcessingMode.PORTRAIT_REMOVAL || 
                    processingMode === ProcessingMode.OBJECT_SEGMENTATION) {
                  // Look for processed image URL in the result
                  const previewUrl = extractionResult.processedImage?.url || 
                                   extractionResult.processedImageUrl || 
                                   extractionResult?.icons?.[0]?.downloadUrls?.png;
                  return previewUrl;
                }
                // For icon extraction, use the first icon
                const previewUrl = extractionResult?.icons?.[0]?.downloadUrls?.png;
                console.log('Icon mode preview URL:', previewUrl);
                console.log('Extraction result:', extractionResult);
                return previewUrl;
              })()}
            />
            <div className="flex justify-between mt-8">
              <button 
                onClick={() => setCurrentStep('processing')}
                className="px-6 py-2 border border-gray-300 rounded-lg hover:bg-gray-50"
              >
                Back
              </button>
              <button 
                onClick={() => handleBackgroundSelect(backgroundConfig)}
                disabled={isApplyingBackground}
                className="px-6 py-3 bg-gradient-to-r from-purple-500 to-primary-500 text-white font-semibold rounded-lg hover:shadow-lg transform hover:-translate-y-0.5 transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none"
              >
                {isApplyingBackground ? 'Applying Background...' : 'Apply & Download'}
              </button>
            </div>
          </div>
        )}
        
        {currentStep === 'processing' && (
          <ProcessingStatus
            job={extractionJob || { 
              jobId: 'initializing', 
              status: 'pending',
              createdAt: new Date().toISOString(),
              updatedAt: new Date().toISOString()
            }}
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