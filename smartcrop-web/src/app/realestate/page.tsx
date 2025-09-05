'use client'

import { useState, useCallback, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { motion } from 'framer-motion'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card'
import { AuthenticatedImage } from '@/components/AuthenticatedImage'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { 
  Upload, 
  X, 
  CheckCircle2, 
  AlertCircle,
  Clock,
  Loader2,
  RefreshCw,
  FileDown,
  Sparkles,
  Image as ImageIcon,
  Trees,
  Building2,
  ArrowLeft,
  CheckCircle,
  Info
} from 'lucide-react'
import { Badge } from '@/components/ui/badge'
import { useDropzone } from 'react-dropzone'
import { apiClient } from '@/lib/api'
import { useAuth } from '@/contexts/AuthContext'
import { UserMenu } from '@/components/shared/UserMenu'
import { toast } from 'sonner'
import { cn } from '@/lib/utils'
import { PointsIcon } from '@/components/ui/points-icon'
import Image from 'next/image'
import { getImageStorage, type ImageMetadata } from '@/lib/imageStorage'
import { getFeatureCost } from '@/lib/pricing-api'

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
}

// Templates with features
const TEMPLATES = [
  {
    id: 'picture-essential',
    name: 'Picture Essential',
    description: 'Professional corrections for MLS listings',
    icon: ImageIcon,
    gradient: 'from-blue-500 to-cyan-600',
    previewImage: '/images/templates/realestate/picture-essential/preview.webp',
    features: [
      { id: 'hdr_exposure', label: 'HDR/Exposure Blending', description: 'Balance lighting' },
      { id: 'color_correction', label: 'Balance Lighting', description: 'Fix white balance' },
      { id: 'perspective_correction', label: 'Perspective Fix', description: 'Straighten lines' },
      { id: 'brightness_optimization', label: 'Brightness', description: 'Brighten rooms' },
      { id: 'image_enhancement', label: 'Enhancement', description: 'Sharpen details' }
    ]
  },
  {
    id: 'outdoor-enhancement',
    name: 'Outdoor Enhancement',
    description: 'Perfect for curb appeal and exteriors',
    icon: Trees,
    gradient: 'from-green-500 to-emerald-600',
    previewImage: '/images/templates/realestate/outdoor-enhancement/preview.webp',
    features: [
      { id: 'sky_replacement', label: 'Sky Replacement', description: 'Blue skies' },
      { id: 'twilight_conversion', label: 'Twilight Mode', description: 'Evening ambiance' },
      { id: 'object_removal', label: 'Object Removal', description: 'Remove clutter' },
      { id: 'lawn_enhancement', label: 'Lawn Enhancement', description: 'Green grass' }
    ]
  },
  {
    id: 'indoor-enhancement',
    name: 'Indoor Enhancement',
    description: 'Transform empty spaces into homes',
    icon: Building2,
    gradient: 'from-purple-500 to-pink-600',
    previewImage: '/images/templates/realestate/indoor-enhancement/preview.webp',
    features: [
      { id: 'virtual_staging', label: 'Virtual Staging', description: 'Add furniture' }
    ]
  }
]

