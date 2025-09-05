'use client'

import { useState, useCallback, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { motion } from 'framer-motion'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import { AuthenticatedImage } from '@/components/AuthenticatedImage'
import { Progress } from '@/components/ui/progress'
import { Badge } from '@/components/ui/badge'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { 
  Upload, 
  User, 
  Package, 
  Download, 
  X, 
  CheckCircle2, 
  AlertCircle,
  Clock,
  Loader2,
  RefreshCw,
  Palette,
  FileDown,
  CheckCheck,
  Sparkles,
  Info,
  Image as ImageIcon,
  Activity,
  Wand2
} from 'lucide-react'
import { useDropzone } from 'react-dropzone'
import { apiClient } from '@/lib/api'
import { useAuth } from '@/contexts/AuthContext'
import { SmartyCropLogo } from '@/components/shared/SmartyCropLogo'
import { PointsIcon } from '@/components/ui/points-icon'
import { BackgroundService, BackgroundConfig } from '@/lib/backgroundService'
import Image from 'next/image'
import { toast } from 'sonner'
import { cn } from '@/lib/utils'
import { Navigation } from '@/components/marketing/Navigation'
import { Footer } from '@/components/marketing/Footer'
import { BackgroundSelector } from '@/components/batch/BackgroundSelector'
import { getImageStorage, type ImageMetadata } from '@/lib/imageStorage'
import { getFeatureCost } from '@/lib/pricing-api'

type BatchStatus = 'idle' | 'uploading' | 'processing' | 'completed' | 'failed' | 'partial'
type TabValue = 'upload' | 'progress' | 'results'

// File wrapper type
type FileWithPreview = {
  file: File
  preview: string
  id: string
  name: string
  size: number
  type: string
  status: 'pending' | 'processing' | 'completed' | 'failed'
  progress: number
  resultUrl?: string
  error?: string
  jobId?: string
}

interface JobItem {
  job_id?: string
  jobId?: string
  status?: string
  result_url?: string
  resultUrl?: string
  error_message?: string
  error?: string
}

interface BatchJob {
  id: string
  status: string
  totalJobs: number
  completedJobs: number
  failedJobs: number
  pointsReserved: number
  pointsUsed: number
  pointsRefunded: number
  progress: number
  createdAt: string
  completedAt?: string
  jobs?: JobItem[]
}

const backgroundFeatures = [
  {
    icon: User,
    title: 'Portrait Background Removal',
    description: 'Perfect hair edge detection for headshots and profile pictures'
  },
  {
    icon: Package,
    title: 'Object Segmentation',
    description: 'AI-powered product cutout with clipping path quality'
  },
  {
    icon: Wand2,
    title: 'Smart Background Application',
    description: 'Add new backgrounds instantly with one click'
  }
]

export default function BatchPage() {
  const router = useRouter()
  const { user } = useAuth()
  const [files, setFiles] = useState<FileWithPreview[]>([])
  const [batchStatus, setBatchStatus] = useState<BatchStatus>('idle')
  const [isProcessing, setIsProcessing] = useState(false)
  const [currentBatch, setCurrentBatch] = useState<BatchJob | null>(null)
  const [_error, setError] = useState<string>('')
  const [pollingBatchId, setPollingBatchId] = useState<string | null>(null)
  const [activeTab, setActiveTab] = useState<TabValue>('upload')
  const [selectedResults, setSelectedResults] = useState<Set<string>>(new Set())
  const [pointsPerImage, setPointsPerImage] = useState(1) // Default to 1
  const [backgroundConfig, setBackgroundConfig] = useState<BackgroundConfig>({
    type: 'transparent'
  })
  const [isApplyingBackground, setIsApplyingBackground] = useState(false)
  const [showBackgroundPanel, setShowBackgroundPanel] = useState(false)

  // Fetch pricing configuration on mount
  useEffect(() => {
    getFeatureCost('batch_background_removal').then(cost => {
      setPointsPerImage(cost)
    }).catch(err => {
      console.error('Failed to fetch pricing:', err)
      // Keep default of 1
    })
  }, [])

  // Polling for batch status
  useEffect(() => {
    if (!pollingBatchId) return

    const pollStatus = async () => {
      try {
        console.log('Polling batch status for:', pollingBatchId)
        const status = await apiClient.getBatchStatus(pollingBatchId)
        console.log('Received batch status:', status)
        
        // Update file statuses based on job results
        // The API can return either 'jobs' or 'results' field
        // Also check for different field names the backend might use
        interface StatusWithJobs extends Omit<typeof status, 'jobs' | 'results'> {
          jobs?: JobItem[]
          results?: JobItem[]
          items?: JobItem[]
        }
        const statusWithJobs = status as unknown as StatusWithJobs
        const jobs = statusWithJobs.jobs || statusWithJobs.results || statusWithJobs.items
        console.log('Jobs/Results from status:', jobs)
        if (jobs && jobs.length > 0) {
          console.log('Updating file statuses for', jobs.length, 'jobs')
          jobs.forEach((job: JobItem, index: number) => {
            const jobId = job.job_id || job.jobId
            console.log(`Job ${index}:`, job)
            if (jobId) {
              // Map job statuses - treat 'queued' and 'pending' as 'processing'
              const fileStatus = job.status === 'completed' ? 'completed' : 
                                job.status === 'failed' ? 'failed' : 'processing'
              const progress = job.status === 'completed' ? 100 : 
                             job.status === 'failed' ? 100 : 
                             job.status === 'processing' ? 50 : 
                             job.status === 'queued' ? 25 : 10
              
              updateFileStatus(
                jobId,
                fileStatus,
                progress,
                job.result_url || job.resultUrl,
                job.error_message || job.error
              )
            } else {
              console.warn(`Job ${index} has no job_id or jobId`)
            }
          })
        } else {
          console.log('No jobs found in status response')
        }
        
        // Update batch progress
        updateBatchProgress({
          completed: status.completed_jobs || 0,
          failed: status.failed_jobs || 0,
          progress: status.progress || 0,
          status: status.status,
          pointsUsed: status.pointsUsed || status.points_used || 0,
          pointsRefunded: status.pointsRefunded || 0
        })
        
        // Check if batch is complete - but also check individual job statuses
        console.log('Batch status check - status.status:', status.status)
        console.log('Jobs breakdown - completed:', status.completed_jobs, 'failed:', status.failed_jobs, 'total:', status.total_jobs)
        
        // Check if there are still active jobs
        const hasActiveJobs = jobs && jobs.some((job: JobItem) => 
          job.status === 'queued' || job.status === 'processing' || job.status === 'pending'
        )
        
        // Calculate if all jobs are done
        const allJobsDone = status.completed_jobs + status.failed_jobs >= status.total_jobs
        
        console.log('All jobs done?', allJobsDone, 'Has active jobs?', hasActiveJobs)
        
        // Stop polling only when:
        // 1. All jobs are done (completed + failed = total), OR
        // 2. No active jobs remain AND batch status is terminal
        const shouldStopPolling = allJobsDone || 
          (!hasActiveJobs && (status.status === 'completed' || status.status === 'failed' || status.status === 'cancelled'))
        
        if (shouldStopPolling) {
          console.log('All jobs finished - stopping polling')
          setPollingBatchId(null)
          setIsProcessing(false)
          
          // Determine final batch status
          if (status.failed_jobs === status.total_jobs) {
            setBatchStatus('failed')
          } else if (status.completed_jobs === status.total_jobs) {
            setBatchStatus('completed')
          } else {
            setBatchStatus('partial')
          }
          
          // Update final file statuses
          interface FinalStatus extends Omit<typeof status, 'jobs' | 'results'> {
            jobs?: JobItem[]
            results?: JobItem[]
            items?: JobItem[]
          }
          const finalStatus = status as unknown as FinalStatus
          const finalJobs = finalStatus.jobs || finalStatus.results || finalStatus.items
          if (finalJobs) {
            // Track completed files for caching
            const completedFiles: Array<{ file: FileWithPreview; jobId: string }> = []
            
            setFiles(prevFiles => prevFiles.map(file => {
              const job = finalJobs.find((r: JobItem) => (r.job_id || r.jobId) === file.jobId)
              if (job) {
                console.log(`Final status update for file ${file.name}:`, job.status)
                const updatedFile = {
                  ...file,
                  status: job.status === 'completed' ? 'completed' : 
                    job.status === 'failed' ? 'failed' : 'processing' as const,
                  resultUrl: job.result_url || job.resultUrl,
                  error: job.error_message || job.error
                }
                
                // Track completed files for caching
                if (job.status === 'completed' && file.status !== 'completed' && updatedFile.resultUrl && file.jobId) {
                  completedFiles.push({ file: updatedFile, jobId: file.jobId })
                }
                
                return updatedFile
              }
              return file
            }))
            
            // Cache all completed files
            completedFiles.forEach(({ file, jobId }) => {
              cacheCompletedImage(file, jobId)
            })
          }
          
          // Auto-select all completed images after state update
          setTimeout(() => {
            setFiles(currentFiles => {
              const completedFileIds = currentFiles
                .filter(f => f.status === 'completed')
                .map(f => f.id)
              setSelectedResults(new Set(completedFileIds))
              // Show background panel if there are completed images
              if (completedFileIds.length > 0) {
                setShowBackgroundPanel(true)
              }
              return currentFiles
            })
          }, 100)
          
          setActiveTab('results')
          toast.success('Batch processing completed!')
        }
      } catch (error) {
        console.error('Failed to poll batch status:', error)
      }
    }
    
    pollStatus()
    const interval = setInterval(pollStatus, 2000)
    
    return () => clearInterval(interval)
  }, [pollingBatchId])

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const newFiles: FileWithPreview[] = acceptedFiles.map(file => ({
      file: file,
      preview: URL.createObjectURL(file),
      id: Math.random().toString(36).substr(2, 9),
      name: file.name,
      size: file.size,
      type: file.type,
      status: 'pending',
      progress: 0
    }))
    
    setFiles(prev => [...prev, ...newFiles])
    setError('')
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg', '.gif', '.webp']
    },
    maxFiles: 50,
    maxSize: 10 * 1024 * 1024,
  })

  const removeFile = (id: string) => {
    setFiles(prev => {
      const file = prev.find(f => f.id === id)
      if (file?.preview) {
        URL.revokeObjectURL(file.preview)
      }
      return prev.filter(f => f.id !== id)
    })
  }

  const clearAll = () => {
    files.forEach(file => {
      if (file.preview) {
        URL.revokeObjectURL(file.preview)
      }
    })
    setFiles([])
    setSelectedResults(new Set())
  }

  const processBatch = async () => {
    if (!user) {
      toast.error('Please sign in to process images')
      router.push('/login')
      return
    }

    if (files.length === 0) {
      toast.error('Please upload at least one image')
      return
    }

    const pointsNeeded = files.length
    if (user.points_balance < pointsNeeded) {
      toast.error(`Not enough points. You need ${pointsNeeded} points but have ${user.points_balance}`)
      router.push('/pricing')
      return
    }

    setBatchStatus('uploading')
    setIsProcessing(true)
    setActiveTab('progress')

    try {
      const formData = new FormData()
      
      // Append all files
      files.forEach(fileWrapper => {
        if (fileWrapper.file instanceof File) {
          formData.append('files', fileWrapper.file)
        }
      })
      
      // Always use portrait mode for Runware background removal
      // The backend will handle both portrait and object segmentation
      formData.append('mode', 'portrait')

      // Create batch
      const batch = await apiClient.createBatchExtraction(formData)
      console.log('Batch creation response:', batch)
      
      const batchData = {
        id: batch.batch_id,
        status: batch.status,
        totalJobs: batch.total_jobs,
        completedJobs: 0,
        failedJobs: 0,
        pointsReserved: batch.points_reserved,
        pointsUsed: 0,
        pointsRefunded: 0,
        progress: 0,
        createdAt: new Date().toISOString(),
        jobs: batch.jobs || []
      }

      setCurrentBatch(batchData)
      setBatchStatus('processing')
      
      // Associate files with job IDs from the batch response
      // The backend should return jobs array with job_id for each uploaded file
      console.log('Batch jobs:', batch.jobs)
      if (batch.jobs && batch.jobs.length > 0) {
        setFiles(prevFiles => prevFiles.map((file, index) => {
          const job = batch.jobs[index]
          if (job) {
            console.log(`Mapping file ${index} to job:`, job)
            // Use the correct job ID field
            const jobId = job.job_id || job.jobId || job.id
            console.log(`File ${file.name} mapped to jobId: ${jobId}`)
            return {
              ...file,
              jobId: jobId,
              status: 'processing'
            }
          }
          return file
        }))
      } else {
        console.warn('No jobs returned in batch creation response - using temporary IDs')
        // If no jobs returned, create temporary IDs that will be updated during polling
        setFiles(prevFiles => prevFiles.map((file, index) => ({
          ...file,
          jobId: `temp-${index}`,
          status: 'processing'
        })))
      }

      // Start polling
      console.log('Starting polling for batch:', batch.batch_id)
      setPollingBatchId(batch.batch_id)

    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Failed to start batch processing'
      setError(errorMessage)
      toast.error(errorMessage)
      setBatchStatus('failed')
      setIsProcessing(false)
    }
  }

  // Cache completed background-removed image to IndexedDB
  const cacheCompletedImage = async (file: FileWithPreview, jobId: string) => {
    if (!user || !file.resultUrl) return
    
    try {
      const storage = getImageStorage()
      
      // Fetch the result image
      const response = await fetch(file.resultUrl)
      if (!response.ok) {
        console.error('Failed to fetch image for caching:', response.statusText)
        return
      }
      
      const blob = await response.blob()
      
      const metadata: ImageMetadata = {
        key: `${user.id}_${jobId}_background_removed`,
        jobId: jobId,
        userId: user.id,
        timestamp: Date.now(),
        type: 'background_removed',
        backgroundOption: backgroundConfig,
        url: file.resultUrl,
        size: blob.size,
        prompt: 'Background Removal',
        cost: pointsPerImage
      }
      
      await storage.saveImage(metadata.key, blob, metadata)
      console.log('Cached background-removed image to gallery:', metadata.key)
    } catch (error) {
      console.error('Failed to cache image:', error)
    }
  }

  const updateFileStatus = (jobId: string, status: 'processing' | 'completed' | 'failed', progress: number, resultUrl?: string, error?: string) => {
    console.log(`Updating file status - jobId: ${jobId}, status: ${status}, progress: ${progress}`)
    
    let fileToCache: FileWithPreview | null = null
    
    setFiles(prev => {
      const updated = prev.map(file => {
        if (file.jobId === jobId) {
          console.log(`Found matching file for jobId ${jobId}, updating to status: ${status}`)
          const updatedFile = { ...file, status, progress, resultUrl, error }
          
          // Track newly completed files for caching
          if (status === 'completed' && file.status !== 'completed' && resultUrl) {
            fileToCache = updatedFile
          }
          
          return updatedFile
        }
        return file
      })
      // Check if any file was actually updated
      const wasUpdated = updated.some((file, index) => file !== prev[index])
      if (!wasUpdated) {
        console.warn(`No file found with jobId ${jobId}`)
      }
      return updated
    })
    
    // Cache the completed image
    if (fileToCache) {
      cacheCompletedImage(fileToCache, jobId)
    }
  }

  const updateBatchProgress = (data: {
    completed: number
    failed: number
    progress: number
    status: string
    pointsUsed?: number
    pointsRefunded?: number
  }) => {
    setCurrentBatch(prev => prev ? {
      ...prev,
      completedJobs: data.completed,
      failedJobs: data.failed,
      progress: data.progress,
      status: data.status,
      pointsUsed: data.pointsUsed ?? prev.pointsUsed,
      pointsRefunded: data.pointsRefunded ?? prev.pointsRefunded
    } : null)
  }

  const downloadAll = async () => {
    const completedFiles = files.filter(f => f.status === 'completed' && f.resultUrl)
    for (const file of completedFiles) {
      if (file.resultUrl) {
        const link = document.createElement('a')
        link.href = file.resultUrl
        link.download = file.name.replace(/\.[^/.]+$/, '_no_bg.png')
        link.click()
        await new Promise(resolve => setTimeout(resolve, 100))
      }
    }
  }

  const downloadSelected = async () => {
    const filesToDownload = files.filter(f => selectedResults.has(f.id) && f.resultUrl)
    for (const file of filesToDownload) {
      if (file.resultUrl) {
        const link = document.createElement('a')
        link.href = file.resultUrl
        link.download = file.name.replace(/\.[^/.]+$/, '_no_bg.png')
        link.click()
        await new Promise(resolve => setTimeout(resolve, 100))
      }
    }
  }

  const applyBackgroundToSelected = async () => {
    if (selectedResults.size === 0) {
      toast.error('Please select images to apply background')
      return
    }

    setIsApplyingBackground(true)

    try {
      const filesToProcess = files.filter(f => selectedResults.has(f.id) && f.resultUrl)
      
      for (const file of filesToProcess) {
        if (file.resultUrl) {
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
          
          const processedUrl = await BackgroundService.applyBackgroundClient(
            file.resultUrl,
            configToUse
          )
          
          // Download the processed image
          const link = document.createElement('a')
          link.href = processedUrl
          link.download = file.name.replace(/\.[^/.]+$/, '_with_bg.png')
          link.click()
          
          await new Promise(resolve => setTimeout(resolve, 100))
        }
      }
      
      toast.success('Background applied successfully!')
    } catch (_error) {
      toast.error('Failed to apply background')
    } finally {
      setIsApplyingBackground(false)
    }
  }

  const retryFailed = async () => {
    const failedFiles = files.filter(f => f.status === 'failed')
    if (failedFiles.length === 0) {
      toast.info('No failed files to retry')
      return
    }
    
    // Reset failed files to pending
    setFiles(prev => prev.map(file => 
      file.status === 'failed' 
        ? { ...file, status: 'pending', error: undefined }
        : file
    ))
    
    // Process again with only failed files
    const retryFiles = files.filter(f => f.status === 'failed')
    setFiles(retryFiles)
    await processBatch()
  }

  const toggleResultSelection = (id: string) => {
    setSelectedResults(prev => {
      const newSet = new Set(prev)
      if (newSet.has(id)) {
        newSet.delete(id)
      } else {
        newSet.add(id)
      }
      return newSet
    })
  }

  const selectAll = () => {
    const allIds = files.filter(f => f.status === 'completed').map(f => f.id)
    setSelectedResults(new Set(allIds))
  }

  const deselectAll = () => {
    setSelectedResults(new Set())
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100">
      <Navigation />
      
      <div className="max-w-7xl mx-auto px-4 py-8">
        {/* Hero Section */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center mb-12"
        >
          <div className="flex items-center justify-center gap-3 mb-4">
            <SmartyCropLogo size={48} className="text-indigo-600" />
            <h1 className="text-4xl font-bold text-gray-900">Batch Background Removal</h1>
          </div>
          <p className="text-xl text-gray-600 mb-6">
            Remove backgrounds from multiple images at once - AI-powered portrait & object segmentation
          </p>
          <div className="flex flex-wrap justify-center gap-4 text-sm text-gray-500">
            <span className="flex items-center gap-1">
              <CheckCircle2 className="h-4 w-4 text-green-500" />
              Process up to 50 images
            </span>
            <span className="flex items-center gap-1">
              <CheckCircle2 className="h-4 w-4 text-green-500" />
              Perfect edge detection
            </span>
            <span className="flex items-center gap-1">
              <CheckCircle2 className="h-4 w-4 text-green-500" />
              Apply custom backgrounds
            </span>
          </div>
        </motion.div>

        {/* Feature Cards */}
        <div className="grid lg:grid-cols-3 gap-6 mb-12">
          {backgroundFeatures.map((feature, idx) => (
            <motion.div
              key={idx}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: idx * 0.1 }}
            >
              <Card className="p-6 text-center h-full hover:shadow-lg transition-shadow">
                <div className="inline-flex p-3 bg-indigo-100 rounded-full mb-4">
                  <feature.icon className="h-6 w-6 text-indigo-600" />
                </div>
                <h3 className="font-semibold text-gray-900 mb-2">{feature.title}</h3>
                <p className="text-sm text-gray-600">{feature.description}</p>
              </Card>
            </motion.div>
          ))}
        </div>

        {/* Main Content */}
        <Card className="p-6">
          <Tabs value={activeTab} onValueChange={(v) => setActiveTab(v as TabValue)}>
            <TabsList className="grid w-full grid-cols-3">
              <TabsTrigger value="upload" className="flex items-center gap-2">
                <Upload className="h-4 w-4" />
                Upload
                {files.length > 0 && (
                  <Badge variant="secondary" className="ml-1">{files.length}</Badge>
                )}
              </TabsTrigger>
              <TabsTrigger value="progress" disabled={!isProcessing && batchStatus === 'idle'}>
                <Activity className="h-4 w-4 mr-2" />
                Progress
              </TabsTrigger>
              <TabsTrigger value="results" disabled={batchStatus === 'idle'}>
                <CheckCircle2 className="h-4 w-4 mr-2" />
                Results
              </TabsTrigger>
            </TabsList>

            {/* Upload Tab */}
            <TabsContent value="upload" className="mt-6">
              <div className="space-y-6">
                {/* Upload Area */}
                <div
                  {...getRootProps()}
                  className={cn(
                    "border-2 border-dashed rounded-xl p-12 text-center cursor-pointer transition-all",
                    isDragActive
                      ? "border-indigo-500 bg-indigo-50"
                      : "border-gray-300 hover:border-gray-400"
                  )}
                >
                  <input {...getInputProps()} />
                  <Upload className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                  <p className="text-lg font-medium text-gray-700">
                    {isDragActive ? 'Drop images here' : 'Drag & drop images here'}
                  </p>
                  <p className="text-sm text-gray-500 mt-1">
                    or click to browse - Max 50 images, 10MB each
                  </p>
                  <p className="text-xs text-gray-400 mt-2 flex items-center justify-center">
                    <PointsIcon className="w-3 h-3 mr-1" />
                    {pointsPerImage} point{pointsPerImage !== 1 ? 's' : ''} per image
                  </p>
                </div>

                {/* File List */}
                {files.length > 0 && (
                  <div className="space-y-4">
                    <div className="flex justify-between items-center">
                      <h3 className="font-semibold text-gray-900">
                        {files.length} {files.length === 1 ? 'image' : 'images'} ready
                      </h3>
                      <Button variant="outline" size="sm" onClick={clearAll}>
                        Clear All
                      </Button>
                    </div>

                    <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-4">
                      {files.map(file => (
                        <motion.div
                          key={file.id}
                          initial={{ opacity: 0, scale: 0.8 }}
                          animate={{ opacity: 1, scale: 1 }}
                          className="relative group"
                        >
                          <div className="aspect-square rounded-lg overflow-hidden bg-gray-100">
                            <Image
                              src={file.preview}
                              alt={file.name}
                              width={200}
                              height={200}
                              className="w-full h-full object-cover"
                            />
                          </div>
                          <button
                            onClick={() => removeFile(file.id)}
                            className="absolute top-1 right-1 p-1 bg-red-500 text-white rounded-full opacity-0 group-hover:opacity-100 transition-opacity"
                          >
                            <X className="h-3 w-3" />
                          </button>
                          <p className="text-xs text-gray-600 mt-1 truncate">{file.name}</p>
                        </motion.div>
                      ))}
                    </div>

                    {/* Process Button */}
                    <div className="flex justify-center mt-6">
                      <Button
                        size="lg"
                        onClick={processBatch}
                        disabled={files.length === 0 || isProcessing}
                        className="bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700"
                      >
                        {isProcessing ? (
                          <>
                            <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                            Processing...
                          </>
                        ) : (
                          <>
                            <Sparkles className="mr-2 h-5 w-5" />
                            Remove Backgrounds
                            <span className="ml-2 flex items-center">
                              {files.length * pointsPerImage} <PointsIcon className="ml-1 w-4 h-4" />
                            </span>
                          </>
                        )}
                      </Button>
                    </div>
                  </div>
                )}

                {/* Info Box */}
                <div className="p-4 bg-blue-50 rounded-lg">
                  <div className="flex items-start gap-2">
                    <Info className="h-5 w-5 text-blue-600 flex-shrink-0 mt-0.5" />
                    <div>
                      <p className="text-sm text-blue-800 font-medium">
                        Professional Background Removal
                      </p>
                      <p className="text-xs text-blue-600 mt-1">
                        Our AI automatically detects subjects and removes backgrounds with perfect edge detection. 
                        Ideal for portraits, headshots, product photos, and any object that needs isolation.
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            </TabsContent>

            {/* Progress Tab */}
            <TabsContent value="progress" className="mt-6">
              <div className="space-y-6">
                {currentBatch && (
                  <div className="space-y-4">
                    <div className="flex justify-between items-center">
                      <h3 className="font-semibold text-gray-900">Processing Batch</h3>
                      <Badge variant={batchStatus === 'completed' ? 'default' : 'secondary'}>
                        {batchStatus}
                      </Badge>
                    </div>

                    <div className="space-y-2">
                      <div className="flex justify-between text-sm text-gray-600">
                        <span>Overall Progress</span>
                        <span>{currentBatch.completedJobs + currentBatch.failedJobs} / {currentBatch.totalJobs}</span>
                      </div>
                      <Progress value={currentBatch.progress} className="h-2" />
                    </div>

                    <div className="grid grid-cols-3 gap-4 text-center">
                      <Card className="p-4">
                        <CheckCircle2 className="h-8 w-8 text-green-500 mx-auto mb-2" />
                        <p className="text-2xl font-bold">{currentBatch.completedJobs}</p>
                        <p className="text-xs text-gray-600">Completed</p>
                      </Card>
                      <Card className="p-4">
                        <Clock className="h-8 w-8 text-yellow-500 mx-auto mb-2" />
                        <p className="text-2xl font-bold">
                          {currentBatch.totalJobs - currentBatch.completedJobs - currentBatch.failedJobs}
                        </p>
                        <p className="text-xs text-gray-600">Processing</p>
                      </Card>
                      <Card className="p-4">
                        <AlertCircle className="h-8 w-8 text-red-500 mx-auto mb-2" />
                        <p className="text-2xl font-bold">{currentBatch.failedJobs}</p>
                        <p className="text-xs text-gray-600">Failed</p>
                      </Card>
                    </div>

                    {/* File Progress List */}
                    <div className="space-y-2 max-h-96 overflow-y-auto">
                      {files.map(file => (
                        <div key={file.id} className="flex items-center gap-3 p-3 bg-gray-50 rounded-lg">
                          <div className="w-12 h-12 rounded overflow-hidden bg-gray-200">
                            <Image
                              src={file.preview}
                              alt={file.name}
                              width={48}
                              height={48}
                              className="w-full h-full object-cover"
                            />
                          </div>
                          <div className="flex-1">
                            <p className="text-sm font-medium text-gray-900 truncate">{file.name}</p>
                            <Progress value={file.progress} className="h-1 mt-1" />
                          </div>
                          <Badge variant={
                            file.status === 'completed' ? 'default' :
                            file.status === 'failed' ? 'destructive' :
                            file.status === 'processing' ? 'secondary' : 'outline'
                          }>
                            {file.status}
                          </Badge>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </TabsContent>

            {/* Results Tab */}
            <TabsContent value="results" className="mt-6">
              <div className="space-y-6">
                {/* Action Bar */}
                <div className="flex flex-wrap justify-between items-center gap-4">
                  <div className="flex items-center gap-2">
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={selectAll}
                      disabled={files.filter(f => f.status === 'completed').length === 0}
                    >
                      <CheckCheck className="h-4 w-4 mr-1" />
                      Select All
                    </Button>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={deselectAll}
                      disabled={selectedResults.size === 0}
                    >
                      Deselect All
                    </Button>
                    <Badge variant="secondary">
                      {selectedResults.size} selected
                    </Badge>
                  </div>

                  <div className="flex items-center gap-2">
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => setShowBackgroundPanel(!showBackgroundPanel)}
                      disabled={selectedResults.size === 0}
                    >
                      <Palette className="h-4 w-4 mr-1" />
                      Apply Background
                    </Button>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={downloadSelected}
                      disabled={selectedResults.size === 0}
                    >
                      <Download className="h-4 w-4 mr-1" />
                      Download Selected
                    </Button>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={downloadAll}
                      disabled={files.filter(f => f.status === 'completed').length === 0}
                    >
                      <FileDown className="h-4 w-4 mr-1" />
                      Download All
                    </Button>
                    {files.some(f => f.status === 'failed') && (
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={retryFailed}
                      >
                        <RefreshCw className="h-4 w-4 mr-1" />
                        Retry Failed
                      </Button>
                    )}
                  </div>
                </div>

                {/* Background Panel */}
                {showBackgroundPanel && (
                  <motion.div
                    initial={{ opacity: 0, y: -10 }}
                    animate={{ opacity: 1, y: 0 }}
                  >
                    <BackgroundSelector
                      backgroundConfig={backgroundConfig}
                      setBackgroundConfig={setBackgroundConfig}
                      onApply={applyBackgroundToSelected}
                      isApplying={isApplyingBackground}
                      selectedCount={selectedResults.size}
                      selectedFiles={files.filter(f => selectedResults.has(f.id) && f.status === 'completed')}
                    />
                  </motion.div>
                )}

                {/* Results Grid */}
                <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4">
                  {files.map(file => (
                    <motion.div
                      key={file.id}
                      initial={{ opacity: 0, scale: 0.9 }}
                      animate={{ opacity: 1, scale: 1 }}
                      className={cn(
                        "relative group cursor-pointer rounded-lg overflow-hidden",
                        selectedResults.has(file.id) && "ring-2 ring-indigo-500"
                      )}
                      onClick={() => file.status === 'completed' && toggleResultSelection(file.id)}
                    >
                      <div className="aspect-square bg-gray-100">
                        {file.status === 'completed' && file.resultUrl ? (
                          <AuthenticatedImage
                            src={file.resultUrl}
                            alt={file.name}
                            className="w-full h-full object-cover"
                          />
                        ) : (
                          <div className="w-full h-full flex items-center justify-center">
                            {file.status === 'processing' ? (
                              <Loader2 className="h-8 w-8 text-gray-400 animate-spin" />
                            ) : file.status === 'failed' ? (
                              <AlertCircle className="h-8 w-8 text-red-400" />
                            ) : (
                              <ImageIcon className="h-8 w-8 text-gray-400" />
                            )}
                          </div>
                        )}
                      </div>
                      
                      {/* Selection Overlay */}
                      {file.status === 'completed' && (
                        <div className={cn(
                          "absolute inset-0 bg-indigo-600 bg-opacity-20 opacity-0 transition-opacity",
                          selectedResults.has(file.id) && "opacity-100"
                        )}>
                          <CheckCircle2 className="absolute top-2 right-2 h-6 w-6 text-white" />
                        </div>
                      )}
                      
                      {/* Status Badge */}
                      <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/60 to-transparent p-2">
                        <p className="text-xs text-white truncate">{file.name}</p>
                        <Badge 
                          variant={
                            file.status === 'completed' ? 'default' :
                            file.status === 'failed' ? 'destructive' :
                            'secondary'
                          }
                          className="mt-1 text-xs"
                        >
                          {file.status}
                        </Badge>
                      </div>
                      
                      {/* Quick Actions */}
                      {file.status === 'completed' && file.resultUrl && (
                        <div className="absolute top-2 left-2 opacity-0 group-hover:opacity-100 transition-opacity">
                          <Button
                            size="sm"
                            variant="secondary"
                            className="h-8 w-8 p-0"
                            onClick={(e) => {
                              e.stopPropagation()
                              if (file.resultUrl) {
                                const link = document.createElement('a')
                                link.href = file.resultUrl
                                link.download = file.name.replace(/\.[^/.]+$/, '_no_bg.png')
                                link.click()
                              }
                            }}
                          >
                            <Download className="h-4 w-4" />
                          </Button>
                        </div>
                      )}
                    </motion.div>
                  ))}
                </div>

                {/* Summary Stats */}
                {currentBatch && (
                  <Card className="p-6 bg-gradient-to-br from-indigo-50 to-purple-50">
                    <h3 className="font-semibold text-gray-900 mb-4">Batch Summary</h3>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                      <div>
                        <p className="text-sm text-gray-600">Total Images</p>
                        <p className="text-2xl font-bold text-gray-900">{currentBatch.totalJobs}</p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-600">Success Rate</p>
                        <p className="text-2xl font-bold text-green-600">
                          {currentBatch.totalJobs > 0 
                            ? Math.round((currentBatch.completedJobs / currentBatch.totalJobs) * 100)
                            : 0}%
                        </p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-600">Points Used</p>
                        <p className="text-2xl font-bold text-indigo-600">{currentBatch.pointsUsed}</p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-600">Points Refunded</p>
                        <p className="text-2xl font-bold text-purple-600">{currentBatch.pointsRefunded}</p>
                      </div>
                    </div>
                  </Card>
                )}
              </div>
            </TabsContent>
          </Tabs>
        </Card>

        {/* SEO Content Section */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.5 }}
          className="mt-16"
        >
          <Card className="p-8 bg-gradient-to-br from-indigo-50 to-purple-50">
            <h2 className="text-2xl font-bold text-gray-900 mb-4">Professional Batch Background Removal</h2>
            <div className="space-y-4 text-gray-700">
              <p>
                Remove backgrounds from multiple images simultaneously with our advanced AI background removal tool. 
                Perfect for e-commerce product photos, portrait photography, and bulk image processing workflows.
              </p>
              <div className="grid md:grid-cols-2 gap-4">
                <div>
                  <h3 className="font-semibold mb-2">Key Features:</h3>
                  <ul className="space-y-1 text-sm">
                    <li>• Batch process up to 50 images at once</li>
                    <li>• AI-powered portrait background removal</li>
                    <li>• Object segmentation with clipping path quality</li>
                    <li>• Apply custom backgrounds instantly</li>
                    <li>• Transparent PNG export with alpha channel</li>
                  </ul>
                </div>
                <div>
                  <h3 className="font-semibold mb-2">Perfect For:</h3>
                  <ul className="space-y-1 text-sm">
                    <li>• E-commerce product photography</li>
                    <li>• Professional headshots and portraits</li>
                    <li>• Social media content creation</li>
                    <li>• Graphic design workflows</li>
                    <li>• Bulk image editing tasks</li>
                  </ul>
                </div>
              </div>
              <p className="text-sm mt-4">
                Our intelligent AI automatically detects subjects, whether they&apos;re people, products, or objects, 
                and removes backgrounds with perfect edge detection. No manual selection needed - just upload and let our AI do the work.
              </p>
            </div>
          </Card>
        </motion.div>
      </div>

      <Footer />
    </div>
  )
}