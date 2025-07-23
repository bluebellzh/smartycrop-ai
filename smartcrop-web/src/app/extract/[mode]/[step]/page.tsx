'use client'

import { use, useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { motion } from 'framer-motion'
import Image from 'next/image'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import { apiClient } from '@/lib/api'
import { useAuth } from '@/contexts/AuthContext'
import { 
  Sparkles, ArrowLeft, ArrowRight, Download, Grid3X3, 
  Palette, CheckCircle, XCircle, RefreshCw, Loader2 
} from 'lucide-react'

interface StepPageProps {
  params: Promise<{
    mode: string
    step: string
  }>
}

interface JobData {
  jobId: string
  mode: string
  uploadedFile?: File
  previewUrl?: string
  gridConfig?: {
    rows: number
    cols: number
  }
  results?: {
    extracted_icons?: string[]
    removed_background?: string
    result_url?: string
  }
}

// Store job data in session storage
const JOB_DATA_KEY = 'smartcrop_job_data'

const getJobData = (): JobData | null => {
  if (typeof window === 'undefined') return null
  const data = sessionStorage.getItem(JOB_DATA_KEY)
  return data ? JSON.parse(data) : null
}

const setJobData = (data: JobData) => {
  if (typeof window !== 'undefined') {
    sessionStorage.setItem(JOB_DATA_KEY, JSON.stringify(data))
  }
}

export default function StepPage({ params }: StepPageProps) {
  const { mode, step } = use(params)
  const router = useRouter()
  const { user, refreshUser } = useAuth()
  const [jobData, setLocalJobData] = useState<JobData | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState('')
  const [pollStatus, setPollStatus] = useState<{
    status: string
    progress?: number
    message?: string
  } | null>(null)
  const [backgroundType, setBackgroundType] = useState<'transparent' | 'color' | 'image'>('transparent')
  const [backgroundColor, setBackgroundColor] = useState('#FFFFFF')

  // Load job data on mount
  useEffect(() => {
    const data = getJobData()
    if (!data && step !== 'upload') {
      // If no job data and not on upload step, redirect to upload
      router.push(`/extract?mode=${mode}`)
    } else {
      setLocalJobData(data)
    }
  }, [mode, step, router])

  // Polling for processing status
  useEffect(() => {
    if (step === 'processing' && jobData?.jobId) {
      const pollInterval = setInterval(async () => {
        try {
          const status = await apiClient.getExtractionStatus(jobData.jobId)
          setPollStatus(status)
          
          if (status.status === 'completed') {
            clearInterval(pollInterval)
            // Get results
            const results = await apiClient.getExtractionResults(jobData.jobId)
            const updatedData = { ...jobData, results }
            setJobData(updatedData)
            setLocalJobData(updatedData)
            
            // Refresh user points
            if (user) {
              refreshUser()
            }
            
            // Navigate to next step
            if (mode === 'icon') {
              router.push(`/extract/${mode}/results`)
            } else {
              router.push(`/extract/${mode}/background`)
            }
          } else if (status.status === 'failed') {
            clearInterval(pollInterval)
            setError(status.message || 'Processing failed')
          }
        } catch (err) {
          clearInterval(pollInterval)
          setError(err instanceof Error ? err.message : 'Failed to get status')
        }
      }, 2000)
      
      return () => clearInterval(pollInterval)
    }
  }, [step, jobData, mode, router, user, refreshUser])

  // Grid configuration handler
  const handleGridConfig = async () => {
    if (!jobData) return
    
    setIsLoading(true)
    setError('')
    
    try {
      
      // Get file from session storage (we need to store it differently)
      const fileInput = document.querySelector('input[name="gridRows"]') as HTMLInputElement
      const rows = parseInt(fileInput?.value || '4')
      const colsInput = document.querySelector('input[name="gridCols"]') as HTMLInputElement
      const cols = parseInt(colsInput?.value || '4')
      
      // Since we can't store File objects in sessionStorage, we need to get it from the form
      // For now, we'll need to restructure this flow
      const updatedData = {
        ...jobData,
        gridConfig: {
          rows,
          cols
        }
      }
      setJobData(updatedData)
      setLocalJobData(updatedData)
      router.push(`/extract/${mode}/processing`)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to configure grid')
    } finally {
      setIsLoading(false)
    }
  }

  // Apply background handler
  const handleApplyBackground = async () => {
    if (!jobData?.jobId) return
    
    setIsLoading(true)
    setError('')
    
    try {
      const config = {
        type: backgroundType,
        value: backgroundType === 'color' ? backgroundColor : ''
      }
      
      await apiClient.applyBackground(jobData.jobId, config)
      router.push(`/extract/${mode}/results`)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to apply background')
    } finally {
      setIsLoading(false)
    }
  }

  // Render different steps
  const renderStep = () => {
    switch (step) {
      case 'grid':
        return (
          <Card className="p-8 max-w-4xl mx-auto">
            <h2 className="text-2xl font-bold mb-6 flex items-center gap-2">
              <Grid3X3 className="h-6 w-6 text-indigo-600" />
              Configure Grid Layout
            </h2>
            
            {jobData?.previewUrl && (
              <div className="mb-6">
                <div className="relative w-full h-96 bg-gray-100 rounded-lg overflow-hidden">
                  <Image
                    src={jobData.previewUrl}
                    alt="Grid preview"
                    fill
                    className="object-contain"
                  />
                  {/* Grid overlay would go here */}
                </div>
              </div>
            )}
            
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium mb-2">Rows</label>
                  <input
                    type="number"
                    name="gridRows"
                    min="1"
                    max="10"
                    defaultValue="4"
                    className="w-full px-3 py-2 border rounded-lg"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-2">Columns</label>
                  <input
                    type="number"
                    name="gridCols"
                    min="1"
                    max="10"
                    defaultValue="4"
                    className="w-full px-3 py-2 border rounded-lg"
                  />
                </div>
              </div>
              
              <div className="flex justify-between pt-4">
                <Button
                  variant="outline"
                  onClick={() => router.push(`/extract?mode=${mode}`)}
                >
                  <ArrowLeft className="mr-2 h-4 w-4" />
                  Back
                </Button>
                <Button
                  onClick={handleGridConfig}
                  className="bg-gradient-to-r from-indigo-600 to-purple-600"
                >
                  Continue
                  <ArrowRight className="ml-2 h-4 w-4" />
                </Button>
              </div>
            </div>
          </Card>
        )
        
      case 'processing':
        return (
          <Card className="p-8 max-w-2xl mx-auto text-center">
            <motion.div
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              className="mb-6"
            >
              {error ? (
                <XCircle className="h-16 w-16 text-red-500 mx-auto" />
              ) : pollStatus?.status === 'completed' ? (
                <CheckCircle className="h-16 w-16 text-green-500 mx-auto" />
              ) : (
                <motion.div
                  animate={{ rotate: 360 }}
                  transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
                >
                  <Loader2 className="h-16 w-16 text-indigo-600 mx-auto" />
                </motion.div>
              )}
            </motion.div>
            
            <h2 className="text-2xl font-bold mb-2">
              {error ? 'Processing Failed' : 
               pollStatus?.status === 'completed' ? 'Processing Complete!' :
               'Processing Your Image...'}
            </h2>
            
            <p className="text-gray-600 mb-6">
              {error || pollStatus?.message || 'Our AI is working on your image'}
            </p>
            
            {pollStatus?.progress && (
              <div className="w-full bg-gray-200 rounded-full h-2 mb-6">
                <motion.div
                  initial={{ width: 0 }}
                  animate={{ width: `${pollStatus.progress}%` }}
                  className="h-full bg-gradient-to-r from-indigo-600 to-purple-600 rounded-full"
                />
              </div>
            )}
            
            {error && (
              <Button
                onClick={() => router.push(`/extract?mode=${mode}`)}
                className="mx-auto"
              >
                <RefreshCw className="mr-2 h-4 w-4" />
                Try Again
              </Button>
            )}
          </Card>
        )
        
      case 'background':
        return (
          <Card className="p-8 max-w-4xl mx-auto">
            <h2 className="text-2xl font-bold mb-6 flex items-center gap-2">
              <Palette className="h-6 w-6 text-indigo-600" />
              Choose Background
            </h2>
            
            <div className="grid md:grid-cols-2 gap-6">
              <div>
                <h3 className="font-medium mb-4">Preview</h3>
                <div className="relative w-full h-64 bg-gray-100 rounded-lg overflow-hidden">
                  {jobData?.results?.removed_background && (
                    <Image
                      src={jobData.results.removed_background}
                      alt="Background preview"
                      fill
                      className="object-contain"
                    />
                  )}
                </div>
              </div>
              
              <div className="space-y-4">
                <h3 className="font-medium">Background Options</h3>
                
                <div className="space-y-2">
                  <label className="flex items-center gap-2 cursor-pointer">
                    <input
                      type="radio"
                      name="bgType"
                      value="transparent"
                      checked={backgroundType === 'transparent'}
                      onChange={(e) => setBackgroundType(e.target.value as 'transparent' | 'color' | 'image')}
                      className="text-indigo-600"
                    />
                    <span>Transparent</span>
                  </label>
                  
                  <label className="flex items-center gap-2 cursor-pointer">
                    <input
                      type="radio"
                      name="bgType"
                      value="color"
                      checked={backgroundType === 'color'}
                      onChange={(e) => setBackgroundType(e.target.value as 'transparent' | 'color' | 'image')}
                      className="text-indigo-600"
                    />
                    <span>Solid Color</span>
                  </label>
                  
                  {backgroundType === 'color' && (
                    <input
                      type="color"
                      value={backgroundColor}
                      onChange={(e) => setBackgroundColor(e.target.value)}
                      className="ml-6 w-full h-10 rounded cursor-pointer"
                    />
                  )}
                </div>
                
                <div className="flex justify-between pt-4">
                  <Button
                    variant="outline"
                    onClick={() => router.push(`/extract/${mode}/results`)}
                  >
                    Skip
                  </Button>
                  <Button
                    onClick={handleApplyBackground}
                    disabled={isLoading}
                    className="bg-gradient-to-r from-indigo-600 to-purple-600"
                  >
                    {isLoading ? 'Applying...' : 'Apply Background'}
                  </Button>
                </div>
              </div>
            </div>
          </Card>
        )
        
      case 'results':
        return (
          <Card className="p-8 max-w-4xl mx-auto">
            <h2 className="text-2xl font-bold mb-6 flex items-center gap-2">
              <CheckCircle className="h-6 w-6 text-green-500" />
              Your Results Are Ready!
            </h2>
            
            <div className="space-y-6">
              {mode === 'icon' && jobData?.results?.extracted_icons && (
                <div>
                  <h3 className="font-medium mb-4">Extracted Icons ({jobData.results.extracted_icons.length})</h3>
                  <div className="grid grid-cols-4 gap-4">
                    {jobData.results.extracted_icons.slice(0, 8).map((icon, idx) => (
                      <div key={idx} className="aspect-square bg-gray-100 rounded-lg p-2">
                        <Image
                          src={icon}
                          alt={`Icon ${idx + 1}`}
                          width={100}
                          height={100}
                          className="w-full h-full object-contain"
                        />
                      </div>
                    ))}
                  </div>
                </div>
              )}
              
              {(mode === 'portrait' || mode === 'object') && jobData?.results?.result_url && (
                <div>
                  <h3 className="font-medium mb-4">Processed Image</h3>
                  <div className="relative w-full h-96 bg-gray-100 rounded-lg overflow-hidden">
                    <Image
                      src={jobData.results.result_url}
                      alt="Result"
                      fill
                      className="object-contain"
                    />
                  </div>
                </div>
              )}
              
              <div className="flex justify-between">
                <Button
                  variant="outline"
                  onClick={() => {
                    sessionStorage.removeItem(JOB_DATA_KEY)
                    router.push(`/extract?mode=${mode}`)
                  }}
                >
                  Process Another
                </Button>
                <Button
                  className="bg-gradient-to-r from-indigo-600 to-purple-600"
                  onClick={() => {
                    // Handle download
                    if (jobData?.results) {
                      const urls = jobData.results.extracted_icons || 
                                  [jobData.results.removed_background || jobData.results.result_url]
                      urls.forEach((url, idx) => {
                        if (url) {
                          const link = document.createElement('a')
                          link.href = url
                          link.download = `result_${idx + 1}.png`
                          link.click()
                        }
                      })
                    }
                  }}
                >
                  <Download className="mr-2 h-4 w-4" />
                  Download All
                </Button>
              </div>
            </div>
          </Card>
        )
        
      default:
        return null
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 p-4">
      <div className="max-w-7xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <Button
            variant="ghost"
            onClick={() => router.push('/')}
            className="mb-4"
          >
            <ArrowLeft className="mr-2 h-4 w-4" />
            Back to Home
          </Button>
          
          <div className="flex items-center gap-3 mb-2">
            <Sparkles className="h-8 w-8 text-indigo-600" />
            <h1 className="text-3xl font-bold text-gray-900">SmartCrop AI</h1>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
        >
          {renderStep()}
        </motion.div>
      </div>
    </div>
  )
}