export default function RealEstatePage() {
  const router = useRouter()
  const { user } = useAuth()
  const [files, setFiles] = useState<FileWithPreview[]>([])
  const [selectedTemplate, setSelectedTemplate] = useState<string | null>(null)
  const [isProcessing, setIsProcessing] = useState(false)
  const [currentBatch, setCurrentBatch] = useState<BatchJob | null>(null)
  const [pollingBatchId, setPollingBatchId] = useState<string | null>(null)
  const [activeTab, setActiveTab] = useState<'upload' | 'progress' | 'results'>('upload')
  const [pointsPerImage, setPointsPerImage] = useState(2) // Default to 2

  // Fetch pricing configuration on mount
  useEffect(() => {
    getFeatureCost('realestate').then(cost => {
      setPointsPerImage(cost)
    }).catch(err => {
      console.error('Failed to fetch pricing:', err)
      // Keep default of 2
    })
  }, [])

  // Polling for batch status
  useEffect(() => {
    if (!pollingBatchId) return

    const pollStatus = async () => {
      try {
        const status = await apiClient.getBatchStatus(pollingBatchId)
        
        // Debug log
        console.log('Batch status update:', status)
        
        // Update batch progress
        setCurrentBatch(prev => prev ? {
          ...prev,
          completedJobs: status.completed_jobs || 0,
          failedJobs: status.failed_jobs || 0,
          progress: status.progress || 0,
          status: status.status,
          pointsUsed: status.pointsUsed || status.points_used || 0,
          pointsRefunded: status.pointsRefunded || 0
        } : null)
        
        // Update file statuses based on job results
        // The API can return either 'jobs' or 'results' or 'items' field
        interface StatusWithJobs extends Omit<typeof status, 'jobs' | 'results'> {
          jobs?: Array<{
            job_id?: string
            jobId?: string
            status: string
            result_url?: string
            resultUrl?: string
            error_message?: string
            error?: string
          }>
          results?: Array<{
            job_id?: string
            jobId?: string
            status: string
            result_url?: string
            resultUrl?: string
            error_message?: string
            error?: string
          }>
          items?: Array<{
            job_id?: string
            jobId?: string
            status: string
            result_url?: string
            resultUrl?: string
            error_message?: string
            error?: string
          }>
        }
        
        const statusWithJobs = status as unknown as StatusWithJobs
        const jobs = statusWithJobs.jobs || statusWithJobs.results || statusWithJobs.items
        
        console.log('Jobs/Results from status:', jobs)
        
        if (jobs && jobs.length > 0) {
          console.log('Updating file statuses for', jobs.length, 'jobs')
          
          // Track newly completed files for caching
          const newlyCompleted: Array<{ file: FileWithPreview; jobId: string }> = []
          
          setFiles(prevFiles => {
            const updatedFiles = prevFiles.map((file, index) => {
              // Since we don't have jobIds for files in real estate, match by index
              const job = jobs[index]
              if (job) {
                const jobId = job.job_id || job.jobId || `job_${index}`
                const fileStatus = job.status === 'completed' ? 'completed' : 
                                  job.status === 'failed' ? 'failed' : 'processing'
                const resultUrl = job.result_url || job.resultUrl
                
                console.log(`Updating file ${file.name}:`, {
                  status: fileStatus,
                  resultUrl: resultUrl
                })
                
                // Track newly completed files
                if (fileStatus === 'completed' && file.status !== 'completed' && resultUrl) {
                  newlyCompleted.push({
                    file: { ...file, resultUrl },
                    jobId: jobId
                  })
                }
                
                return {
                  ...file,
                  status: fileStatus,
                  resultUrl: resultUrl,
                  jobId: jobId,
                  progress: fileStatus === 'completed' ? 100 : 
                           fileStatus === 'failed' ? 100 : 50,
                  error: job.error_message || job.error
                }
              }
              return file
            })
            
            // Cache newly completed images
            newlyCompleted.forEach(({ file, jobId }) => {
              cacheCompletedImage(file, jobId)
            })
            
            return updatedFiles
          })
        }
        
        // Check if batch is complete
        const allJobsDone = status.completed_jobs + status.failed_jobs >= status.total_jobs
        
        if (allJobsDone || status.status === 'completed' || status.status === 'failed') {
          setPollingBatchId(null)
          setIsProcessing(false)
          
          // Status is tracked in currentBatch, no need for separate batchStatus
          
          setActiveTab('results')
          toast.success('Processing completed!')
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
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg', '.gif', '.webp']
    },
    maxFiles: 100,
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
  }

  const handleTemplateSelect = (templateId: string) => {
    setSelectedTemplate(templateId)
  }

  // Cache completed images to IndexedDB for gallery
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
      const template = TEMPLATES.find(t => t.id === selectedTemplate)
      
      const metadata: ImageMetadata = {
        key: `${user.id}_${jobId}_realestate_${selectedTemplate}`,
        jobId: jobId,
        styleCode: 'realestate',
        styleName: 'Real Estate Enhancement',
        templateCode: selectedTemplate || undefined,
        userId: user.id,
        timestamp: Date.now(),
        type: 'styled',
        url: file.resultUrl,
        size: blob.size,
        model: 'flux_dev', // or get from batch metadata
        prompt: template?.name || 'Real Estate Enhancement',
        cost: pointsPerImage
      }
      
      await storage.saveImage(metadata.key, blob, metadata)
      console.log('Cached real estate image to gallery:', metadata.key)
    } catch (error) {
      console.error('Failed to cache image:', error)
    }
  }


  const processBatch = async () => {
    if (!user) {
      toast.error('Please sign in to process images')
      router.push('/login')
      return
    }

    if (!selectedTemplate) {
      toast.error('Please select an enhancement template to continue')
      return
    }

    const pointsNeeded = files.length * pointsPerImage
    
    if (user.points_balance < pointsNeeded) {
      toast.error(`Not enough points. You need ${pointsNeeded} points but have ${user.points_balance}`)
      router.push('/pricing')
      return
    }

    setIsProcessing(true)
    setActiveTab('progress')

    try {
      const formData = new FormData()
      
      // Append all files
      files.forEach(fileWrapper => {
        formData.append('files', fileWrapper.file)
      })
      
      // Append template (required)
      formData.append('template', selectedTemplate)

      // Create batch using real estate endpoint
      const response = await apiClient.processRealEstateBatch(formData)
      
      const batchData: BatchJob = {
        id: response.batch_id,
        status: response.status,
        totalJobs: response.total_jobs,
        completedJobs: 0,
        failedJobs: 0,
        pointsReserved: response.points_reserved,
        pointsUsed: 0,
        pointsRefunded: 0,
        progress: 0,
        createdAt: new Date().toISOString()
      }

      setCurrentBatch(batchData)
      
      // Start polling for status
      setPollingBatchId(response.batch_id)
      
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Failed to start processing'
      toast.error(errorMessage)
      setIsProcessing(false)
    }
  }

  const downloadAll = async () => {
    const completedFiles = files.filter(f => f.status === 'completed' && f.resultUrl)
    for (const file of completedFiles) {
      if (file.resultUrl) {
        const link = document.createElement('a')
        link.href = file.resultUrl
        link.download = file.name.replace(/\.[^/.]+$/, '_enhanced.jpg')
        link.click()
        await new Promise(resolve => setTimeout(resolve, 100))
      }
    }
  }

  const retryFailed = () => {
    toast.info('Retry functionality coming soon')
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-800">
      {/* Fixed Top Right Avatar */}
      <div className="fixed top-6 right-6 z-50">
        <UserMenu />
      </div>

      {/* Back Button */}
      <div className="absolute top-6 left-6 z-40">
        <Button
          variant="ghost"
          onClick={() => router.push('/')}
          className="text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700"
        >
          <ArrowLeft className="mr-2 h-4 w-4" />
          Back to Home
        </Button>
      </div>

      {/* Header */}
      <div className="bg-gradient-to-r from-indigo-600 to-purple-600 text-white py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-8">
            <h1 className="text-4xl font-bold mb-3">Professional Real Estate Photo Enhancement</h1>
            <p className="text-lg text-white/90">
              Transform property photos with AI-powered enhancements. MLS-ready in seconds.
            </p>
          </div>
          
          {/* How It Works - Inline */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 max-w-3xl mx-auto">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-white/20 rounded-full flex items-center justify-center flex-shrink-0">
                <span className="text-white font-bold">1</span>
              </div>
              <div className="text-left">
                <p className="text-sm font-semibold">Choose Template</p>
                <p className="text-xs text-white/80">Select your enhancement type</p>
              </div>
            </div>
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-white/20 rounded-full flex items-center justify-center flex-shrink-0">
                <span className="text-white font-bold">2</span>
              </div>
              <div className="text-left">
                <p className="text-sm font-semibold">Upload Images</p>
                <p className="text-xs text-white/80">Batch process 1-100 photos</p>
              </div>
            </div>
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-white/20 rounded-full flex items-center justify-center flex-shrink-0">
                <span className="text-white font-bold">3</span>
              </div>
              <div className="text-left">
                <p className="text-sm font-semibold">Download Results</p>
                <p className="text-xs text-white/80">Get enhanced images</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {!selectedTemplate ? (
          /* Template Selection */
          <div className="space-y-6">
            <div className="text-center mb-8">
              <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">Choose Your Enhancement Template</h2>
              <p className="text-gray-600 dark:text-gray-400">Select the type of enhancements for your property photos</p>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {TEMPLATES.map((template, index) => {
                const IconComponent = template.icon
                return (
                  <motion.div
                    key={template.id}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.1 * index, duration: 0.3 }}
                  >
                    <Card
                      className="relative overflow-hidden cursor-pointer transition-all duration-300 hover:scale-105 hover:shadow-xl group"
                      onClick={() => handleTemplateSelect(template.id)}
                    >
                      <CardContent className="p-0">
                        {/* Template Header */}
                        <div className={`bg-gradient-to-r ${template.gradient} p-6 text-white`}>
                          <div className="flex items-center justify-between mb-4">
                            <IconComponent className="w-12 h-12" />
                            <span className="flex items-center text-sm font-medium bg-white/20 backdrop-blur-sm px-2.5 py-1 rounded-full">
                              <PointsIcon className="mr-1 w-3.5 h-3.5" />
                              {pointsPerImage} per image
                            </span>
                          </div>
                          <h3 className="text-xl font-bold mb-2">{template.name}</h3>
                          <p className="text-white/90 text-sm">{template.description}</p>
                        </div>
                        
                        {/* Features List */}
                        <div className="p-6">
                          <h4 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-3">Included Features:</h4>
                          <ul className="space-y-2">
                            {template.features.map((feature) => (
                              <li key={feature.id} className="flex items-start">
                                <CheckCircle className="w-4 h-4 text-green-500 mr-2 mt-0.5 flex-shrink-0" />
                                <div>
                                  <span className="font-medium text-gray-900 dark:text-white">{feature.label}</span>
                                  <span className="text-gray-500 dark:text-gray-400 text-sm"> - {feature.description}</span>
                                </div>
                              </li>
                            ))}
                          </ul>
                          
                          {/* Select Button */}
                          <Button className="w-full mt-6 group-hover:shadow-lg transition-shadow">
                            <Sparkles className="w-4 h-4 mr-2" />
                            Select This Template
                          </Button>
                        </div>
                      </CardContent>
                    </Card>
                  </motion.div>
                )
              })}
            </div>
          </div>
        ) : (
          /* Upload Interface */
          <div className="space-y-6">
            {/* Selected Template Header */}
            <Card className="border-2 border-purple-200 dark:border-purple-800 bg-purple-50 dark:bg-purple-900/20">
              <CardHeader className="pb-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    {(() => {
                      const template = TEMPLATES.find(t => t.id === selectedTemplate)
                      const IconComponent = template?.icon || ImageIcon
                      return (
                        <>
                          <div className={`p-2 rounded-lg bg-gradient-to-r ${template?.gradient}`}>
                            <IconComponent className="w-6 h-6 text-white" />
                          </div>
                          <div>
                            <h3 className="font-semibold text-lg">{template?.name}</h3>
                            <p className="text-sm text-gray-600 dark:text-gray-400">{template?.description}</p>
                          </div>
                        </>
                      )
                    })()}
                  </div>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setSelectedTemplate(null)}
                  >
                    Change Template
                  </Button>
                </div>
              </CardHeader>
            </Card>

            <Tabs value={activeTab} onValueChange={(v) => setActiveTab(v as 'upload' | 'progress' | 'results')}>
              <TabsList className="grid w-full grid-cols-3">
                <TabsTrigger value="upload" className="flex items-center gap-2">
                  <Upload className="h-4 w-4" />
                  Upload
                </TabsTrigger>
                <TabsTrigger value="progress" className="flex items-center gap-2">
                  <Loader2 className="h-4 w-4" />
                  Progress
                  {currentBatch && (
                    <span className="ml-1 text-xs bg-blue-500 text-white px-1.5 py-0.5 rounded-full">
                      {currentBatch.completedJobs}/{currentBatch.totalJobs}
                    </span>
                  )}
                </TabsTrigger>
                <TabsTrigger value="results" className="flex items-center gap-2">
                  <FileDown className="h-4 w-4" />
                  Results
                  {currentBatch && currentBatch.completedJobs > 0 && (
                    <span className="ml-1 text-xs bg-green-500 text-white px-1.5 py-0.5 rounded-full">
                      {currentBatch.completedJobs}
                    </span>
                  )}
                </TabsTrigger>
              </TabsList>

              <TabsContent value="upload" className="space-y-6">
                {/* File Upload */}
                <Card>
                  <CardHeader>
                    <CardTitle>Upload Images</CardTitle>
                    <CardDescription>
                      Drag and drop or click to upload images (1-100 files)
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div
                      {...getRootProps()}
                      className={cn(
                        "border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-all",
                        isDragActive
                          ? "border-indigo-500 bg-indigo-50 dark:bg-indigo-900/20"
                          : "border-gray-300 hover:border-gray-400 dark:border-gray-600 dark:hover:border-gray-500"
                      )}
                    >
                      <input {...getInputProps()} />
                      <Upload className="mx-auto h-12 w-12 text-gray-400" />
                      <p className="mt-2 text-sm text-gray-600 dark:text-gray-400">
                        {isDragActive ? (
                          "Drop the images here..."
                        ) : (
                          <>
                            <span className="font-semibold">Click to upload</span> or drag and drop
                          </>
                        )}
                      </p>
                      <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                        PNG, JPG, WEBP up to 10MB each
                      </p>
                    </div>

                    {files.length > 0 && (
                      <div className="mt-4 space-y-2">
                        <div className="flex justify-between items-center">
                          <p className="text-sm font-medium">{files.length} files selected</p>
                          <Button variant="ghost" size="sm" onClick={clearAll}>
                            Clear all
                          </Button>
                        </div>
                        <div className="space-y-2 max-h-40 overflow-y-auto">
                          {files.map((file) => (
                            <div
                              key={file.id}
                              className="flex items-center justify-between p-2 bg-gray-50 dark:bg-gray-800 rounded"
                            >
                              <div className="flex items-center space-x-2">
                                <Image
                                  src={file.preview}
                                  alt={file.name}
                                  width={32}
                                  height={32}
                                  className="rounded object-cover"
                                />
                                <span className="text-sm truncate max-w-xs">{file.name}</span>
                              </div>
                              <Button
                                variant="ghost"
                                size="sm"
                                onClick={() => removeFile(file.id)}
                              >
                                <X className="h-4 w-4" />
                              </Button>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </CardContent>
                </Card>

                {/* Upload Button */}
                <div className="flex justify-end">
                  <Button
                    size="lg"
                    onClick={processBatch}
                    disabled={files.length === 0 || isProcessing}
                    className="min-w-[200px]"
                  >
                    {isProcessing ? (
                      <>
                        <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                        Processing...
                      </>
                    ) : (
                      <>
                        <Sparkles className="mr-2 h-4 w-4" />
                        Enhance {files.length} {files.length === 1 ? 'Image' : 'Images'} ({files.length * pointsPerImage} points)
                      </>
                    )}
                  </Button>
                </div>
              </TabsContent>

              <TabsContent value="progress" className="space-y-6">
                <Card>
                  <CardHeader>
                    <CardTitle>Processing Status</CardTitle>
                    <CardDescription>
                      {currentBatch ? `Enhancing ${currentBatch.totalJobs} images with ${selectedTemplate ? TEMPLATES.find(t => t.id === selectedTemplate)?.name : 'selected template'}` : 'No active processing'}
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    {currentBatch ? (
                      <div className="space-y-6">
                        {/* Overall Progress */}
                        <div>
                          <div className="flex justify-between text-sm mb-2">
                            <span className="font-medium">Overall Progress</span>
                            <span className="font-bold text-blue-600">{Math.round(currentBatch.progress)}%</span>
                          </div>
                          <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-4 overflow-hidden relative">
                            <div 
                              className="bg-gradient-to-r from-blue-500 to-blue-600 h-full rounded-full transition-all duration-500 ease-out relative"
                              style={{ width: `${currentBatch.progress}%` }}
                            >
                              {/* Animated stripes for active progress */}
                              {isProcessing && currentBatch.progress > 0 && currentBatch.progress < 100 && (
                                <div className="absolute inset-0 bg-stripes animate-stripes rounded-full" />
                              )}
                            </div>
                          </div>
                        </div>
                        
                        {/* Stats Grid */}
                        <div className="grid grid-cols-3 gap-4 text-center">
                          <div className="space-y-1 p-3 bg-green-50 dark:bg-green-900/20 rounded-lg">
                            <CheckCircle2 className="h-8 w-8 text-green-500 mx-auto" />
                            <p className="text-2xl font-bold text-green-700 dark:text-green-400">{currentBatch.completedJobs}</p>
                            <p className="text-xs text-gray-600 dark:text-gray-400">Completed</p>
                          </div>
                          <div className="space-y-1 p-3 bg-yellow-50 dark:bg-yellow-900/20 rounded-lg">
                            <Loader2 className={cn(
                              "h-8 w-8 text-yellow-500 mx-auto",
                              isProcessing && "animate-spin"
                            )} />
                            <p className="text-2xl font-bold text-yellow-700 dark:text-yellow-400">
                              {currentBatch.totalJobs - currentBatch.completedJobs - currentBatch.failedJobs}
                            </p>
                            <p className="text-xs text-gray-600 dark:text-gray-400">Processing</p>
                          </div>
                          <div className="space-y-1 p-3 bg-red-50 dark:bg-red-900/20 rounded-lg">
                            <AlertCircle className="h-8 w-8 text-red-500 mx-auto" />
                            <p className="text-2xl font-bold text-red-700 dark:text-red-400">{currentBatch.failedJobs}</p>
                            <p className="text-xs text-gray-600 dark:text-gray-400">Failed</p>
                          </div>
                        </div>

                        {/* Individual File Status */}
                        {files.length > 0 && (
                          <div>
                            <h4 className="text-sm font-medium mb-3">Individual File Status</h4>
                            <div className="space-y-2 max-h-64 overflow-y-auto custom-scrollbar">
                              {files.map((file) => (
                                <div
                                  key={file.id}
                                  className="flex items-center justify-between p-3 bg-gray-50 dark:bg-gray-800 rounded-lg"
                                >
                                  <div className="flex items-center space-x-3 flex-1">
                                    <Image
                                      src={file.preview}
                                      alt={file.name}
                                      width={40}
                                      height={40}
                                      className="rounded object-cover"
                                    />
                                    <div className="flex-1 min-w-0">
                                      <p className="text-sm font-medium truncate">{file.name}</p>
                                      <div className="flex items-center gap-2 mt-1">
                                        {file.status === 'pending' && (
                                          <Badge variant="secondary" className="text-xs">
                                            <Clock className="h-3 w-3 mr-1" />
                                            Queued
                                          </Badge>
                                        )}
                                        {file.status === 'processing' && (
                                          <Badge variant="default" className="text-xs bg-blue-500">
                                            <Loader2 className="h-3 w-3 mr-1 animate-spin" />
                                            Processing
                                          </Badge>
                                        )}
                                        {file.status === 'completed' && (
                                          <Badge variant="default" className="text-xs bg-green-500">
                                            <CheckCircle2 className="h-3 w-3 mr-1" />
                                            Complete
                                          </Badge>
                                        )}
                                        {file.status === 'failed' && (
                                          <Badge variant="destructive" className="text-xs">
                                            <AlertCircle className="h-3 w-3 mr-1" />
                                            Failed
                                          </Badge>
                                        )}
                                      </div>
                                    </div>
                                  </div>
                                  {/* Individual progress bar for processing files */}
                                  {file.status === 'processing' && (
                                    <div className="w-24">
                                      <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2">
                                        <div 
                                          className="bg-blue-500 h-full rounded-full transition-all duration-300"
                                          style={{ width: `${file.progress || 0}%` }}
                                        />
                                      </div>
                                    </div>
                                  )}
                                </div>
                              ))}
                            </div>
                          </div>
                        )}

                        {/* Additional Info */}
                        <div className="mt-4 p-3 bg-blue-50 dark:bg-blue-900/20 rounded-lg">
                          <div className="flex items-start gap-2">
                            <Info className="h-4 w-4 text-blue-600 dark:text-blue-400 mt-0.5" />
                            <div className="text-sm text-blue-700 dark:text-blue-300">
                              <p className="font-medium">Processing with: {selectedTemplate ? TEMPLATES.find(t => t.id === selectedTemplate)?.name : 'Template'}</p>
                              <p className="text-xs mt-1 opacity-90">
                                Each image costs {pointsPerImage} points • Total: {currentBatch.pointsReserved} points reserved
                              </p>
                            </div>
                          </div>
                        </div>
                      </div>
                    ) : (
                      <div className="text-center py-12 text-gray-500">
                        <ImageIcon className="mx-auto h-12 w-12 text-gray-400 mb-4" />
                        <p className="text-lg font-medium">No Active Processing</p>
                        <p className="text-sm mt-2">Upload images in the Upload tab to start enhancing your property photos.</p>
                      </div>
                    )}
                  </CardContent>
                </Card>
              </TabsContent>

              <TabsContent value="results" className="space-y-6">
                <Card>
                  <CardHeader>
                    <div className="flex justify-between items-center">
                      <div>
                        <CardTitle>Results</CardTitle>
                        <CardDescription>
                          Your enhanced images are ready for download
                        </CardDescription>
                      </div>
                      <div className="flex gap-2">
                        <Button onClick={downloadAll} variant="outline">
                          <FileDown className="mr-2 h-4 w-4" />
                          Download All
                        </Button>
                        {files.some(f => f.status === 'failed') && (
                          <Button onClick={retryFailed} variant="outline">
                            <RefreshCw className="mr-2 h-4 w-4" />
                            Retry Failed
                          </Button>
                        )}
                      </div>
                    </div>
                  </CardHeader>
                  <CardContent>
                    {currentBatch && (
                      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                        <div>
                          <p className="text-sm text-gray-600">Total Images</p>
                          <p className="text-2xl font-bold">{currentBatch.totalJobs}</p>
                        </div>
                        <div>
                          <p className="text-sm text-gray-600">Success Rate</p>
                          <p className="text-2xl font-bold text-green-600">
                            {Math.round((currentBatch.completedJobs / currentBatch.totalJobs) * 100)}%
                          </p>
                        </div>
                        <div>
                          <p className="text-sm text-gray-600">Points Used</p>
                          <p className="text-2xl font-bold">{currentBatch.pointsUsed}</p>
                        </div>
                        <div>
                          <p className="text-sm text-gray-600">Points Refunded</p>
                          <p className="text-2xl font-bold">{currentBatch.pointsRefunded}</p>
                        </div>
                      </div>
                    )}
                    
                    {/* Results Grid */}
                    <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
                      {files.filter(f => f.status === 'completed' && f.resultUrl).map((file, index) => (
                        <div
                          key={file.id || index}
                          className="relative group rounded-lg overflow-hidden shadow-md hover:shadow-xl transition-shadow"
                        >
                          <div className="aspect-square bg-gray-100">
                            <AuthenticatedImage
                              src={file.resultUrl!}
                              alt={file.name}
                              className="w-full h-full object-cover"
                            />
                          </div>
                          
                          {/* File name overlay */}
                          <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/60 to-transparent p-2">
                            <p className="text-xs text-white truncate">{file.name}</p>
                          </div>
                          
                          {/* Download button on hover */}
                          <div className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity">
                            <Button
                              size="sm"
                              variant="secondary"
                              className="h-8 w-8 p-0"
                              onClick={() => {
                                const link = document.createElement('a')
                                link.href = file.resultUrl!
                                link.download = file.name.replace(/\.[^/.]+$/, '_enhanced.jpg')
                                link.click()
                              }}
                            >
                              <FileDown className="h-4 w-4" />
                            </Button>
                          </div>
                        </div>
                      ))}
                    </div>
                    
                    {/* Show placeholder if no results yet */}
                    {files.filter(f => f.status === 'completed' && f.resultUrl).length === 0 && (
                      <div className="text-center py-8 text-gray-500">
                        <CheckCircle2 className="mx-auto h-12 w-12 text-green-500 mb-4" />
                        <p className="text-lg font-medium">Processing Complete!</p>
                        <p className="text-sm mt-2">Your enhanced images are ready for download.</p>
                      </div>
                    )}
                  </CardContent>
                </Card>
              </TabsContent>
            </Tabs>
          </div>
        )}
      </div>
    </div>
  )
}