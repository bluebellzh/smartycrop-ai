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
  Grid3X3, 
  User, 
  Package, 
  Download, 
  X, 
  CheckCircle2, 
  AlertCircle,
  Clock,
  Zap,
  FileImage,
  Loader2,
  RefreshCw,
  Eye,
  BarChart3,
  TrendingUp,
  Activity,
  Palette,
  Layers,
  Settings,
  FolderOpen,
  FileDown,
  CheckCheck,
  AlertTriangle,
  Sparkles
} from 'lucide-react'
import { useDropzone } from 'react-dropzone'
import { apiClient } from '@/lib/api'
import { useAuth } from '@/contexts/AuthContext'
import { UserMenu } from '@/components/shared/UserMenu'
import { SmartyCropLogo } from '@/components/shared/SmartyCropLogo'
import { PointsIcon } from '@/components/ui/points-icon'
import { BackgroundService, BackgroundConfig } from '@/lib/backgroundService'
import Image from 'next/image'
import { toast } from 'sonner'
import { cn } from '@/lib/utils'

type ProcessingMode = 'icon' | 'portrait' | 'object'
type BatchStatus = 'idle' | 'uploading' | 'processing' | 'completed' | 'failed' | 'partial'
type TabValue = 'upload' | 'progress' | 'results'

// Wrapper type that keeps File object separate
type FileWithPreview = {
  file: File  // Original File object
  preview: string
  id: string
  name: string  // Copy for convenience
  size: number  // Copy for convenience
  type: string  // Copy for convenience
  status: 'pending' | 'processing' | 'completed' | 'failed'
  progress: number
  resultUrl?: string
  error?: string
  jobId?: string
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
  results?: BatchResult[]
}

interface BatchResult {
  jobId: string
  originalUrl: string
  resultUrl: string
  status: string
  error?: string
  processingTime?: number
}

interface Analytics {
  totalProcessed: number
  successRate: number
  averageProcessingTime: number
  pointsSpent: number
  recentBatches: BatchJob[]
}

