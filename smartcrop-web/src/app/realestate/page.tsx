'use client'

import { useState, useCallback, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { motion, AnimatePresence } from 'framer-motion'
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
  Info,
  Sun,
  Flower,
  Snowflake,
  Leaf,
  Sunrise,
  Sunset,
  Sprout,
  Cloud,
  Home,
  Sofa,
  Camera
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

interface CombinedSelections {
  category: string | null
  season?: string | null
  timeOfDay?: string | null
  enhancements?: string[]
  indoorOptions?: string[]
  essentialFeatures?: string[]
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

// Enhancement Categories
const CATEGORIES = [
  {
    id: 'outdoor',
    name: 'Outdoor Enhancement',
    description: 'Perfect curb appeal with seasonal and lighting options',
    icon: Trees,
    gradient: 'from-green-500 to-emerald-600',
    previewImage: '/images/templates/realestate/outdoor-enhancement/preview.webp'
  },
  {
    id: 'indoor',
    name: 'Indoor Enhancement',
    description: 'Transform empty spaces with virtual staging',
    icon: Building2,
    gradient: 'from-purple-500 to-pink-600',
    previewImage: '/images/templates/realestate/indoor-enhancement/preview.webp'
  },
  {
    id: 'essential',
    name: 'Picture Essential',
    description: 'Professional MLS-ready corrections',
    icon: Camera,
    gradient: 'from-blue-500 to-cyan-600',
    previewImage: '/images/templates/realestate/picture-essential/preview.webp'
  }
]

// Outdoor Enhancement Options
const OUTDOOR_OPTIONS = {
  seasons: [
    { id: 'spring-season', name: 'Spring', icon: Flower, color: 'text-pink-500' },
    { id: 'summer-season', name: 'Summer', icon: Sun, color: 'text-yellow-500' },
    { id: 'autumn-season', name: 'Autumn', icon: Leaf, color: 'text-orange-500' },
    { id: 'winter-season', name: 'Winter', icon: Snowflake, color: 'text-blue-500' },
    { id: null, name: 'Default', icon: Camera, color: 'text-gray-500' }
  ],
  timeOfDay: [
    { id: 'morning-light', name: 'Morning', icon: Sunrise, color: 'text-amber-500' },
    { id: 'evening-twilight', name: 'Evening', icon: Sunset, color: 'text-purple-500' },
    { id: null, name: 'Daylight', icon: Sun, color: 'text-yellow-500' }
  ],
  enhancements: [
    { id: 'lawn_enhancement', name: 'Lawn Enhancement', icon: Sprout, description: 'Lush green grass' },
    { id: 'sky_enhancement', name: 'Sky Enhancement', icon: Cloud, description: 'Perfect blue sky' },
    { id: 'object_removal', name: 'Object Removal', icon: X, description: 'Remove clutter' }
  ]
}

// Indoor Enhancement Options
const INDOOR_OPTIONS = {
  staging: [
    { id: 'virtual_staging', name: 'Virtual Staging', icon: Sofa, description: 'Add modern furniture', active: true },
    { id: 'lighting_enhancement', name: 'Lighting Enhancement', icon: Sun, description: 'Brighten spaces', active: false },
    { id: 'declutter', name: 'Declutter', icon: Sparkles, description: 'Clean up spaces', active: false }
  ]
}

// Picture Essential Features
const ESSENTIAL_FEATURES = [
  { id: 'hdr_exposure', label: 'HDR/Exposure', icon: Sun, active: true },
  { id: 'color_correction', label: 'Color Balance', icon: Camera, active: true },
  { id: 'perspective_fix', label: 'Perspective', icon: Home, active: true },
  { id: 'brightness', label: 'Brightness', icon: Sun, active: true },
  { id: 'sharpness', label: 'Sharpness', icon: Sparkles, active: true }
]

export default function RealEstatePage() {
  const router = useRouter()
  const { user } = useAuth()
  const [files, setFiles] = useState<FileWithPreview[]>([])
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null)
  const [isProcessing, setIsProcessing] = useState(false)
  const [currentBatch, setCurrentBatch] = useState<BatchJob | null>(null)
  const [pollingBatchId, setPollingBatchId] = useState<string | null>(null)
  const [activeTab, setActiveTab] = useState<'upload' | 'progress' | 'results'>('upload')
  const [pointsPerImage, setPointsPerImage] = useState(2) // Default to 2
  
  // Outdoor enhancement selections
  const [selectedSeason, setSelectedSeason] = useState<string | null>(null)
  const [selectedTimeOfDay, setSelectedTimeOfDay] = useState<string | null>(null)
  const [selectedEnhancements, setSelectedEnhancements] = useState<string[]>([])
  
  // Indoor enhancement selections
  const [selectedIndoorOptions, setSelectedIndoorOptions] = useState<string[]>(['virtual_staging'])
  
  // Essential features selections
  const [selectedEssentialFeatures, setSelectedEssentialFeatures] = useState<string[]>(
    ESSENTIAL_FEATURES.filter(f => f.active).map(f => f.id)
  )

  // Fetch pricing configuration on mount
  useEffect(() => {
    getFeatureCost('realestate').then(cost => {
      setPointsPerImage(cost)
    }).catch(err => {
      console.error('Failed to fetch pricing:', err)
      // Keep default of 2
    })
  }, [])

  // Calculate template for API based on selections
  const getSelectedTemplate = useCallback(() => {
    if (selectedCategory === 'outdoor') {
      // For outdoor, prioritize season over time of day
      return selectedSeason || selectedTimeOfDay || 'picture-essential'
    } else if (selectedCategory === 'indoor') {
      return 'indoor-enhancement'
    } else if (selectedCategory === 'essential') {
      return 'picture-essential'
    }
    return 'picture-essential'
  }, [selectedCategory, selectedSeason, selectedTimeOfDay])
  
  // Get combined selections for metadata
  const getCombinedSelections = useCallback((): CombinedSelections => {
    const selections: CombinedSelections = {
      category: selectedCategory
    }
    
    if (selectedCategory === 'outdoor') {
      selections.season = selectedSeason
      selections.timeOfDay = selectedTimeOfDay
      selections.enhancements = selectedEnhancements
    } else if (selectedCategory === 'indoor') {
      selections.indoorOptions = selectedIndoorOptions
    } else if (selectedCategory === 'essential') {
      selections.essentialFeatures = selectedEssentialFeatures
    }
    
    return selections
  }, [selectedCategory, selectedSeason, selectedTimeOfDay, selectedEnhancements, selectedIndoorOptions, selectedEssentialFeatures])

  // Cache completed images to IndexedDB for gallery
  const cacheCompletedImage = useCallback(async (file: FileWithPreview, jobId: string) => {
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
      const selectedTemplate = getSelectedTemplate()
      const combinedSelections = getCombinedSelections()
      const category = CATEGORIES.find(c => c.id === selectedCategory)
      
      const metadata: ImageMetadata = {
        key: `${user.id}_${jobId}_realestate_${selectedTemplate}`,
        jobId: jobId,
        styleCode: 'realestate',
        styleName: 'Real Estate Enhancement',
        templateCode: selectedTemplate || undefined,
        combinedSelections: combinedSelections,
        userId: user.id,
        timestamp: Date.now(),
        type: 'styled',
        url: file.resultUrl,
        size: blob.size,
        model: 'flux_dev', // or get from batch metadata
        prompt: category?.name || 'Real Estate Enhancement',
        cost: pointsPerImage
      }
      
      await storage.saveImage(metadata.key, blob, metadata)
      console.log('Cached real estate image to gallery:', metadata.key)
    } catch (error) {
      console.error('Failed to cache image:', error)
    }
  }, [user, selectedCategory, pointsPerImage, getSelectedTemplate, getCombinedSelections])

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
  }, [pollingBatchId, cacheCompletedImage])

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

  const handleCategorySelect = (categoryId: string) => {
    setSelectedCategory(categoryId)
    // Reset selections when switching categories
    if (categoryId === 'outdoor') {
      setSelectedSeason(null)
      setSelectedTimeOfDay(null)
      setSelectedEnhancements([])
    } else if (categoryId === 'indoor') {
      setSelectedIndoorOptions(['virtual_staging'])
    } else if (categoryId === 'essential') {
      setSelectedEssentialFeatures(ESSENTIAL_FEATURES.filter(f => f.active).map(f => f.id))
    }
  }
  
  const toggleEnhancement = (enhancementId: string) => {
    setSelectedEnhancements(prev => 
      prev.includes(enhancementId) 
        ? prev.filter(id => id !== enhancementId)
        : [...prev, enhancementId]
    )
  }
  
  const toggleIndoorOption = (optionId: string) => {
    setSelectedIndoorOptions(prev => 
      prev.includes(optionId) 
        ? prev.filter(id => id !== optionId)
        : [...prev, optionId]
    )
  }
  
  const toggleEssentialFeature = (featureId: string) => {
    setSelectedEssentialFeatures(prev => 
      prev.includes(featureId) 
        ? prev.filter(id => id !== featureId)
        : [...prev, featureId]
    )
  }



  const processBatch = async () => {
    if (!user) {
      toast.error('Please sign in to process images')
      router.push('/login')
      return
    }

    if (!selectedCategory) {
      toast.error('Please select an enhancement category to continue')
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
      const template = getSelectedTemplate()
      formData.append('template', template)
      
      // Append combined selections as features
      const combinedSelections = getCombinedSelections()
      if (Object.keys(combinedSelections).length > 1) { // More than just category
        formData.append('features', JSON.stringify(combinedSelections))
      }

      // 🔍 LOG API CALL DETAILS
      console.group('🏡 Real Estate API Call Details')
      console.log('📁 Files:', files.length, 'images')
      console.log('🎯 Selected Template:', template)
      console.log('🎨 Combined Selections:', combinedSelections)
      console.log('💰 Points per Image:', pointsPerImage)
      console.log('💸 Total Cost:', files.length * pointsPerImage, 'points')
      
      // Log the features JSON that will be sent
      if (Object.keys(combinedSelections).length > 1) {
        console.log('📝 Features JSON:', JSON.stringify(combinedSelections, null, 2))
      }
      console.groupEnd()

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
        {!selectedCategory ? (
          /* Template Selection */
          <div className="space-y-6">
            <div className="text-center mb-8">
              <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">Choose Your Enhancement Category</h2>
              <p className="text-gray-600 dark:text-gray-400">Select and customize the type of enhancements for your property photos</p>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {CATEGORIES.map((category, index) => {
                const IconComponent = category.icon
                return (
                  <motion.div
                    key={category.id}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.1 * index, duration: 0.3 }}
                  >
                    <Card
                      className="relative overflow-hidden cursor-pointer transition-all duration-300 hover:scale-105 hover:shadow-xl group"
                      onClick={() => handleCategorySelect(category.id)}
                    >
                      <CardContent className="p-0">
                        {/* Category Header */}
                        <div className={`bg-gradient-to-r ${category.gradient} p-6 text-white`}>
                          <div className="flex items-center justify-between mb-4">
                            <IconComponent className="w-12 h-12" />
                            <span className="flex items-center text-sm font-medium bg-white/20 backdrop-blur-sm px-2.5 py-1 rounded-full">
                              <PointsIcon className="mr-1 w-3.5 h-3.5" />
                              {pointsPerImage} per image
                            </span>
                          </div>
                          <h3 className="text-xl font-bold mb-2">{category.name}</h3>
                          <p className="text-white/90 text-sm">{category.description}</p>
                        </div>
                        
                        {/* Category Preview */}
                        <div className="p-6">
                          {category.id === 'outdoor' && (
                            <div>
                              <h4 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-3">Customizable Options:</h4>
                              <ul className="space-y-2">
                                <li className="flex items-center">
                                  <Flower className="w-4 h-4 text-pink-500 mr-2" />
                                  <span className="text-sm">Seasonal enhancements (Spring, Summer, Fall, Winter)</span>
                                </li>
                                <li className="flex items-center">
                                  <Sunrise className="w-4 h-4 text-amber-500 mr-2" />
                                  <span className="text-sm">Time of day (Morning, Evening, Daylight)</span>
                                </li>
                                <li className="flex items-center">
                                  <Sprout className="w-4 h-4 text-green-500 mr-2" />
                                  <span className="text-sm">Lawn and sky enhancements</span>
                                </li>
                              </ul>
                            </div>
                          )}
                          {category.id === 'indoor' && (
                            <div>
                              <h4 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-3">Enhancement Options:</h4>
                              <ul className="space-y-2">
                                <li className="flex items-center">
                                  <Sofa className="w-4 h-4 text-purple-500 mr-2" />
                                  <span className="text-sm">Virtual staging with modern furniture</span>
                                </li>
                                <li className="flex items-center">
                                  <Sun className="w-4 h-4 text-yellow-500 mr-2" />
                                  <span className="text-sm">Lighting enhancement (coming soon)</span>
                                </li>
                                <li className="flex items-center">
                                  <Sparkles className="w-4 h-4 text-blue-500 mr-2" />
                                  <span className="text-sm">Declutter and clean-up (coming soon)</span>
                                </li>
                              </ul>
                            </div>
                          )}
                          {category.id === 'essential' && (
                            <div>
                              <h4 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-3">Professional Corrections:</h4>
                              <ul className="space-y-2">
                                <li className="flex items-center">
                                  <CheckCircle className="w-4 h-4 text-green-500 mr-2" />
                                  <span className="text-sm">HDR exposure blending</span>
                                </li>
                                <li className="flex items-center">
                                  <CheckCircle className="w-4 h-4 text-green-500 mr-2" />
                                  <span className="text-sm">Color correction and white balance</span>
                                </li>
                                <li className="flex items-center">
                                  <CheckCircle className="w-4 h-4 text-green-500 mr-2" />
                                  <span className="text-sm">Perspective correction and sharpening</span>
                                </li>
                              </ul>
                            </div>
                          )}
                          
                          {/* Select Button */}
                          <Button className="w-full mt-6 group-hover:shadow-lg transition-shadow">
                            <Sparkles className="w-4 h-4 mr-2" />
                            Customize & Select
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
            {/* Selected Category Header & Options */}
            <Card className="border-2 border-purple-200 dark:border-purple-800 bg-purple-50 dark:bg-purple-900/20">
              <CardHeader className="pb-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    {(() => {
                      const category = CATEGORIES.find(c => c.id === selectedCategory)
                      const IconComponent = category?.icon || ImageIcon
                      return (
                        <>
                          <div className={`p-2 rounded-lg bg-gradient-to-r ${category?.gradient}`}>
                            <IconComponent className="w-6 h-6 text-white" />
                          </div>
                          <div>
                            <h3 className="font-semibold text-lg">{category?.name}</h3>
                            <p className="text-sm text-gray-600 dark:text-gray-400">{category?.description}</p>
                          </div>
                        </>
                      )
                    })()}
                  </div>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setSelectedCategory(null)}
                  >
                    Change Category
                  </Button>
                </div>
              </CardHeader>
              
              {/* Category-specific options */}
              <CardContent className="pt-0">
                <AnimatePresence mode="wait">
                  {selectedCategory === 'outdoor' && (
                    <motion.div
                      key="outdoor"
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      exit={{ opacity: 0, y: -20 }}
                      className="space-y-6"
                    >
                      {/* Season Selection */}
                      <div>
                        <h4 className="text-sm font-semibold mb-3 text-gray-700 dark:text-gray-300">Season Enhancement</h4>
                        <div className="flex flex-wrap gap-2">
                          {OUTDOOR_OPTIONS.seasons.map((season) => {
                            const IconComponent = season.icon
                            const isSelected = selectedSeason === season.id
                            return (
                              <Button
                                key={season.id || 'default'}
                                variant={isSelected ? 'default' : 'outline'}
                                size="sm"
                                onClick={() => setSelectedSeason(season.id)}
                                className={cn(
                                  "flex items-center gap-2",
                                  isSelected && "shadow-md"
                                )}
                              >
                                <IconComponent className={cn("w-4 h-4", season.color)} />
                                {season.name}
                              </Button>
                            )
                          })}
                        </div>
                      </div>
                      
                      {/* Time of Day Selection */}
                      <div>
                        <h4 className="text-sm font-semibold mb-3 text-gray-700 dark:text-gray-300">Time of Day</h4>
                        <div className="flex flex-wrap gap-2">
                          {OUTDOOR_OPTIONS.timeOfDay.map((timeOption) => {
                            const IconComponent = timeOption.icon
                            const isSelected = selectedTimeOfDay === timeOption.id
                            return (
                              <Button
                                key={timeOption.id || 'daylight'}
                                variant={isSelected ? 'default' : 'outline'}
                                size="sm"
                                onClick={() => setSelectedTimeOfDay(timeOption.id)}
                                className={cn(
                                  "flex items-center gap-2",
                                  isSelected && "shadow-md"
                                )}
                              >
                                <IconComponent className={cn("w-4 h-4", timeOption.color)} />
                                {timeOption.name}
                              </Button>
                            )
                          })}
                        </div>
                      </div>
                      
                      {/* Additional Enhancements */}
                      <div>
                        <h4 className="text-sm font-semibold mb-3 text-gray-700 dark:text-gray-300">Additional Enhancements</h4>
                        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                          {OUTDOOR_OPTIONS.enhancements.map((enhancement) => {
                            const IconComponent = enhancement.icon
                            const isSelected = selectedEnhancements.includes(enhancement.id)
                            return (
                              <Card
                                key={enhancement.id}
                                className={cn(
                                  "cursor-pointer transition-all border-2",
                                  isSelected 
                                    ? "border-blue-500 bg-blue-50 dark:bg-blue-900/20" 
                                    : "border-gray-200 hover:border-gray-300 dark:border-gray-700"
                                )}
                                onClick={() => toggleEnhancement(enhancement.id)}
                              >
                                <CardContent className="p-4 text-center">
                                  <IconComponent className={cn(
                                    "w-8 h-8 mx-auto mb-2",
                                    isSelected ? "text-blue-600" : "text-gray-500"
                                  )} />
                                  <h5 className="font-medium text-sm mb-1">{enhancement.name}</h5>
                                  <p className="text-xs text-gray-600 dark:text-gray-400">{enhancement.description}</p>
                                  {isSelected && (
                                    <CheckCircle className="w-5 h-5 text-blue-600 mx-auto mt-2" />
                                  )}
                                </CardContent>
                              </Card>
                            )
                          })}
                        </div>
                      </div>
                    </motion.div>
                  )}
                  
                  {selectedCategory === 'indoor' && (
                    <motion.div
                      key="indoor"
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      exit={{ opacity: 0, y: -20 }}
                      className="space-y-4"
                    >
                      <h4 className="text-sm font-semibold text-gray-700 dark:text-gray-300">Enhancement Options</h4>
                      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                        {INDOOR_OPTIONS.staging.map((option) => {
                          const IconComponent = option.icon
                          const isSelected = selectedIndoorOptions.includes(option.id)
                          return (
                            <Card
                              key={option.id}
                              className={cn(
                                "transition-all border-2",
                                !option.active 
                                  ? "opacity-50 cursor-not-allowed border-gray-200" 
                                  : isSelected 
                                    ? "cursor-pointer border-purple-500 bg-purple-50 dark:bg-purple-900/20" 
                                    : "cursor-pointer border-gray-200 hover:border-gray-300 dark:border-gray-700"
                              )}
                              onClick={() => option.active && toggleIndoorOption(option.id)}
                            >
                              <CardContent className="p-4 text-center">
                                <IconComponent className={cn(
                                  "w-8 h-8 mx-auto mb-2",
                                  !option.active 
                                    ? "text-gray-400" 
                                    : isSelected 
                                      ? "text-purple-600" 
                                      : "text-gray-500"
                                )} />
                                <h5 className="font-medium text-sm mb-1">{option.name}</h5>
                                <p className="text-xs text-gray-600 dark:text-gray-400">{option.description}</p>
                                {option.active && isSelected && (
                                  <CheckCircle className="w-5 h-5 text-purple-600 mx-auto mt-2" />
                                )}
                                {!option.active && (
                                  <Badge variant="secondary" className="mt-2 text-xs">Coming Soon</Badge>
                                )}
                              </CardContent>
                            </Card>
                          )
                        })}
                      </div>
                    </motion.div>
                  )}
                  
                  {selectedCategory === 'essential' && (
                    <motion.div
                      key="essential"
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      exit={{ opacity: 0, y: -20 }}
                      className="space-y-4"
                    >
                      <h4 className="text-sm font-semibold text-gray-700 dark:text-gray-300">Professional Features</h4>
                      <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
                        {ESSENTIAL_FEATURES.map((feature) => {
                          const IconComponent = feature.icon
                          const isSelected = selectedEssentialFeatures.includes(feature.id)
                          return (
                            <Card
                              key={feature.id}
                              className={cn(
                                "cursor-pointer transition-all border-2",
                                isSelected 
                                  ? "border-blue-500 bg-blue-50 dark:bg-blue-900/20" 
                                  : "border-gray-200 hover:border-gray-300 dark:border-gray-700"
                              )}
                              onClick={() => toggleEssentialFeature(feature.id)}
                            >
                              <CardContent className="p-3 text-center">
                                <IconComponent className={cn(
                                  "w-6 h-6 mx-auto mb-1",
                                  isSelected ? "text-blue-600" : "text-gray-500"
                                )} />
                                <h5 className="font-medium text-xs">{feature.label}</h5>
                                {isSelected && (
                                  <CheckCircle className="w-4 h-4 text-blue-600 mx-auto mt-1" />
                                )}
                              </CardContent>
                            </Card>
                          )
                        })}
                      </div>
                      <p className="text-xs text-gray-600 dark:text-gray-400 text-center">
                        All features are automatically applied for professional MLS-ready results
                      </p>
                    </motion.div>
                  )}
                </AnimatePresence>
              </CardContent>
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
                      {currentBatch ? `Enhancing ${currentBatch.totalJobs} images with ${selectedCategory ? CATEGORIES.find(c => c.id === selectedCategory)?.name : 'selected category'}` : 'No active processing'}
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
                              <p className="font-medium">Processing with: {selectedCategory ? CATEGORIES.find(c => c.id === selectedCategory)?.name : 'Category'}</p>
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