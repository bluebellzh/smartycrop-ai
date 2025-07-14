import { useState } from 'react'
import { Toaster } from 'react-hot-toast'
import toast from 'react-hot-toast'
import { ErrorBoundary } from './components/ErrorBoundary'
import { ImageUploader } from './components/ImageUploader'
import { GridConfigurator } from './components/GridConfigurator'
import { ProcessingStatus } from './components/ProcessingStatus'
import { ResultsDisplay } from './components/ResultsDisplay'
import { Button } from './components/ui/Button'
import { useExtractionJob } from './hooks/useExtractionJob'
import type { GridConfig, ExtractionJob, ExtractionResult } from './types'
import { Sparkles } from 'lucide-react'

type AppStep = 'upload' | 'configure' | 'processing' | 'results'

export default function App() {
  const [currentStep, setCurrentStep] = useState<AppStep>('upload')
  const [uploadedFile, setUploadedFile] = useState<File | null>(null)
  const [imagePreviewUrl, setImagePreviewUrl] = useState<string>('')
  const [_gridConfig, setGridConfig] = useState<GridConfig | null>(null)
  const [extractionJob, setExtractionJob] = useState<ExtractionJob | null>(null)
  const [extractionResult, setExtractionResult] = useState<ExtractionResult | null>(null)
  const { submitExtraction, pollJobStatus, getJobResults, isSubmitting } = useExtractionJob()

  // Handle image upload
  const handleImageSelect = (file: File, previewUrl: string) => {
    setUploadedFile(file)
    setImagePreviewUrl(previewUrl)
    setCurrentStep('configure')
  }

  // Handle grid configuration complete
  const handleGridConfigComplete = async (config: GridConfig) => {
    setGridConfig(config)
    setCurrentStep('processing')

    // Submit extraction job
    if (uploadedFile) {
      try {
        const job = await submitExtraction(uploadedFile, config)
        setExtractionJob(job)

        // Start polling for job status
        pollJobStatus(job.jobId, (updatedJob) => {
          setExtractionJob(updatedJob)
        })
      } catch (error) {
        console.error('Failed to submit extraction:', error)
        toast.error('Failed to submit extraction job. Please try again.')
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
    setCurrentStep('upload')
  }

  // Go back to previous step
  const handleBack = () => {
    if (currentStep === 'configure') {
      setCurrentStep('upload')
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
              <h1 className="text-xl font-bold">Icon Extractor</h1>
            </div>
            <nav className="flex items-center gap-2 sm:gap-6">
              <div className="hidden md:flex items-center gap-6">
                <a href="#" className="text-sm text-muted-foreground hover:text-foreground transition-colors">
                  Documentation
                </a>
                <a href="#" className="text-sm text-muted-foreground hover:text-foreground transition-colors">
                  API
                </a>
              </div>
              <Button size="sm">Sign In</Button>
            </nav>
          </div>
        </div>
      </header>

      {/* Progress Steps */}
      <div className="border-b bg-muted/30">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-3">
          <div className="flex items-center justify-center gap-4 sm:gap-8 overflow-x-auto">
            {[
              { step: 'upload', label: 'Upload Image' },
              { step: 'configure', label: 'Configure Grid' },
              { step: 'processing', label: 'Processing' },
              { step: 'results', label: 'Results' }
            ].map((item, index) => {
              const steps: AppStep[] = ['upload', 'configure', 'processing', 'results']
              const currentIndex = steps.indexOf(currentStep)
              const itemIndex = steps.indexOf(item.step as AppStep)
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
                  {index < 3 && (
                    <div className={cn(
                      "ml-4 sm:ml-8 w-8 sm:w-16 h-0.5",
                      isCompleted ? "bg-primary" : "bg-muted"
                    )} />
                  )}
                </div>
              )
            })}
          </div>
        </div>
      </div>

      {/* Main Content */}
      <main className="py-4 sm:py-8 px-4 sm:px-0">
        {currentStep === 'upload' && (
          <ImageUploader onImageSelect={handleImageSelect} />
        )}
        
        {currentStep === 'configure' && (
          <GridConfigurator
            imageUrl={imagePreviewUrl}
            onConfigComplete={handleGridConfigComplete}
            onBack={handleBack}
            isProcessing={isSubmitting}
          />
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

function cn(...classes: string[]) {
  return classes.filter(Boolean).join(' ')
}