export default function BatchPage() {
  const router = useRouter()
  const { user, refreshUser } = useAuth()
  const [selectedMode, setSelectedMode] = useState<ProcessingMode>('icon')
  const [files, setFiles] = useState<FileWithPreview[]>([])
  const [_batchStatus, setBatchStatus] = useState<BatchStatus>('idle')
  const [isProcessing, setIsProcessing] = useState(false)
  const [currentBatch, setCurrentBatch] = useState<BatchJob | null>(null)
  const [error, setError] = useState<string>('')
  const [pollingBatchId, setPollingBatchId] = useState<string | null>(null)
  const [analytics, setAnalytics] = useState<Analytics | null>(null)
  const [activeTab, setActiveTab] = useState<TabValue>('upload')
  const [selectedResults, setSelectedResults] = useState<Set<string>>(new Set())
  const [backgroundConfig, setBackgroundConfig] = useState<BackgroundConfig>({
    type: 'transparent'
  })
  const [isApplyingBackground, setIsApplyingBackground] = useState(false)
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid')
  const [sortBy, setSortBy] = useState<'name' | 'status' | 'time'>('name')
  const [filterStatus, setFilterStatus] = useState<'all' | 'completed' | 'failed'>('all')

  // Polling for batch status
  useEffect(() => {
    if (!pollingBatchId) return

    console.log('Starting polling for batch:', pollingBatchId)
    
    const pollStatus = async () => {
      try {
        console.log('Polling batch status...')
        const status = await apiClient.getBatchStatus(pollingBatchId)
        console.log('Received status:', status)
        
        // Update file statuses based on job results
        if (status.jobs && status.jobs.length > 0) {
          status.jobs.forEach((job: any) => {
            updateFileStatus(
              job.job_id || job.jobId,
              job.status === 'completed' ? 'completed' : 
                job.status === 'failed' ? 'failed' : 'processing',
              job.status === 'completed' ? 100 : job.status === 'failed' ? 100 : 50,
              job.result_url || job.resultUrl,
              job.error_message || job.error
            )
          })
        }
        
        // Update batch progress
        updateBatchProgress({
          completed: status.completed_jobs || 0,
          failed: status.failed_jobs || 0,
          progress: status.progress || 0,
          status: status.status,
          pointsUsed: status.points_used || 0,
          pointsRefunded: status.points_refunded || 0
        })
        
        // Check if batch is complete
        console.log('Checking if batch is complete. Status:', status.status)
        if (status.status === 'completed' || status.status === 'failed' || status.status === 'partial') {
          console.log('Batch is complete, stopping polling')
          setPollingBatchId(null) // Stop polling
          setIsProcessing(false)
          setBatchStatus(status.status === 'completed' ? 'completed' : 'partial')
          
          // Update final file statuses
          if (status.jobs) {
            console.log('Updating final file statuses with jobs:', status.jobs)
            setFiles(prevFiles => prevFiles.map(file => {
              const job = status.jobs.find((r: any) => r.job_id === file.jobId)
              if (job) {
                console.log('Job result_url:', job.result_url)
                return {
                  ...file,
                  status: job.status === 'completed' ? 'completed' : 
                    job.status === 'failed' ? 'failed' : 'processing',
                  resultUrl: job.result_url,
                  error: job.error_message || job.error
                }
              }
              return file
            }))
          }
          
          setActiveTab('results')
        }
      } catch (error) {
        console.error('Failed to poll batch status:', error)
      }
    }
    
    pollStatus() // Initial poll
    const interval = setInterval(pollStatus, 2000) // Poll every 2 seconds
    
    return () => {
      console.log('Cleaning up polling interval')
      clearInterval(interval)
    }
  }, [pollingBatchId])

  // Fetch analytics on mount if user is authenticated
  useEffect(() => {
    if (user) {
      fetchAnalytics()
    }
  }, [user])

  const fetchAnalytics = async () => {
    try {
      const data = await apiClient.getAnalytics()
      setAnalytics(data)
    } catch (error) {
      console.error('Failed to fetch analytics:', error)
    }
  }

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const newFiles: FileWithPreview[] = acceptedFiles.map(file => {
      // Create a wrapper object that keeps the File separate
      const fileWithPreview: FileWithPreview = {
        file: file,  // Keep original File object
        preview: URL.createObjectURL(file),
        id: Math.random().toString(36).substr(2, 9),
        name: file.name,
        size: file.size,
        type: file.type,
        status: 'pending',
        progress: 0,
        resultUrl: undefined,
        error: undefined,
        jobId: undefined
      }
      
      return fileWithPreview
    })
    
    setFiles(prev => [...prev, ...newFiles])
    setError('')
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg', '.gif', '.webp']
    },
    maxFiles: 50,
    maxSize: 10 * 1024 * 1024, // 10MB per file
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
      // Create FormData with all files for batch upload
      const formData = new FormData()
      
      // Append each file - use the original File object
      files.forEach((fileWrapper, index) => {
        const fileToUpload = fileWrapper.file
        
        // The file property should always be a File object
        if (fileToUpload instanceof File) {
          formData.append('files', fileToUpload)
          console.log(`Adding file ${index}: ${fileToUpload.name}, size: ${fileToUpload.size}, type: ${fileToUpload.type}`)
        } else {
          console.error(`File ${index} is not a valid File object:`, fileToUpload)
          // This shouldn't happen with our new structure
          throw new Error(`Invalid file at index ${index}`)
        }
      })
      
      // Map mode to correct API format that backend expects
      const modeMapping: Record<ProcessingMode, string> = {
        'icon': 'icon',
        'portrait': 'portrait',
        'object': 'object'
      }
      const mappedMode = modeMapping[selectedMode]
      formData.append('mode', mappedMode)
      
      console.log(`Submitting batch with ${files.length} files, mode: ${mappedMode}`)

      // Upload all files at once and create batch
      const batch = await apiClient.createBatchExtraction(formData)
      
      // Map the response to match our expected format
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
      if (batch.jobs && batch.jobs.length > 0) {
        setFiles(prevFiles => prevFiles.map((file, index) => {
          const job = batch.jobs[index]
          if (job) {
            return {
              ...file,
              jobId: job.job_id || job.jobId,
              status: 'processing'
            }
          }
          return file
        }))
      }

      // Start polling for batch status
      setPollingBatchId(batch.batch_id)

    } catch (error) {
      let errorMessage = 'Failed to start batch processing'
      
      if (error instanceof Error) {
        errorMessage = error.message
      } else if (error?.response?.data?.detail) {
        errorMessage = error.response.data.detail
      } else if (error?.response?.data?.message) {
        errorMessage = error.response.data.message
      } else if (typeof error === 'string') {
        errorMessage = error
      } else if (Array.isArray(error)) {
        errorMessage = error.map(e => typeof e === 'object' ? JSON.stringify(e) : e).join(', ')
      } else if (typeof error === 'object') {
        errorMessage = JSON.stringify(error)
      }
      
      setError(errorMessage)
      toast.error(errorMessage)
      setBatchStatus('failed')
      setIsProcessing(false)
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
      status: data.status === 'completed' ? 'completed' : data.status === 'partial' ? 'partial' : prev.status,
      pointsUsed: data.pointsUsed ?? prev.pointsUsed,
      pointsRefunded: data.pointsRefunded ?? prev.pointsRefunded
    } : null)

    if (data.status === 'completed' || data.status === 'partial') {
      setBatchStatus(data.status === 'completed' ? 'completed' : 'partial')
      setIsProcessing(false)
      toast.success(`Batch processing completed! ${data.completed} successful, ${data.failed} failed`)
      if (user) {
        refreshUser()
        fetchAnalytics()
      }
    }
  }

  const updateFileStatus = (
    jobId: string, 
    status: FileWithPreview['status'], 
    progress: number,
    resultUrl?: string,
    error?: string
  ) => {
    setFiles(prev => prev.map(file => 
      file.jobId === jobId 
        ? { ...file, status, progress, resultUrl, error }
        : file
    ))
  }

  const downloadAll = async () => {
    if (!currentBatch) return

    try {
      const response = await apiClient.downloadBatchResults(currentBatch.id)
      window.open(response.download_url, '_blank')
      toast.success(`Downloading ${response.file_count} images`)
    } catch (_error) {
      toast.error('Failed to generate download')
    }
  }

  const downloadSelected = async () => {
    const selectedFiles = files.filter(f => f.resultUrl && selectedResults.has(f.id))
    
    for (const file of selectedFiles) {
      if (file.resultUrl) {
        const link = document.createElement('a')
        link.href = file.resultUrl
        link.download = `processed_${file.name}`
        link.click()
      }
    }
    
    toast.success(`Downloading ${selectedFiles.length} images`)
  }

  const retryFailed = async () => {
    if (!currentBatch) return

    try {
      const response = await apiClient.retryFailedJobs(currentBatch.id)
      toast.success(`Retrying ${response.retried_count} failed images`)
      connectToProgressStream(currentBatch.id)
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Failed to retry'
      toast.error(errorMessage)
    }
  }

  const applyBackgroundToSelected = async () => {
    if (selectedResults.size === 0) {
      toast.error('Please select images to apply background')
      return
    }

    setIsApplyingBackground(true)

    try {
      const selectedFiles = files.filter(f => f.resultUrl && selectedResults.has(f.id))
      
      for (const file of selectedFiles) {
        if (file.resultUrl) {
          const newUrl = await BackgroundService.applyBackgroundClient(
            file.resultUrl,
            backgroundConfig
          )
          
          // Update the file with new URL
          setFiles(prev => prev.map(f => 
            f.id === file.id 
              ? { ...f, resultUrl: newUrl }
              : f
          ))
        }
      }
      
      toast.success('Background applied successfully!')
    } catch (_error) {
      toast.error('Failed to apply background')
    } finally {
      setIsApplyingBackground(false)
    }
  }

  const toggleResultSelection = (fileId: string) => {
    setSelectedResults(prev => {
      const newSet = new Set(prev)
      if (newSet.has(fileId)) {
        newSet.delete(fileId)
      } else {
        newSet.add(fileId)
      }
      return newSet
    })
  }

  const selectAll = () => {
    const completedFiles = files.filter(f => f.status === 'completed')
    setSelectedResults(new Set(completedFiles.map(f => f.id)))
  }

  const deselectAll = () => {
    setSelectedResults(new Set())
  }

  // Sort and filter files
  const sortedAndFilteredFiles = files
    .filter(file => {
      if (filterStatus === 'all') return true
      if (filterStatus === 'completed') return file.status === 'completed'
      if (filterStatus === 'failed') return file.status === 'failed'
      return true
    })
    .sort((a, b) => {
      if (sortBy === 'name') {
        const aName = a.name || ''
        const bName = b.name || ''
        return aName.localeCompare(bName)
      }
      if (sortBy === 'status') {
        const aStatus = a.status || 'pending'
        const bStatus = b.status || 'pending'
        return aStatus.localeCompare(bStatus)
      }
      if (sortBy === 'time') {
        return (a.progress || 0) - (b.progress || 0)
      }
      return 0
    })

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-white to-slate-50">
      {/* Enhanced Header */}
      <header className="bg-white/80 backdrop-blur-lg border-b border-slate-200 sticky top-0 z-50 shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center gap-8">
              <SmartyCropLogo />
              <div className="flex items-center gap-3">
                <div className="p-2 bg-gradient-to-br from-purple-500 to-blue-500 rounded-lg">
                  <Layers className="w-5 h-5 text-white" />
                </div>
                <div>
                  <h1 className="text-xl font-bold bg-gradient-to-r from-purple-600 to-blue-600 bg-clip-text text-transparent">
                    Batch Processing
                  </h1>
                  <p className="text-xs text-slate-500">Professional bulk image processing</p>
                </div>
              </div>
            </div>
            
            <div className="flex items-center gap-4">
              {analytics && (
                <div className="hidden lg:flex items-center gap-6 px-4 py-2 bg-slate-50 rounded-lg">
                  <div className="flex items-center gap-2">
                    <TrendingUp className="w-4 h-4 text-green-500" />
                    <div>
                      <p className="text-xs text-slate-500">Success Rate</p>
                      <p className="text-sm font-semibold">{analytics.successRate.toFixed(1)}%</p>
                    </div>
                  </div>
                  <div className="w-px h-8 bg-slate-200" />
                  <div className="flex items-center gap-2">
                    <Activity className="w-4 h-4 text-blue-500" />
                    <div>
                      <p className="text-xs text-slate-500">Processed</p>
                      <p className="text-sm font-semibold">{analytics.totalProcessed}</p>
                    </div>
                  </div>
                </div>
              )}
              
              {user && (
                <div className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-purple-50 to-blue-50 rounded-lg border border-purple-200">
                  <PointsIcon className="w-5 h-5 text-purple-600" />
                  <span className="font-bold text-purple-900">{user.points_balance}</span>
                  <span className="text-sm text-purple-600">points</span>
                </div>
              )}
              <UserMenu />
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Enhanced Mode Selector */}
        <div className="mb-8">
          <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <Settings className="w-5 h-5 text-slate-600" />
            Processing Mode
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {[
              { id: 'icon' as ProcessingMode, title: 'Icon Extraction', icon: Grid3X3, color: 'from-purple-500 to-purple-600' },
              { id: 'portrait' as ProcessingMode, title: 'Portrait Cutout', icon: User, color: 'from-blue-500 to-blue-600' },
              { id: 'object' as ProcessingMode, title: 'Object Removal', icon: Package, color: 'from-green-500 to-green-600' }
            ].map((mode) => (
              <motion.button
                key={mode.id}
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                onClick={() => setSelectedMode(mode.id)}
                className={cn(
                  "relative p-6 rounded-xl border-2 transition-all",
                  selectedMode === mode.id 
                    ? "border-transparent bg-gradient-to-br shadow-lg" 
                    : "border-slate-200 bg-white hover:border-slate-300",
                  selectedMode === mode.id && mode.color
                )}
              >
                <div className={cn(
                  "flex items-center gap-3",
                  selectedMode === mode.id ? "text-white" : "text-slate-700"
                )}>
                  <mode.icon className="w-6 h-6" />
                  <span className="font-semibold">{mode.title}</span>
                </div>
                {selectedMode === mode.id && (
                  <motion.div
                    layoutId="selected-mode"
                    className="absolute top-2 right-2"
                  >
                    <CheckCircle2 className="w-5 h-5 text-white" />
                  </motion.div>
                )}
              </motion.button>
            ))}
          </div>
        </div>

        {/* Main Content Area with Tabs */}
        <Card className="border-0 shadow-xl bg-white/90 backdrop-blur">
          <Tabs value={activeTab} onValueChange={(v) => setActiveTab(v as TabValue)} className="w-full">
            <div className="border-b border-slate-200 px-6 pt-6">
              <TabsList className="grid w-full max-w-md grid-cols-3 bg-slate-100">
                <TabsTrigger value="upload" className="data-[state=active]:bg-white">
                  <Upload className="w-4 h-4 mr-2" />
                  Upload
                  {files.length > 0 && (
                    <Badge variant="secondary" className="ml-2">{files.length}</Badge>
                  )}
                </TabsTrigger>
                <TabsTrigger value="progress" disabled={!currentBatch}>
                  <Activity className="w-4 h-4 mr-2" />
                  Progress
                  {isProcessing && (
                    <Loader2 className="w-3 h-3 ml-2 animate-spin" />
                  )}
                </TabsTrigger>
                <TabsTrigger value="results" disabled={!currentBatch || currentBatch.completedJobs === 0}>
                  <CheckCheck className="w-4 h-4 mr-2" />
                  Results
                  {currentBatch && currentBatch.completedJobs > 0 && (
                    <Badge variant="success" className="ml-2">{currentBatch.completedJobs}</Badge>
                  )}
                </TabsTrigger>
              </TabsList>
            </div>

            {/* Upload Tab */}
            <TabsContent value="upload" className="p-6">
              <div className="space-y-6">
                {/* Dropzone */}
                <div
                  {...getRootProps()}
                  className={cn(
                    "border-2 border-dashed rounded-xl p-12 text-center cursor-pointer transition-all",
                    isDragActive 
                      ? "border-purple-500 bg-purple-50" 
                      : "border-slate-300 hover:border-slate-400 bg-slate-50/50"
                  )}
                >
                  <input {...getInputProps()} />
                  <Upload className="w-16 h-16 mx-auto mb-4 text-slate-400" />
                  <p className="text-lg font-medium text-slate-700">
                    {isDragActive ? 'Drop your images here' : 'Drag & drop images here'}
                  </p>
                  <p className="text-sm text-slate-500 mt-2">
                    or click to browse • Max 50 images • 10MB each
                  </p>
                </div>

                {/* Uploaded Files Grid */}
                {files.length > 0 && (
                  <div className="space-y-4">
                    <div className="flex justify-between items-center">
                      <h3 className="font-semibold text-lg flex items-center gap-2">
                        <FolderOpen className="w-5 h-5" />
                        Uploaded Files ({files.length})
                      </h3>
                      <div className="flex gap-2">
                        <Button 
                          variant="outline" 
                          size="sm"
                          onClick={clearAll}
                        >
                          <X className="w-4 h-4 mr-1" />
                          Clear All
                        </Button>
                        <Button
                          onClick={processBatch}
                          disabled={isProcessing || files.length === 0}
                          className="bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700"
                        >
                          {isProcessing ? (
                            <>
                              <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                              Processing...
                            </>
                          ) : (
                            <>
                              <Zap className="w-4 h-4 mr-2" />
                              Process {files.length} Images ({files.length} points)
                            </>
                          )}
                        </Button>
                      </div>
                    </div>

                    {/* Image Thumbnails Grid */}
                    <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4">
                      {files.map((file) => (
                        <motion.div
                          key={file.id}
                          initial={{ opacity: 0, scale: 0.8 }}
                          animate={{ opacity: 1, scale: 1 }}
                          exit={{ opacity: 0, scale: 0.8 }}
                          className="relative group"
                        >
                          <div className="aspect-square rounded-lg overflow-hidden bg-slate-100 border border-slate-200">
                            <Image
                              src={file.preview}
                              alt={file.name || 'Uploaded image'}
                              width={200}
                              height={200}
                              className="w-full h-full object-cover"
                            />
                            <div className="absolute inset-0 bg-black/50 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center">
                              <button
                                onClick={() => removeFile(file.id)}
                                className="p-2 bg-red-500 text-white rounded-full hover:bg-red-600"
                              >
                                <X className="w-4 h-4" />
                              </button>
                            </div>
                          </div>
                          <p className="text-xs text-slate-600 mt-1 truncate">{file.name}</p>
                          {file.status !== 'pending' && (
                            <div className="absolute top-1 right-1">
                              {file.status === 'processing' && <Loader2 className="w-4 h-4 text-blue-500 animate-spin" />}
                              {file.status === 'completed' && <CheckCircle2 className="w-4 h-4 text-green-500" />}
                              {file.status === 'failed' && <AlertCircle className="w-4 h-4 text-red-500" />}
                            </div>
                          )}
                        </motion.div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </TabsContent>

            {/* Progress Tab */}
            <TabsContent value="progress" className="p-6">
              {currentBatch && (
                <div className="space-y-6">
                  {/* Overall Progress */}
                  <Card className="p-6 bg-gradient-to-br from-slate-50 to-white">
                    <div className="flex justify-between items-start mb-4">
                      <div>
                        <h3 className="text-lg font-semibold flex items-center gap-2">
                          <Activity className="w-5 h-5 text-blue-500" />
                          Batch Progress
                        </h3>
                        <p className="text-sm text-slate-500 mt-1">
                          Processing {currentBatch.totalJobs} images
                        </p>
                      </div>
                      <Badge 
                        variant={
                          currentBatch.status === 'completed' ? 'success' :
                          currentBatch.status === 'processing' ? 'default' :
                          currentBatch.status === 'partial' ? 'warning' :
                          'destructive'
                        }
                        className="text-sm"
                      >
                        {currentBatch.status}
                      </Badge>
                    </div>

                    <Progress 
                      value={currentBatch.progress} 
                      className="h-3 mb-4"
                    />

                    <div className="grid grid-cols-3 gap-4 mt-6">
                      <div className="text-center p-4 bg-green-50 rounded-lg">
                        <CheckCircle2 className="w-8 h-8 text-green-500 mx-auto mb-2" />
                        <p className="text-2xl font-bold text-green-700">{currentBatch.completedJobs}</p>
                        <p className="text-sm text-green-600">Completed</p>
                      </div>
                      <div className="text-center p-4 bg-blue-50 rounded-lg">
                        <Clock className="w-8 h-8 text-blue-500 mx-auto mb-2" />
                        <p className="text-2xl font-bold text-blue-700">
                          {currentBatch.totalJobs - currentBatch.completedJobs - currentBatch.failedJobs}
                        </p>
                        <p className="text-sm text-blue-600">Processing</p>
                      </div>
                      <div className="text-center p-4 bg-red-50 rounded-lg">
                        <AlertTriangle className="w-8 h-8 text-red-500 mx-auto mb-2" />
                        <p className="text-2xl font-bold text-red-700">{currentBatch.failedJobs}</p>
                        <p className="text-sm text-red-600">Failed</p>
                      </div>
                    </div>
                  </Card>

                  {/* Points Usage */}
                  <Card className="p-6">
                    <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
                      <PointsIcon className="w-5 h-5 text-purple-600" />
                      Points Usage
                    </h3>
                    <div className="space-y-3">
                      <div className="flex justify-between items-center p-3 bg-slate-50 rounded-lg">
                        <span className="text-slate-600">Reserved</span>
                        <span className="font-semibold">{currentBatch.pointsReserved}</span>
                      </div>
                      <div className="flex justify-between items-center p-3 bg-slate-50 rounded-lg">
                        <span className="text-slate-600">Used</span>
                        <span className="font-semibold text-blue-600">{currentBatch.pointsUsed}</span>
                      </div>
                      {currentBatch.pointsRefunded > 0 && (
                        <div className="flex justify-between items-center p-3 bg-green-50 rounded-lg">
                          <span className="text-green-700">Refunded</span>
                          <span className="font-semibold text-green-700">{currentBatch.pointsRefunded}</span>
                        </div>
                      )}
                    </div>
                  </Card>

                  {/* File Progress List */}
                  <Card className="p-6">
                    <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
                      <FileImage className="w-5 h-5 text-slate-600" />
                      File Progress
                    </h3>
                    <div className="space-y-2 max-h-96 overflow-y-auto">
                      {files.map((file) => (
                        <div key={file.id} className="flex items-center gap-4 p-3 bg-slate-50 rounded-lg">
                          <div className="w-12 h-12 rounded overflow-hidden bg-white border border-slate-200">
                            <Image
                              src={file.preview}
                              alt={file.name || 'File preview'}
                              width={48}
                              height={48}
                              className="w-full h-full object-cover"
                            />
                          </div>
                          <div className="flex-1">
                            <p className="font-medium text-sm truncate">{file.name}</p>
                            <div className="flex items-center gap-2 mt-1">
                              {file.status === 'processing' && (
                                <>
                                  <Loader2 className="w-3 h-3 text-blue-500 animate-spin" />
                                  <span className="text-xs text-blue-600">Processing...</span>
                                </>
                              )}
                              {file.status === 'completed' && (
                                <>
                                  <CheckCircle2 className="w-3 h-3 text-green-500" />
                                  <span className="text-xs text-green-600">Completed</span>
                                </>
                              )}
                              {file.status === 'failed' && (
                                <>
                                  <AlertCircle className="w-3 h-3 text-red-500" />
                                  <span className="text-xs text-red-600">Failed</span>
                                </>
                              )}
                              {file.status === 'pending' && (
                                <>
                                  <Clock className="w-3 h-3 text-slate-400" />
                                  <span className="text-xs text-slate-500">Waiting</span>
                                </>
                              )}
                            </div>
                          </div>
                          {file.status === 'processing' && (
                            <div className="w-24">
                              <Progress value={file.progress} className="h-1" />
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  </Card>
                </div>
              )}
            </TabsContent>

            {/* Results Tab */}
            <TabsContent value="results" className="p-6">
              {currentBatch && currentBatch.completedJobs > 0 && (
                <div className="space-y-6">
                  {/* Results Header */}
                  <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
                    <div>
                      <h3 className="text-lg font-semibold flex items-center gap-2">
                        <CheckCheck className="w-5 h-5 text-green-500" />
                        Processing Results
                      </h3>
                      <p className="text-sm text-slate-500 mt-1">
                        {currentBatch.completedJobs} images processed successfully
                      </p>
                    </div>
                    
                    <div className="flex flex-wrap gap-2">
                      {/* View Mode Toggle */}
                      <div className="flex items-center bg-slate-100 rounded-lg p-1">
                        <button
                          onClick={() => setViewMode('grid')}
                          className={cn(
                            "px-3 py-1.5 rounded text-sm font-medium transition-colors",
                            viewMode === 'grid' 
                              ? "bg-white text-slate-900 shadow-sm" 
                              : "text-slate-600 hover:text-slate-900"
                          )}
                        >
                          <Grid3X3 className="w-4 h-4" />
                        </button>
                        <button
                          onClick={() => setViewMode('list')}
                          className={cn(
                            "px-3 py-1.5 rounded text-sm font-medium transition-colors",
                            viewMode === 'list' 
                              ? "bg-white text-slate-900 shadow-sm" 
                              : "text-slate-600 hover:text-slate-900"
                          )}
                        >
                          <BarChart3 className="w-4 h-4" />
                        </button>
                      </div>

                      {/* Sort and Filter */}
                      <select
                        value={sortBy}
                        onChange={(e) => setSortBy(e.target.value as 'name' | 'status' | 'date')}
                        className="px-3 py-1.5 text-sm border border-slate-200 rounded-lg"
                      >
                        <option value="name">Sort by Name</option>
                        <option value="status">Sort by Status</option>
                        <option value="time">Sort by Time</option>
                      </select>

                      <select
                        value={filterStatus}
                        onChange={(e) => setFilterStatus(e.target.value as 'all' | 'completed' | 'failed')}
                        className="px-3 py-1.5 text-sm border border-slate-200 rounded-lg"
                      >
                        <option value="all">All Files</option>
                        <option value="completed">Completed Only</option>
                        <option value="failed">Failed Only</option>
                      </select>
                    </div>
                  </div>

                  {/* Action Buttons */}
                  <div className="flex flex-wrap gap-3">
                    <Button
                      onClick={selectAll}
                      variant="outline"
                      size="sm"
                    >
                      <CheckCheck className="w-4 h-4 mr-1" />
                      Select All
                    </Button>
                    <Button
                      onClick={deselectAll}
                      variant="outline"
                      size="sm"
                      disabled={selectedResults.size === 0}
                    >
                      <X className="w-4 h-4 mr-1" />
                      Deselect All
                    </Button>
                    <Button
                      onClick={downloadSelected}
                      variant="outline"
                      size="sm"
                      disabled={selectedResults.size === 0}
                    >
                      <Download className="w-4 h-4 mr-1" />
                      Download Selected ({selectedResults.size})
                    </Button>
                    <Button
                      onClick={downloadAll}
                      className="bg-gradient-to-r from-green-600 to-emerald-600 hover:from-green-700 hover:to-emerald-700"
                      size="sm"
                    >
                      <FileDown className="w-4 h-4 mr-1" />
                      Download All
                    </Button>
                    {currentBatch.failedJobs > 0 && (
                      <Button
                        onClick={retryFailed}
                        variant="outline"
                        size="sm"
                        className="border-orange-300 text-orange-700 hover:bg-orange-50"
                      >
                        <RefreshCw className="w-4 h-4 mr-1" />
                        Retry Failed ({currentBatch.failedJobs})
                      </Button>
                    )}
                  </div>

                  {/* Background Options */}
                  {selectedResults.size > 0 && (
                    <Card className="p-4 bg-gradient-to-r from-purple-50 to-blue-50">
                      <h4 className="font-semibold mb-3 flex items-center gap-2">
                        <Palette className="w-5 h-5 text-purple-600" />
                        Apply Background
                      </h4>
                      <div className="flex flex-wrap gap-3">
                        <select
                          value={backgroundConfig.type}
                          onChange={(e) => setBackgroundConfig(prev => ({ 
                            ...prev, 
                            type: e.target.value as BackgroundConfig['type'] 
                          }))}
                          className="px-3 py-2 text-sm border border-purple-200 rounded-lg bg-white"
                        >
                          <option value="transparent">Transparent</option>
                          <option value="color">Solid Color</option>
                          <option value="gradient">Gradient</option>
                          <option value="pattern">Pattern</option>
                        </select>

                        {backgroundConfig.type === 'color' && (
                          <input
                            type="color"
                            value={backgroundConfig.value || '#FFFFFF'}
                            onChange={(e) => setBackgroundConfig(prev => ({ 
                              ...prev, 
                              value: e.target.value 
                            }))}
                            className="h-9 rounded border border-purple-200"
                          />
                        )}

                        {backgroundConfig.type === 'gradient' && (
                          <>
                            <input
                              type="color"
                              value={backgroundConfig.gradientStart || '#FF0000'}
                              onChange={(e) => setBackgroundConfig(prev => ({ 
                                ...prev, 
                                gradientStart: e.target.value 
                              }))}
                              className="h-9 rounded border border-purple-200"
                            />
                            <input
                              type="color"
                              value={backgroundConfig.gradientEnd || '#0000FF'}
                              onChange={(e) => setBackgroundConfig(prev => ({ 
                                ...prev, 
                                gradientEnd: e.target.value 
                              }))}
                              className="h-9 rounded border border-purple-200"
                            />
                          </>
                        )}

                        <Button
                          onClick={applyBackgroundToSelected}
                          disabled={isApplyingBackground}
                          size="sm"
                          className="bg-gradient-to-r from-purple-600 to-blue-600"
                        >
                          {isApplyingBackground ? (
                            <>
                              <Loader2 className="w-4 h-4 mr-1 animate-spin" />
                              Applying...
                            </>
                          ) : (
                            <>
                              <Sparkles className="w-4 h-4 mr-1" />
                              Apply to Selected
                            </>
                          )}
                        </Button>
                      </div>
                    </Card>
                  )}

                  {/* Results Grid/List */}
                  <div className={cn(
                    viewMode === 'grid' 
                      ? "grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4"
                      : "space-y-3"
                  )}>
                    {sortedAndFilteredFiles
                      .filter(file => file.status === 'completed' || file.status === 'failed')
                      .map((file) => (
                        <motion.div
                          key={file.id}
                          initial={{ opacity: 0, y: 20 }}
                          animate={{ opacity: 1, y: 0 }}
                          className={cn(
                            "relative group",
                            viewMode === 'list' && "flex items-center gap-4 p-4 bg-white rounded-lg border border-slate-200"
                          )}
                        >
                          {viewMode === 'grid' ? (
                            <>
                              <div className="aspect-square rounded-lg overflow-hidden bg-slate-100 border-2 border-slate-200 hover:border-purple-400 transition-colors">
                                {file.resultUrl ? (
                                  <AuthenticatedImage
                                    src={file.resultUrl}
                                    alt={file.name || 'Processed image'}
                                    className="w-full h-full object-cover"
                                  />
                                ) : (
                                  <div className="w-full h-full flex items-center justify-center">
                                    <AlertCircle className="w-8 h-8 text-red-400" />
                                  </div>
                                )}
                                
                                {/* Overlay Actions */}
                                <div className="absolute inset-0 bg-gradient-to-t from-black/60 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity">
                                  <div className="absolute bottom-0 left-0 right-0 p-3 flex justify-between items-end">
                                    <button
                                      onClick={() => toggleResultSelection(file.id)}
                                      className={cn(
                                        "p-2 rounded-lg transition-colors",
                                        selectedResults.has(file.id)
                                          ? "bg-purple-500 text-white"
                                          : "bg-white/90 text-slate-700 hover:bg-white"
                                      )}
                                    >
                                      <CheckCircle2 className="w-4 h-4" />
                                    </button>
                                    {file.resultUrl && (
                                      <div className="flex gap-2">
                                        <a
                                          href={file.resultUrl}
                                          target="_blank"
                                          rel="noopener noreferrer"
                                          className="p-2 bg-white/90 text-slate-700 rounded-lg hover:bg-white"
                                        >
                                          <Eye className="w-4 h-4" />
                                        </a>
                                        <a
                                          href={file.resultUrl}
                                          download={`processed_${file.name}`}
                                          className="p-2 bg-white/90 text-slate-700 rounded-lg hover:bg-white"
                                        >
                                          <Download className="w-4 h-4" />
                                        </a>
                                      </div>
                                    )}
                                  </div>
                                </div>
                              </div>
                              <p className="text-xs text-slate-600 mt-2 truncate">{file.name}</p>
                            </>
                          ) : (
                            <>
                              <input
                                type="checkbox"
                                checked={selectedResults.has(file.id)}
                                onChange={() => toggleResultSelection(file.id)}
                                className="rounded border-slate-300"
                              />
                              <div className="w-16 h-16 rounded overflow-hidden bg-slate-100 border border-slate-200">
                                {file.resultUrl ? (
                                  <Image
                                    src={file.resultUrl}
                                    alt={file.name || 'Result thumbnail'}
                                    width={64}
                                    height={64}
                                    className="w-full h-full object-cover"
                                  />
                                ) : (
                                  <div className="w-full h-full flex items-center justify-center">
                                    <AlertCircle className="w-6 h-6 text-red-400" />
                                  </div>
                                )}
                              </div>
                              <div className="flex-1">
                                <p className="font-medium text-sm">{file.name}</p>
                                <p className="text-xs text-slate-500">
                                  {file.status === 'completed' ? 'Processed successfully' : 'Processing failed'}
                                </p>
                              </div>
                              {file.status === 'completed' ? (
                                <CheckCircle2 className="w-5 h-5 text-green-500" />
                              ) : (
                                <AlertCircle className="w-5 h-5 text-red-500" />
                              )}
                              {file.resultUrl && (
                                <div className="flex gap-2">
                                  <a
                                    href={file.resultUrl}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="p-2 hover:bg-slate-100 rounded-lg"
                                  >
                                    <Eye className="w-4 h-4" />
                                  </a>
                                  <a
                                    href={file.resultUrl}
                                    download={`processed_${file.name}`}
                                    className="p-2 hover:bg-slate-100 rounded-lg"
                                  >
                                    <Download className="w-4 h-4" />
                                  </a>
                                </div>
                              )}
                            </>
                          )}
                        </motion.div>
                      ))}
                  </div>
                </div>
              )}
            </TabsContent>
          </Tabs>
        </Card>

        {/* Error Display */}
        {error && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            className="mt-6 p-4 bg-red-50 border border-red-200 rounded-lg flex items-start gap-3"
          >
            <AlertCircle className="w-5 h-5 text-red-500 mt-0.5" />
            <div className="flex-1">
              <p className="text-sm font-medium text-red-800">Processing Error</p>
              <div className="text-sm text-red-600 mt-1">
                {(() => {
                  // Parse and display error properly
                  try {
                    const parsed = JSON.parse(error)
                    if (Array.isArray(parsed)) {
                      return (
                        <ul className="list-disc list-inside">
                          {parsed.map((item, idx) => (
                            <li key={idx}>{typeof item === 'object' ? JSON.stringify(item) : item}</li>
                          ))}
                        </ul>
                      )
                    }
                    return typeof parsed === 'object' ? JSON.stringify(parsed, null, 2) : error
                  } catch {
                    return error
                  }
                })()}
              </div>
            </div>
            <button
              onClick={() => setError('')}
              className="text-red-500 hover:text-red-700"
            >
              <X className="w-4 h-4" />
            </button>
          </motion.div>
        )}
      </div>
    </div>
  )
}