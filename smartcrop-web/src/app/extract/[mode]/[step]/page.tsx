'use client'

import { use, useState, useEffect, useRef, useCallback } from 'react'
import { useRouter } from 'next/navigation'
import { motion } from 'framer-motion'
import Image from 'next/image'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import { apiClient, type ExtractionJob } from '@/lib/api'
import { useAuth } from '@/contexts/AuthContext'
import { AuthenticatedImage } from '@/components/AuthenticatedImage'
import { SmartyCropLogo } from '@/components/shared/SmartyCropLogo'
import { ConfirmationDialog } from '@/components/ui/confirmation-dialog'
import { toast } from '@/lib/toast'
import { 
  ArrowLeft, Download, Grid3X3, 
  Palette, CheckCircle, XCircle, RefreshCw, Loader2,
  Upload, FileImage, Info, RotateCcw, Trash2, Check, Save,
  Grid2X2, LayoutGrid, Package, Sparkles
} from 'lucide-react'
import { PointsIcon } from '@/components/ui/points-icon'

interface StepPageProps {
  params: Promise<{
    mode: string
    step: string
  }>
}

interface JobData {
  jobId?: string
  mode: string
  uploadedFile?: File
  uploadedFileName?: string
  previewUrl?: string
  gridConfig?: {
    rows: number
    cols: number
    customGridLines?: {
      horizontal: Array<{id: string, position: number}>
      vertical: Array<{id: string, position: number}>
    }
  }
  results?: {
    extracted_icons?: string[]
    icons?: Array<string | { 
      download_url?: string
      downloadUrls?: { png?: string, svg?: string }
      name?: string
      position?: { row: number, col: number }
    }>
    removed_background?: string
    result_url?: string
    final_image_url?: string
    background_applied?: boolean
    export_urls?: { png?: string, svg?: string, zip?: string }
    grid_info?: { rows: number, cols: number }
    job_id?: string
  }
}

// Store job data in session storage
const JOB_DATA_KEY = 'smartcrop_job_data'

const getJobData = (): JobData | null => {
  if (typeof window === 'undefined') return null
  const data = sessionStorage.getItem(JOB_DATA_KEY)
  if (!data) return null
  
  const parsed = JSON.parse(data)
  
  // Try to get the uploaded file from the global variable (for icon mode)
  if ((window as unknown as Record<string, unknown>).__uploadedFile && parsed.uploadedFileName === ((window as unknown as Record<string, unknown>).__uploadedFile as File).name) {
    parsed.uploadedFile = (window as unknown as Record<string, unknown>).__uploadedFile as File
  }
  
  return parsed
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
  const [showRateLimitDialog, setShowRateLimitDialog] = useState(false)
  const [pollStatus, setPollStatus] = useState<{
    status: string
    progress?: number
    message?: string
  } | null>(null)
  type BackgroundType = 'transparent' | 'color' | 'gradient' | 'pattern' | 'image'
  const [backgroundType, setBackgroundType] = useState<BackgroundType>('transparent')
  const [backgroundColor, setBackgroundColor] = useState('#FFFFFF')
  const [gradientConfig, setGradientConfig] = useState({
    start: '#FF6B6B',
    end: '#4ECDC4',
    direction: 'vertical' as 'vertical' | 'horizontal' | 'diagonal'
  })
  const [patternConfig, setPatternConfig] = useState({
    type: 'stripes' as 'stripes' | 'dots' | 'grid',
    color: '#E0E0E0',
    size: 20
  })
  const [backgroundImage, setBackgroundImage] = useState<File | null>(null)
  const [backgroundImageUrl, setBackgroundImageUrl] = useState<string>('')
  const [isLoadingPreview, setIsLoadingPreview] = useState(false)
  
  // Grid configuration states
  const [gridRows, setGridRows] = useState(3)
  const [gridCols, setGridCols] = useState(3)
  const [showGuides, setShowGuides] = useState(false)
  const [gridLines, setGridLines] = useState<{horizontal: Array<{id: string, position: number}>, vertical: Array<{id: string, position: number}>}>({ horizontal: [], vertical: [] })
  const [isDragging, setIsDragging] = useState<string | null>(null)
  const [imageSize, setImageSize] = useState({ width: 0, height: 0 })
  const [settingsSaved, setSettingsSaved] = useState(false)
  const imageRef = useRef<HTMLImageElement>(null)
  const containerRef = useRef<HTMLDivElement>(null)
  
  // State for results page - icon selection
  const [selectedIcons, setSelectedIcons] = useState<Set<number>>(new Set())

  // Enhanced download function with authentication
  const handleDownload = async (url: string, filename: string) => {
    if (process.env.NODE_ENV === 'development') {
      console.log('Starting download:', { url, filename })
    }
    try {
      // For data URLs, convert directly
      if (url.startsWith('data:')) {
        const link = document.createElement('a')
        link.href = url
        link.download = filename
        document.body.appendChild(link)
        link.click()
        document.body.removeChild(link)
        if (process.env.NODE_ENV === 'development') {
          console.log('Downloaded data URL for:', filename)
        }
        return
      }
      
      // For HTTP URLs, fetch the blob with authentication
      const token = localStorage.getItem('access_token')
      const headers: Record<string, string> = {}
      if (token) {
        headers['Authorization'] = `Bearer ${token}`
      }
      
      const response = await fetch(url, { headers })
      if (process.env.NODE_ENV === 'development') {
        console.log('Fetch response:', response.status, response.statusText)
      }
      if (!response.ok) throw new Error(`Download failed: ${response.status} ${response.statusText}`)
      
      const blob = await response.blob()
      if (process.env.NODE_ENV === 'development') {
        console.log('Blob created:', blob.size, blob.type)
      }
      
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
      if (process.env.NODE_ENV === 'development') {
        console.log('Download triggered for:', filename)
      }
    } catch (error) {
      if (process.env.NODE_ENV === 'development') {
        console.error('Download error:', error)
      }
      alert(`Download failed: ${error instanceof Error ? error.message : 'Unknown error'}`)
    }
  }

  // Load job data on mount
  useEffect(() => {
    const data = getJobData()
    if (process.env.NODE_ENV === 'development') {
      console.log('Loading job data for step:', step, 'Data:', data)
    }
    
    if (!data && step !== 'upload') {
      // If no job data and not on upload step, redirect to upload
      router.push(`/extract?mode=${mode}`)
    } else {
      setLocalJobData(data)
      
      // If we're on the background step and don't have results yet, try to fetch them
      if (step === 'background' && data && !data.results && data.jobId) {
        if (process.env.NODE_ENV === 'development') {
          console.log('Background step without results, fetching...')
        }
        setIsLoadingPreview(true)
        apiClient.getExtractionResults(data.jobId)
          .then(results => {
            if (process.env.NODE_ENV === 'development') {
              console.log('Fetched results:', results)
            }
            // Keep all the data from the API for the results page
            const mappedResults = {
              extracted_icons: results.extracted_icons,
              icons: results.icons,
              removed_background: results.removed_background,
              result_url: results.result_url,
              export_urls: results.export_urls,
              grid_info: (results as { grid_info?: { rows: number; cols: number } }).grid_info,
              job_id: (results as { job_id?: string }).job_id
            }
            const updatedData = { ...data, results: mappedResults }
            setJobData(updatedData)
            setLocalJobData(updatedData)
          })
          .catch(err => {
            if (process.env.NODE_ENV === 'development') {
              console.error('Failed to fetch results:', err)
            }
          })
          .finally(() => {
            setIsLoadingPreview(false)
          })
      }
    }
  }, [mode, step, router])

  // Submit extraction job when entering processing step
  useEffect(() => {
    if (step === 'processing' && jobData && !jobData.jobId && jobData.uploadedFile) {
      const submitJob = async () => {
        try {
          setIsLoading(true)
          setError('')
          
          if (!jobData.uploadedFile) {
            throw new Error('No file to upload')
          }
          
          const formData = new FormData()
          formData.append('file', jobData.uploadedFile)
          // Map frontend mode to backend mode
          const backendMode = mode === 'portrait' ? 'portrait_removal' : 
                             mode === 'object' ? 'object_segmentation' :
                             mode === 'icon' ? 'icon' : mode
          
          // Validate backend mode
          const validModes = ['portrait_removal', 'object_segmentation', 'icon']
          if (!validModes.includes(backendMode)) {
            if (process.env.NODE_ENV === 'development') {
              console.error('Invalid backend mode:', backendMode, 'for frontend mode:', mode)
            }
            throw new Error(`Invalid extraction mode: ${mode}`)
          }
          
          formData.append('mode', backendMode)
          
          // Add grid configuration for icon mode
          if (mode === 'icon' && jobData.gridConfig) {
            formData.append('grid_rows', jobData.gridConfig.rows.toString())
            formData.append('grid_cols', jobData.gridConfig.cols.toString())
            
            // Include custom grid lines if they exist
            if (jobData.gridConfig.customGridLines) {
              formData.append('custom_grid_lines', JSON.stringify(jobData.gridConfig.customGridLines))
            }
          }
          
          formData.append('export_formats', 'png,svg')
          
          if (process.env.NODE_ENV === 'development') {
            console.log('Submitting extraction job with config:', jobData.gridConfig)
          }
          const response = await apiClient.createExtraction(formData)
          if (process.env.NODE_ENV === 'development') {
            console.log('Job created:', response)
          }
          
          // Update job data with the job ID
          const updatedData = {
            ...jobData,
            jobId: response.job_id
          }
          setJobData(updatedData)
          setLocalJobData(updatedData)
        } catch (err) {
          if (process.env.NODE_ENV === 'development') {
            console.error('Failed to submit extraction job:', err)
            console.error('Error details:', {
              error: err,
              message: err instanceof Error ? err.message : 'Unknown error',
              stack: err instanceof Error ? err.stack : undefined,
              jobData,
              mode
            })
          }
          
          // Handle rate limit errors specially
          if (err instanceof Error && 'isRateLimit' in err && (err as Error & { isRateLimit: boolean }).isRateLimit) {
            const message = 'Anonymous users have rate limits. Please wait a while to try, or sign up for unlimited extractions.'
            
            setError(message)
            toast.warning(message, 4000)
            
            // Show confirmation dialog after a brief delay
            setTimeout(() => {
              setShowRateLimitDialog(true)
            }, 1500)
          } else {
            setError(err instanceof Error ? err.message : 'Failed to submit extraction')
            // Show error toast for other errors
            toast.error(err instanceof Error ? err.message : 'Failed to submit extraction')
          }
        } finally {
          setIsLoading(false)
        }
      }
      
      submitJob()
    }
  }, [step, jobData, mode])

  // Polling for processing status
  useEffect(() => {
    if (step === 'processing' && jobData?.jobId) {
      let pollInterval: NodeJS.Timeout | null = null
      let pollCount = 0
      let isCleanedUp = false
      const maxPolls = 60 // Maximum 2 minutes of polling
      
      const stopPolling = () => {
        if (pollInterval && !isCleanedUp) {
          clearInterval(pollInterval)
          pollInterval = null
          isCleanedUp = true
          if (process.env.NODE_ENV === 'development') {
            console.log('Stopped polling')
          }
        }
      }
      
      const checkStatus = async () => {
        // Don't continue if already cleaned up
        if (isCleanedUp) return
        
        try {
          pollCount++
          if (process.env.NODE_ENV === 'development') {
            console.log(`Polling status (attempt ${pollCount}/${maxPolls}) for job:`, jobData.jobId)
          }
          
          if (!jobData.jobId) {
            throw new Error('No job ID available')
          }
          
          const status = await apiClient.getExtractionStatus(jobData.jobId)
          if (process.env.NODE_ENV === 'development') {
            console.log('Status response:', status)
          }
          
          // Handle both snake_case and camelCase from API
          const normalizedStatus = {
            status: status.status,
            progress: status.progress,
            message: status.message,
            jobId: status.jobId || (status as ExtractionJob & { job_id?: string }).job_id || jobData.jobId
          }
          
          if (process.env.NODE_ENV === 'development') {
            console.log('Normalized status:', normalizedStatus)
          }
          setPollStatus(normalizedStatus)
          
          // Check for completed status (handle different cases)
          const statusLower = normalizedStatus.status?.toLowerCase() || ''
          const isCompleted = statusLower === 'completed' || 
                            statusLower === 'complete' ||
                            statusLower === 'success'
          
          if (isCompleted) {
            if (process.env.NODE_ENV === 'development') {
              console.log('Job completed! Getting results...')
            }
            stopPolling()
            
            // Small delay to ensure results are ready
            setTimeout(async () => {
              try {
                if (!jobData.jobId) {
                  console.error('Job ID is missing')
                  return
                }
                const results = await apiClient.getExtractionResults(jobData.jobId)
                if (process.env.NODE_ENV === 'development') {
                  console.log('Results:', results)
                }
                
                // Map the API response to our expected format
                // Keep all the data from the API for the results page
                const mappedResults = {
                  extracted_icons: results.extracted_icons,
                  icons: results.icons,
                  removed_background: results.removed_background,
                  result_url: results.result_url,
                  export_urls: results.export_urls,
                  grid_info: results.grid_info,
                  job_id: results.job_id
                }
                
                const updatedData = { ...jobData, results: mappedResults }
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
              } catch (err) {
                if (process.env.NODE_ENV === 'development') {
                  console.error('Failed to get results:', err)
                }
                setError('Failed to get processing results. Please try again.')
              }
            }, 500)
          } else if (statusLower === 'failed' || statusLower === 'error') {
            if (process.env.NODE_ENV === 'development') {
              console.error('Job failed:', normalizedStatus.message)
            }
            stopPolling()
            setError(normalizedStatus.message || 'Processing failed. Please try again.')
          } else if (pollCount >= maxPolls) {
            if (process.env.NODE_ENV === 'development') {
              console.error('Polling timeout reached')
            }
            stopPolling()
            setError('Processing is taking longer than expected. Please refresh the page.')
          } else {
            // Log the status for debugging
            if (process.env.NODE_ENV === 'development') {
              console.log(`Job still processing. Status: "${normalizedStatus.status}", Progress: ${normalizedStatus.progress}`)
            }
          }
        } catch (err: unknown) {
          if (process.env.NODE_ENV === 'development') {
            console.error('Poll error:', err)
            console.error('Poll error details:', {
              error: err,
              message: err instanceof Error ? err.message : 'Unknown error',
              jobId: jobData.jobId,
              pollCount
            })
          }
          
          // Check for 404 error specifically
          const error = err as { status?: number; message?: string }
          if (error.status === 404 || (err instanceof Error && err.message.includes('404'))) {
            if (process.env.NODE_ENV === 'development') {
              console.error('Job not found (404), stopping polling')
            }
            stopPolling()
            setError('Job not found. It may have expired or been deleted.')
            return
          }
          
          // Stop polling after 3 consecutive errors
          if (pollCount >= 3) {
            stopPolling()
            setError(err instanceof Error ? err.message : 'Failed to check processing status')
          }
        }
      }
      
      // Initial check
      checkStatus()
      
      // Set up polling interval only if not already cleaned up
      if (!isCleanedUp) {
        pollInterval = setInterval(checkStatus, 2000)
      }
      
      return () => {
        stopPolling()
      }
    }
  }, [step, jobData?.jobId, mode, router, user, refreshUser]) // Remove pollStatus from deps to prevent re-runs

  // Preset grids configuration
  const PRESET_GRIDS = [
    { rows: 2, cols: 2, icon: Grid2X2, label: '2x2' },
    { rows: 3, cols: 3, icon: Grid3X3, label: '3x3' },
    { rows: 4, cols: 4, icon: LayoutGrid, label: '4x4' },
    { rows: 2, cols: 5, label: '2x5' },
    { rows: 5, cols: 2, label: '5x2' },
    { rows: 1, cols: 5, label: '1x5' },
    { rows: 5, cols: 1, label: '5x1' },
  ]

  // Get image-specific storage key
  const getImageKey = (url: string) => {
    const filename = url.split('/').pop()?.split('?')[0] || url
    return `iconExtractor_grid_${filename.replace(/[^a-zA-Z0-9]/g, '_')}`
  }

  // Load saved settings for this specific image
  const loadSavedSettings = useCallback(() => {
    if (!jobData?.previewUrl) return null
    try {
      const imageKey = getImageKey(jobData.previewUrl)
      const saved = localStorage.getItem(imageKey)
      if (saved) {
        const settings = JSON.parse(saved)
        return {
          gridConfig: settings.gridConfig || { rows: 3, cols: 3 },
          gridLines: settings.gridLines || { horizontal: [], vertical: [] },
          showGuides: settings.showGuides !== undefined ? settings.showGuides : false,
          lastUsed: settings.lastUsed
        }
      }
    } catch (error) {
      if (process.env.NODE_ENV === 'development') {
        console.warn('Failed to load saved grid settings:', error)
      }
    }
    return null
  }, [jobData?.previewUrl])

  // Save settings to localStorage
  const saveSettings = useCallback(() => {
    if (!jobData?.previewUrl) return
    try {
      const imageKey = getImageKey(jobData.previewUrl)
      const settings = {
        gridConfig: { rows: gridRows, cols: gridCols },
        gridLines,
        showGuides,
        lastUsed: new Date().toISOString(),
        imageUrl: jobData.previewUrl
      }
      localStorage.setItem(imageKey, JSON.stringify(settings))
      setSettingsSaved(true)
      setTimeout(() => setSettingsSaved(false), 2000)
    } catch (error) {
      if (process.env.NODE_ENV === 'development') {
        console.warn('Failed to save grid settings:', error)
      }
    }
  }, [gridRows, gridCols, gridLines, showGuides, jobData?.previewUrl])

  // Clear saved settings
  const clearSavedSettings = () => {
    if (!jobData?.previewUrl) return
    const imageKey = getImageKey(jobData.previewUrl)
    localStorage.removeItem(imageKey)
    setGridRows(3)
    setGridCols(3)
    generateGridLines(3, 3, false)
    setShowGuides(false)
    setSettingsSaved(false)
  }

  // Generate grid lines based on grid configuration
  const generateGridLines = useCallback((rows: number, cols: number, preserveCustomPositions = false) => {
    setGridLines(prevLines => {
      // If preserving custom positions and we have saved lines with matching count, keep them
      if (preserveCustomPositions && 
          prevLines.horizontal.length === rows - 1 && 
          prevLines.vertical.length === cols - 1) {
        return prevLines // Keep existing custom positions
      }
      
      const horizontal: typeof prevLines.horizontal = []
      const vertical: typeof prevLines.vertical = []
      
      // Generate horizontal lines (exclude top and bottom edges)
      for (let i = 1; i < rows; i++) {
        horizontal.push({
          id: `h-${i}`,
          position: (i / rows) * 100
        })
      }
      
      // Generate vertical lines (exclude left and right edges)
      for (let i = 1; i < cols; i++) {
        vertical.push({
          id: `v-${i}`,
          position: (i / cols) * 100
        })
      }
      
      return { horizontal, vertical }
    })
  }, [])

  // Handle preset selection
  const handlePresetSelect = (rows: number, cols: number) => {
    setGridRows(rows)
    setGridCols(cols)
    generateGridLines(rows, cols)
  }

  // Handle manual input
  const handleManualInput = (field: 'rows' | 'cols', value: string) => {
    const num = parseInt(value) || 1
    const clamped = Math.max(1, Math.min(20, num))
    if (field === 'rows') {
      setGridRows(clamped)
    } else {
      setGridCols(clamped)
    }
  }

  // Handle grid line dragging
  const handleMouseDown = (lineId: string) => {
    setIsDragging(lineId)
  }

  const handleMouseMove = useCallback((e: MouseEvent) => {
    if (!isDragging || !containerRef.current) return

    const rect = containerRef.current.getBoundingClientRect()
    const isHorizontal = isDragging.startsWith('h-')
    
    if (isHorizontal) {
      const relativeY = ((e.clientY - rect.top) / rect.height) * 100
      const clampedY = Math.max(5, Math.min(95, relativeY))
      
      setGridLines(prev => ({
        ...prev,
        horizontal: prev.horizontal.map(line =>
          line.id === isDragging ? { ...line, position: clampedY } : line
        )
      }))
    } else {
      const relativeX = ((e.clientX - rect.left) / rect.width) * 100
      const clampedX = Math.max(5, Math.min(95, relativeX))
      
      setGridLines(prev => ({
        ...prev,
        vertical: prev.vertical.map(line =>
          line.id === isDragging ? { ...line, position: clampedX } : line
        )
      }))
    }
  }, [isDragging])

  const handleMouseUp = useCallback(() => {
    setIsDragging(null)
  }, [])

  // Add mouse event listeners for dragging
  useEffect(() => {
    if (isDragging) {
      document.addEventListener('mousemove', handleMouseMove)
      document.addEventListener('mouseup', handleMouseUp)
      return () => {
        document.removeEventListener('mousemove', handleMouseMove)
        document.removeEventListener('mouseup', handleMouseUp)
      }
    }
  }, [isDragging, handleMouseMove, handleMouseUp])

  // Update grid lines when config changes
  useEffect(() => {
    generateGridLines(gridRows, gridCols, true)
  }, [gridRows, gridCols, generateGridLines])

  // Load saved settings on mount
  useEffect(() => {
    const savedSettings = loadSavedSettings()
    if (savedSettings) {
      setGridRows(savedSettings.gridConfig.rows)
      setGridCols(savedSettings.gridConfig.cols)
      setGridLines(savedSettings.gridLines)
      setShowGuides(savedSettings.showGuides)
    } else {
      // Initialize grid lines for default grid
      generateGridLines(3, 3)
    }
  }, [loadSavedSettings, generateGridLines])

  // Auto-save settings when they change
  useEffect(() => {
    const timeoutId = setTimeout(saveSettings, 500)
    return () => clearTimeout(timeoutId)
  }, [saveSettings])

  // Handle image load
  const handleImageLoad = () => {
    if (imageRef.current) {
      setImageSize({
        width: imageRef.current.naturalWidth,
        height: imageRef.current.naturalHeight
      })
    }
  }

  // Reset grid lines
  const handleReset = () => {
    generateGridLines(gridRows, gridCols)
  }

  // Grid configuration handler
  const handleGridConfig = async () => {
    if (process.env.NODE_ENV === 'development') {
      console.log('Process Icons button clicked', { jobData, gridRows, gridCols })
    }
    
    if (!jobData) {
      console.error('No job data available')
      toast.error('No image data available. Please upload an image first.')
      router.push(`/extract?mode=${mode}`)
      return
    }
    
    setIsLoading(true)
    setError('')
    
    try {
      // Store the grid configuration with custom grid lines
      const updatedData = {
        ...jobData,
        gridConfig: {
          rows: gridRows,
          cols: gridCols,
          customGridLines: gridLines
        }
      }
      setJobData(updatedData)
      setLocalJobData(updatedData)
      
      if (process.env.NODE_ENV === 'development') {
        console.log('Grid config saved, navigating to processing...')
      }
      
      // Navigate to processing
      router.push(`/extract/${mode}/processing`)
    } catch (err) {
      console.error('Error in handleGridConfig:', err)
      setError(err instanceof Error ? err.message : 'Failed to configure grid')
      toast.error(err instanceof Error ? err.message : 'Failed to configure grid')
    } finally {
      setIsLoading(false)
    }
  }

  // Apply background handler
  const handleApplyBackground = async () => {
    if (!jobData?.results) return
    
    setIsLoading(true)
    setError('')
    
    try {
      // Get the processed image URL
      let processedImageUrl = ''
      if (jobData.results.removed_background) {
        processedImageUrl = jobData.results.removed_background
      } else if (jobData.results.result_url) {
        processedImageUrl = jobData.results.result_url
      } else if (jobData.results.icons && jobData.results.icons.length > 0) {
        const firstIcon = jobData.results.icons[0]
        if (typeof firstIcon === 'object' && 'download_url' in firstIcon && firstIcon.download_url) {
          processedImageUrl = firstIcon.download_url
        }
      }
      
      if (!processedImageUrl) {
        setError('No processed image found')
        return
      }
      
      if (process.env.NODE_ENV === 'development') {
        console.log('Applying background to:', processedImageUrl)
      }
      
      // Import the background service
      const { BackgroundService } = await import('@/lib/backgroundService')
      
      if (backgroundType === 'image') {
        setError('Image backgrounds not yet implemented')
        return
      }
      
      const backgroundConfig = {
        type: backgroundType as 'transparent' | 'color' | 'gradient' | 'pattern',
        value: backgroundColor,
        gradientStart: gradientConfig.start,
        gradientEnd: gradientConfig.end,
        gradientDirection: gradientConfig.direction,
        patternType: patternConfig.type,
        patternColor: patternConfig.color,
        patternSize: patternConfig.size
      }
      
      // Apply background on client side
      if (process.env.NODE_ENV === 'development') {
        console.log('Applying background client-side with config:', backgroundConfig)
      }
      const finalImageUrl = await BackgroundService.applyBackgroundClient(processedImageUrl, backgroundConfig)
      if (process.env.NODE_ENV === 'development') {
        console.log('Background applied, blob URL:', finalImageUrl)
      }
      
      // Update job data with the new result
      const updatedJobData = {
        ...jobData,
        results: {
          ...jobData.results,
          final_image_url: finalImageUrl,
          background_applied: true,
          // Also update the main result URLs to use the new image
          removed_background: finalImageUrl,
          result_url: finalImageUrl
        }
      }
      
      // Save updated job data
      sessionStorage.setItem(JOB_DATA_KEY, JSON.stringify(updatedJobData))
      
      if (process.env.NODE_ENV === 'development') {
        console.log('Updated job data saved, navigating to results...')
      }
      
      // Navigate to results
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
        const savedSettings = loadSavedSettings()
        const hasSavedSettings = savedSettings?.lastUsed !== null
        
        return (
          <div className="max-w-7xl mx-auto">
            <div className="mb-6 flex items-center justify-between">
              <div className="flex items-center gap-4">
                <Button variant="outline" onClick={() => router.push(`/extract?mode=${mode}`)}>
                  <ArrowLeft className="h-4 w-4" />
                </Button>
                <div>
                  <h1 className="text-2xl font-bold">Configure Grid</h1>
                  <div className="flex items-center gap-2">
                    <p className="text-gray-600">
                      Adjust the grid to match your icon layout
                    </p>
                    
                    {hasSavedSettings && (
                      <div className="flex items-center gap-1 text-sm text-green-600 bg-green-50 px-2 py-1 rounded">
                        <Save className="h-3 w-3" />
                        Settings saved for this image
                      </div>
                    )}
                    
                    {settingsSaved && (
                      <div className="flex items-center gap-1 text-sm text-green-600 bg-green-50 px-2 py-1 rounded animate-pulse">
                        <Check className="h-3 w-3" />
                        Auto-saved
                      </div>
                    )}
                  </div>
                </div>
              </div>
              <Button 
                onClick={(e) => {
                  e.preventDefault()
                  e.stopPropagation()
                  handleGridConfig()
                }} 
                size="lg" 
                disabled={isLoading || !jobData || !jobData.previewUrl}
                className="bg-gradient-to-r from-indigo-600 to-purple-600 relative z-50 hover:shadow-lg transition-shadow cursor-pointer"
                type="button"
                style={{ pointerEvents: 'auto' }}
              >
                {isLoading ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    Processing...
                  </>
                ) : (
                  <>
                    <Sparkles className="mr-2 h-4 w-4" />
                    Process Icons
                    <span className="ml-2 flex items-center">
                      1<PointsIcon className="ml-1 w-4 h-4" />
                    </span>
                  </>
                )}
              </Button>
            </div>

            <div className="grid lg:grid-cols-[1fr_400px] gap-6">
              {/* Image Preview with Grid Overlay */}
              <Card className="overflow-hidden">
                <div className="p-0">
                  <div className="relative bg-gray-50 overflow-hidden">
                    <div 
                      ref={containerRef}
                      className="relative inline-block"
                      style={{ cursor: isDragging ? 'grabbing' : 'default' }}
                    >
                      {jobData?.previewUrl && (
                        // eslint-disable-next-line @next/next/no-img-element
                        <img
                          ref={imageRef}
                          src={jobData.previewUrl}
                          alt="Grid preview"
                          className="max-w-full h-auto"
                          onLoad={handleImageLoad}
                        />
                      )}
                      
                      {/* Grid Overlay */}
                      <div className="absolute inset-0">
                        {/* Background grid cells for visual feedback */}
                        {showGuides && (
                          <div className="absolute inset-0 grid pointer-events-none"
                            style={{
                              gridTemplateRows: `repeat(${gridRows}, 1fr)`,
                              gridTemplateColumns: `repeat(${gridCols}, 1fr)`
                            }}
                          >
                            {Array.from({ length: gridRows * gridCols }).map((_, i) => (
                              <div
                                key={i}
                                className="border border-indigo-400/50"
                              />
                            ))}
                          </div>
                        )}
                        
                        {/* Draggable Grid Lines */}
                        <div className="absolute inset-0">
                          {/* Horizontal lines */}
                          {gridLines.horizontal.map(line => (
                            <div
                              key={line.id}
                              className="grid-line grid-line-horizontal"
                              style={{ top: `${line.position}%` }}
                              onMouseDown={() => handleMouseDown(line.id)}
                            >
                              <div className="grid-handle" style={{ left: '50%' }} />
                            </div>
                          ))}
                          
                          {/* Vertical lines */}
                          {gridLines.vertical.map(line => (
                            <div
                              key={line.id}
                              className="grid-line grid-line-vertical"
                              style={{ left: `${line.position}%` }}
                              onMouseDown={() => handleMouseDown(line.id)}
                            >
                              <div className="grid-handle" style={{ top: '50%' }} />
                            </div>
                          ))}
                        </div>
                      </div>
                    </div>
                    
                    {/* Image info */}
                    {imageSize.width > 0 && (
                      <div className="absolute bottom-4 left-4 bg-white/90 backdrop-blur-sm rounded-md px-3 py-2 text-sm shadow-md">
                        {imageSize.width} × {imageSize.height}px
                      </div>
                    )}
                  </div>
                </div>
              </Card>

              {/* Configuration Panel */}
              <div className="space-y-6">
                {/* Preset Grids */}
                <Card>
                  <div className="p-6">
                    <h3 className="text-lg font-semibold mb-2">Preset Grid Sizes</h3>
                    <p className="text-sm text-gray-600 mb-4">
                      Choose from common grid layouts
                    </p>
                    <div className="grid grid-cols-3 gap-2">
                      {PRESET_GRIDS.map(preset => {
                        const Icon = preset.icon
                        return (
                          <Button
                            key={preset.label}
                            variant={
                              gridRows === preset.rows && 
                              gridCols === preset.cols 
                                ? "default" 
                                : "outline"
                            }
                            size="sm"
                            onClick={() => handlePresetSelect(preset.rows, preset.cols)}
                            className="flex items-center gap-1"
                          >
                            {Icon && <Icon className="h-4 w-4" />}
                            {preset.label}
                          </Button>
                        )
                      })}
                    </div>
                  </div>
                </Card>

                {/* Manual Input */}
                <Card>
                  <div className="p-6">
                    <h3 className="text-lg font-semibold mb-2">Manual Grid Size</h3>
                    <p className="text-sm text-gray-600 mb-4">
                      Specify exact grid dimensions
                    </p>
                    <div className="space-y-4">
                      <div className="grid grid-cols-2 gap-4">
                        <div className="space-y-2">
                          <label className="text-sm font-medium">Rows</label>
                          <input
                            type="number"
                            min="1"
                            max="20"
                            value={gridRows}
                            onChange={(e) => handleManualInput('rows', e.target.value)}
                            className="w-full px-3 py-2 border rounded-lg"
                          />
                        </div>
                        <div className="space-y-2">
                          <label className="text-sm font-medium">Columns</label>
                          <input
                            type="number"
                            min="1"
                            max="20"
                            value={gridCols}
                            onChange={(e) => handleManualInput('cols', e.target.value)}
                            className="w-full px-3 py-2 border rounded-lg"
                          />
                        </div>
                      </div>
                      
                      <div className="flex items-center justify-between pt-2">
                        <label className="flex items-center gap-2 cursor-pointer">
                          <input
                            type="checkbox"
                            checked={showGuides}
                            onChange={(e) => setShowGuides(e.target.checked)}
                            className="rounded border-gray-300"
                          />
                          <span className="text-sm">Show grid guides</span>
                        </label>
                        
                        <div className="flex gap-1">
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={handleReset}
                            className="gap-1"
                          >
                            <RotateCcw className="h-3 w-3" />
                            Reset
                          </Button>
                          
                          {hasSavedSettings && (
                            <Button
                              variant="outline"
                              size="sm"
                              onClick={clearSavedSettings}
                              className="gap-1 text-red-600 hover:text-red-700"
                            >
                              <Trash2 className="h-3 w-3" />
                              Clear Saved
                            </Button>
                          )}
                        </div>
                      </div>
                    </div>
                  </div>
                </Card>

                {/* Tips */}
                <Card className="bg-indigo-50/50">
                  <div className="p-6">
                    <h3 className="text-lg font-semibold mb-3 flex items-center gap-2">
                      <Info className="h-5 w-5 text-indigo-600" />
                      Tips
                    </h3>
                    <ul className="space-y-2 text-sm text-gray-700">
                      <li className="flex items-start gap-2">
                        <span className="text-indigo-600 mt-0.5">•</span>
                        Drag the grid lines to fine-tune their positions
                      </li>
                      <li className="flex items-start gap-2">
                        <span className="text-indigo-600 mt-0.5">•</span>
                        Settings are automatically saved for each image
                      </li>
                      <li className="flex items-start gap-2">
                        <span className="text-indigo-600 mt-0.5">•</span>
                        Use preset sizes for common icon grids
                      </li>
                      <li className="flex items-start gap-2">
                        <span className="text-indigo-600 mt-0.5">•</span>
                        Toggle grid guides for better visibility
                      </li>
                    </ul>
                  </div>
                </Card>
              </div>
            </div>
          </div>
        )
        
      case 'processing':
        const steps = mode === 'icon' 
          ? ['Upload', 'Configure Grid', 'Processing', 'Results']
          : ['Upload', 'Processing', 'Background', 'Results']
        const currentStepIndex = steps.indexOf('Processing')
        
        return (
          <>
            {/* Step Progress Indicator */}
            <div className="mb-8 max-w-4xl mx-auto">
              <div className="flex items-center justify-between">
                {steps.map((stepName, index) => (
                  <div key={stepName} className="flex items-center flex-1">
                    <div className="flex items-center relative">
                      <div className={`
                        w-10 h-10 rounded-full flex items-center justify-center
                        ${index < currentStepIndex ? 'bg-green-500 text-white' :
                          index === currentStepIndex ? 'bg-indigo-600 text-white animate-pulse' :
                          'bg-gray-200 text-gray-600'}
                      `}>
                        {index < currentStepIndex ? (
                          <CheckCircle className="h-5 w-5" />
                        ) : (
                          <span className="text-sm font-medium">{index + 1}</span>
                        )}
                      </div>
                      <span className={`
                        absolute -bottom-6 left-1/2 transform -translate-x-1/2 text-xs whitespace-nowrap
                        ${index === currentStepIndex ? 'text-indigo-600 font-medium' : 'text-gray-500'}
                      `}>
                        {stepName}
                      </span>
                    </div>
                    {index < steps.length - 1 && (
                      <div className={`
                        flex-1 h-0.5 mx-4
                        ${index < currentStepIndex ? 'bg-green-500' : 'bg-gray-200'}
                      `} />
                    )}
                  </div>
                ))}
              </div>
            </div>

            <Card className="p-8 max-w-2xl mx-auto mt-16">
              <div className="text-center mb-6">
                <motion.div
                  initial={{ scale: 0 }}
                  animate={{ scale: 1 }}
                  className="mb-4 inline-block"
                >
                  {error ? (
                    <XCircle className="h-16 w-16 text-red-500" />
                  ) : pollStatus?.status?.toLowerCase() === 'completed' ? (
                    <CheckCircle className="h-16 w-16 text-green-500" />
                  ) : (
                    <motion.div
                      animate={{ rotate: 360 }}
                      transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
                    >
                      <Loader2 className="h-16 w-16 text-indigo-600" />
                    </motion.div>
                  )}
                </motion.div>
                
                <h2 className="text-2xl font-bold mb-2">
                  {error ? 'Processing Failed' : 
                   pollStatus?.status?.toLowerCase() === 'completed' ? 'Processing Complete!' :
                   'Processing Your Image...'}
                </h2>
                
                <p className="text-gray-600">
                  {error ? error : 
                   pollStatus?.status?.toLowerCase() === 'completed' ? 
                   (mode === 'icon' ? 'All icons have been extracted and are ready for download.' : 'Your image has been processed successfully.') :
                   'Our AI is analyzing and extracting from your image'}
                </p>
              </div>

              {/* Processing checklist */}
              {!error && pollStatus?.status?.toLowerCase() !== 'completed' && (
                <div className="space-y-4 mb-6">
                  <div className="space-y-3">
                    {mode === 'icon' ? (
                      <>
                        <motion.div 
                          initial={{ opacity: 0, x: -20 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ delay: 0.1 }}
                          className="flex items-center gap-3"
                        >
                          <div className={`h-2 w-2 rounded-full transition-colors ${
                            (pollStatus?.progress ?? 0) > 0 ? 'bg-indigo-600' : 'bg-gray-300'
                          }`} />
                          <span className={`text-sm transition-colors ${
                            (pollStatus?.progress ?? 0) > 0 ? 'text-gray-900' : 'text-gray-500'
                          }`}>
                            Analyzing image structure
                          </span>
                          {(pollStatus?.progress ?? 0) > 0 && <Check className="h-4 w-4 text-green-500 ml-auto" />}
                        </motion.div>
                        
                        <motion.div 
                          initial={{ opacity: 0, x: -20 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ delay: 0.2 }}
                          className="flex items-center gap-3"
                        >
                          <div className={`h-2 w-2 rounded-full transition-colors ${
                            (pollStatus?.progress ?? 0) > 33 ? 'bg-indigo-600' : 'bg-gray-300'
                          }`} />
                          <span className={`text-sm transition-colors ${
                            (pollStatus?.progress ?? 0) > 33 ? 'text-gray-900' : 'text-gray-500'
                          }`}>
                            Applying grid configuration ({jobData?.gridConfig?.rows || 0}×{jobData?.gridConfig?.cols || 0})
                          </span>
                          {(pollStatus?.progress ?? 0) > 33 && <Check className="h-4 w-4 text-green-500 ml-auto" />}
                        </motion.div>
                        
                        <motion.div 
                          initial={{ opacity: 0, x: -20 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ delay: 0.3 }}
                          className="flex items-center gap-3"
                        >
                          <div className={`h-2 w-2 rounded-full transition-colors ${
                            (pollStatus?.progress ?? 0) > 66 ? 'bg-indigo-600' : 'bg-gray-300'
                          }`} />
                          <span className={`text-sm transition-colors ${
                            (pollStatus?.progress ?? 0) > 66 ? 'text-gray-900' : 'text-gray-500'
                          }`}>
                            Extracting individual icons
                          </span>
                          {(pollStatus?.progress ?? 0) > 66 && <Check className="h-4 w-4 text-green-500 ml-auto" />}
                        </motion.div>
                        
                        <motion.div 
                          initial={{ opacity: 0, x: -20 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ delay: 0.4 }}
                          className="flex items-center gap-3"
                        >
                          <div className={`h-2 w-2 rounded-full transition-colors ${
                            (pollStatus?.progress ?? 0) > 90 ? 'bg-indigo-600' : 'bg-gray-300'
                          }`} />
                          <span className={`text-sm transition-colors ${
                            (pollStatus?.progress ?? 0) > 90 ? 'text-gray-900' : 'text-gray-500'
                          }`}>
                            Preparing downloads
                          </span>
                          {(pollStatus?.progress ?? 0) > 90 && <Check className="h-4 w-4 text-green-500 ml-auto" />}
                        </motion.div>
                      </>
                    ) : (
                      <>
                        <motion.div 
                          initial={{ opacity: 0, x: -20 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ delay: 0.1 }}
                          className="flex items-center gap-3"
                        >
                          <div className={`h-2 w-2 rounded-full transition-colors ${
                            (pollStatus?.progress ?? 0) > 0 ? 'bg-indigo-600' : 'bg-gray-300'
                          }`} />
                          <span className={`text-sm transition-colors ${
                            (pollStatus?.progress ?? 0) > 0 ? 'text-gray-900' : 'text-gray-500'
                          }`}>
                            Loading AI model
                          </span>
                          {(pollStatus?.progress ?? 0) > 0 && <Check className="h-4 w-4 text-green-500 ml-auto" />}
                        </motion.div>
                        
                        <motion.div 
                          initial={{ opacity: 0, x: -20 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ delay: 0.2 }}
                          className="flex items-center gap-3"
                        >
                          <div className={`h-2 w-2 rounded-full transition-colors ${
                            (pollStatus?.progress ?? 0) > 33 ? 'bg-indigo-600' : 'bg-gray-300'
                          }`} />
                          <span className={`text-sm transition-colors ${
                            (pollStatus?.progress ?? 0) > 33 ? 'text-gray-900' : 'text-gray-500'
                          }`}>
                            Detecting {mode} boundaries
                          </span>
                          {(pollStatus?.progress ?? 0) > 33 && <Check className="h-4 w-4 text-green-500 ml-auto" />}
                        </motion.div>
                        
                        <motion.div 
                          initial={{ opacity: 0, x: -20 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ delay: 0.3 }}
                          className="flex items-center gap-3"
                        >
                          <div className={`h-2 w-2 rounded-full transition-colors ${
                            (pollStatus?.progress ?? 0) > 66 ? 'bg-indigo-600' : 'bg-gray-300'
                          }`} />
                          <span className={`text-sm transition-colors ${
                            (pollStatus?.progress ?? 0) > 66 ? 'text-gray-900' : 'text-gray-500'
                          }`}>
                            Removing background
                          </span>
                          {(pollStatus?.progress ?? 0) > 66 && <Check className="h-4 w-4 text-green-500 ml-auto" />}
                        </motion.div>
                        
                        <motion.div 
                          initial={{ opacity: 0, x: -20 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ delay: 0.4 }}
                          className="flex items-center gap-3"
                        >
                          <div className={`h-2 w-2 rounded-full transition-colors ${
                            (pollStatus?.progress ?? 0) > 90 ? 'bg-indigo-600' : 'bg-gray-300'
                          }`} />
                          <span className={`text-sm transition-colors ${
                            (pollStatus?.progress ?? 0) > 90 ? 'text-gray-900' : 'text-gray-500'
                          }`}>
                            Finalizing result
                          </span>
                          {(pollStatus?.progress ?? 0) > 90 && <Check className="h-4 w-4 text-green-500 ml-auto" />}
                        </motion.div>
                      </>
                    )}
                  </div>
                  
                  {/* Progress bar */}
                  {pollStatus?.progress !== undefined && pollStatus?.progress !== null && (
                    <div className="pt-4">
                      <div className="w-full bg-gray-200 rounded-full h-2">
                        <motion.div
                          initial={{ width: 0 }}
                          animate={{ width: `${pollStatus.progress}%` }}
                          className="h-full bg-gradient-to-r from-indigo-600 to-purple-600 rounded-full relative overflow-hidden"
                        >
                          <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/20 to-transparent animate-pulse" />
                        </motion.div>
                      </div>
                    </div>
                  )}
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
          </>
        )
        
      case 'background':
        const presetColors = [
          { name: 'White', value: '#FFFFFF' },
          { name: 'Blue', value: '#438EDB' },
          { name: 'Red', value: '#C41E3A' },
          { name: 'Gray', value: '#A8A8A8' }
        ]
        
        const presetGradients = [
          { name: 'Vertical', direction: 'vertical', start: '#FF6B6B', end: '#4ECDC4' },
          { name: 'Horizontal', direction: 'horizontal', start: '#667EEA', end: '#764BA2' },
          { name: 'Diagonal', direction: 'diagonal', start: '#F093FB', end: '#F5576C' }
        ]
        
        const renderBackgroundPreview = () => {
          let backgroundStyle: React.CSSProperties = {}
          
          switch (backgroundType) {
            case 'transparent':
              backgroundStyle = {
                backgroundImage: `repeating-conic-gradient(#f0f0f0 0% 25%, transparent 0% 50%) 50% / 20px 20px`
              }
              break
            case 'color':
              backgroundStyle = { backgroundColor }
              break
            case 'gradient':
              const angle = gradientConfig.direction === 'vertical' ? '180deg' : 
                           gradientConfig.direction === 'horizontal' ? '90deg' : '45deg'
              backgroundStyle = {
                backgroundImage: `linear-gradient(${angle}, ${gradientConfig.start}, ${gradientConfig.end})`
              }
              break
            case 'pattern':
              if (patternConfig.type === 'stripes') {
                backgroundStyle = {
                  backgroundImage: `repeating-linear-gradient(45deg, ${patternConfig.color}, ${patternConfig.color} ${patternConfig.size}px, transparent ${patternConfig.size}px, transparent ${patternConfig.size * 2}px)`
                }
              } else if (patternConfig.type === 'dots') {
                backgroundStyle = {
                  backgroundImage: `radial-gradient(circle, ${patternConfig.color} 20%, transparent 20%), radial-gradient(circle, ${patternConfig.color} 20%, transparent 20%)`,
                  backgroundSize: `${patternConfig.size}px ${patternConfig.size}px`,
                  backgroundPosition: `0 0, ${patternConfig.size/2}px ${patternConfig.size/2}px`
                }
              } else {
                backgroundStyle = {
                  backgroundImage: `linear-gradient(${patternConfig.color} 1px, transparent 1px), linear-gradient(90deg, ${patternConfig.color} 1px, transparent 1px)`,
                  backgroundSize: `${patternConfig.size}px ${patternConfig.size}px`
                }
              }
              break
            case 'image':
              if (backgroundImageUrl) {
                backgroundStyle = {
                  backgroundImage: `url(${backgroundImageUrl})`,
                  backgroundSize: 'cover',
                  backgroundPosition: 'center'
                }
              }
              break
          }
          
          return backgroundStyle
        }
        
        return (
          <Card className="p-8 max-w-6xl mx-auto">
            <h2 className="text-2xl font-bold mb-6 flex items-center gap-2">
              <Palette className="h-6 w-6 text-indigo-600" />
              Choose Background
            </h2>
            
            <div className="grid lg:grid-cols-[1fr_1.2fr] gap-8">
              {/* Preview Section */}
              <div>
                <h3 className="font-medium mb-4">Preview</h3>
                <div 
                  className="relative w-full h-96 rounded-lg overflow-hidden border-2 border-gray-200"
                  style={renderBackgroundPreview()}
                >
                  {(() => {
                    const imageUrl = jobData?.results?.removed_background || jobData?.results?.result_url
                    if (process.env.NODE_ENV === 'development') {
                      console.log('Attempting to display image URL:', imageUrl)
                      console.log('Full results object:', jobData?.results)
                    }
                    
                    if (imageUrl && imageUrl !== '') {
                      return (
                        <AuthenticatedImage
                          src={imageUrl}
                          alt="Background preview"
                          className="w-full h-full object-contain"
                          onLoad={() => {
                            if (process.env.NODE_ENV === 'development') {
                              console.log('Image loaded successfully:', imageUrl)
                            }
                          }}
                          onError={(error) => {
                            if (process.env.NODE_ENV === 'development') {
                              console.error('Failed to load authenticated image:', error)
                              console.error('Failed URL:', imageUrl)
                            }
                          }}
                        />
                      )
                    } else if (isLoadingPreview) {
                      return (
                        <div className="flex flex-col items-center justify-center h-full text-gray-400">
                          <Loader2 className="h-8 w-8 animate-spin mb-2" />
                          <p>Loading preview...</p>
                        </div>
                      )
                    } else {
                      return (
                        <div className="flex items-center justify-center h-full text-gray-400">
                          <p>No preview available</p>
                        </div>
                      )
                    }
                  })()}
                </div>
              </div>
              
              {/* Options Section */}
              <div className="space-y-6 w-full">
                <h3 className="font-medium">Background Options</h3>
                
                {/* Background Type Tabs */}
                <div className="w-full border-b">
                  <div className="flex gap-2">
                    {[
                      { value: 'transparent', label: 'Transparent', icon: <Grid3X3 className="h-4 w-4" /> },
                      { value: 'color', label: 'Color', icon: <Palette className="h-4 w-4" /> },
                      { value: 'gradient', label: 'Gradient', icon: <SmartyCropLogo size={16} /> },
                      { value: 'pattern', label: 'Pattern', icon: <Grid3X3 className="h-4 w-4" /> },
                      { value: 'image', label: 'Image', icon: <FileImage className="h-4 w-4" /> }
                    ].map((tab) => (
                      <button
                        key={tab.value}
                        onClick={() => setBackgroundType(tab.value as BackgroundType)}
                        className={`px-3 py-2 rounded-t-lg flex items-center gap-1.5 transition-colors flex-1 ${
                          backgroundType === tab.value
                            ? 'bg-indigo-50 text-indigo-600 border-b-2 border-indigo-600'
                            : 'text-gray-600 hover:text-gray-900'
                        }`}
                      >
                        {tab.icon}
                        <span className="hidden sm:inline">{tab.label}</span>
                      </button>
                    ))}
                  </div>
                </div>
                
                {/* Tab Content */}
                <div className="min-h-[200px]">
                  {backgroundType === 'transparent' && (
                    <p className="text-gray-600">The background will be transparent (PNG format)</p>
                  )}
                  
                  {backgroundType === 'color' && (
                    <div className="space-y-4">
                      <div>
                        <p className="text-sm text-gray-600 mb-3">Preset Colors</p>
                        <div className="flex gap-2">
                          {presetColors.map((color) => (
                            <button
                              key={color.value}
                              onClick={() => setBackgroundColor(color.value)}
                              className={`w-16 h-16 rounded-lg border-2 transition-all ${
                                backgroundColor === color.value
                                  ? 'border-indigo-600 scale-110'
                                  : 'border-gray-300 hover:border-gray-400'
                              }`}
                              style={{ backgroundColor: color.value }}
                              title={color.name}
                            />
                          ))}
                        </div>
                      </div>
                      
                      <div>
                        <p className="text-sm text-gray-600 mb-2">Custom Color</p>
                        <div className="flex gap-2">
                          <input
                            type="color"
                            value={backgroundColor}
                            onChange={(e) => setBackgroundColor(e.target.value)}
                            className="w-full h-12 rounded cursor-pointer"
                          />
                          <input
                            type="text"
                            value={backgroundColor}
                            onChange={(e) => setBackgroundColor(e.target.value)}
                            className="px-3 py-2 border rounded-lg w-32 font-mono"
                            placeholder="#FFFFFF"
                          />
                        </div>
                      </div>
                    </div>
                  )}
                  
                  {backgroundType === 'gradient' && (
                    <div className="space-y-4">
                      <div>
                        <p className="text-sm text-gray-600 mb-3">Preset Gradients</p>
                        <div className="grid grid-cols-3 gap-2">
                          {presetGradients.map((gradient) => (
                            <button
                              key={gradient.direction}
                              onClick={() => setGradientConfig({
                                direction: gradient.direction as 'vertical' | 'horizontal' | 'diagonal',
                                start: gradient.start,
                                end: gradient.end
                              })}
                              className={`h-20 rounded-lg border-2 transition-all ${
                                gradientConfig.direction === gradient.direction &&
                                gradientConfig.start === gradient.start
                                  ? 'border-indigo-600 scale-105'
                                  : 'border-gray-300 hover:border-gray-400'
                              }`}
                              style={{
                                background: `linear-gradient(${
                                  gradient.direction === 'vertical' ? '180deg' : 
                                  gradient.direction === 'horizontal' ? '90deg' : '45deg'
                                }, ${gradient.start}, ${gradient.end})`
                              }}
                              title={gradient.name}
                            />
                          ))}
                        </div>
                      </div>
                      
                      <div>
                        <p className="text-sm text-gray-600 mb-3">Custom Gradient</p>
                        <div className="space-y-3">
                          {/* Gradient Direction */}
                          <div>
                            <label className="text-xs font-medium text-gray-700 mb-1 block">Direction</label>
                            <div className="flex gap-2">
                              {[
                                { value: 'vertical', label: '↓' },
                                { value: 'horizontal', label: '→' },
                                { value: 'diagonal', label: '↘' }
                              ].map((dir) => (
                                <button
                                  key={dir.value}
                                  onClick={() => setGradientConfig({ ...gradientConfig, direction: dir.value as 'vertical' | 'horizontal' | 'diagonal' })}
                                  className={`px-4 py-2 rounded-lg border-2 font-bold text-lg transition-all ${
                                    gradientConfig.direction === dir.value
                                      ? 'border-indigo-600 bg-indigo-50 text-indigo-600'
                                      : 'border-gray-300 hover:border-gray-400'
                                  }`}
                                  title={dir.value}
                                >
                                  {dir.label}
                                </button>
                              ))}
                            </div>
                          </div>
                          
                          {/* Start Color */}
                          <div>
                            <label className="text-xs font-medium text-gray-700 mb-1 block">Start Color</label>
                            <div className="flex gap-2">
                              <input
                                type="color"
                                value={gradientConfig.start}
                                onChange={(e) => setGradientConfig({ ...gradientConfig, start: e.target.value })}
                                className="w-full h-10 rounded cursor-pointer"
                              />
                              <input
                                type="text"
                                value={gradientConfig.start}
                                onChange={(e) => setGradientConfig({ ...gradientConfig, start: e.target.value })}
                                className="px-3 py-2 border rounded-lg w-24 font-mono text-sm"
                                placeholder="#FF6B6B"
                              />
                            </div>
                          </div>
                          
                          {/* End Color */}
                          <div>
                            <label className="text-xs font-medium text-gray-700 mb-1 block">End Color</label>
                            <div className="flex gap-2">
                              <input
                                type="color"
                                value={gradientConfig.end}
                                onChange={(e) => setGradientConfig({ ...gradientConfig, end: e.target.value })}
                                className="w-full h-10 rounded cursor-pointer"
                              />
                              <input
                                type="text"
                                value={gradientConfig.end}
                                onChange={(e) => setGradientConfig({ ...gradientConfig, end: e.target.value })}
                                className="px-3 py-2 border rounded-lg w-24 font-mono text-sm"
                                placeholder="#4ECDC4"
                              />
                            </div>
                          </div>
                          
                          {/* Preview of custom gradient */}
                          <div className="mt-3">
                            <div 
                              className="w-full h-20 rounded-lg border-2 border-gray-300"
                              style={{
                                background: `linear-gradient(${
                                  gradientConfig.direction === 'vertical' ? '180deg' : 
                                  gradientConfig.direction === 'horizontal' ? '90deg' : '45deg'
                                }, ${gradientConfig.start}, ${gradientConfig.end})`
                              }}
                            />
                          </div>
                        </div>
                      </div>
                    </div>
                  )}
                  
                  {backgroundType === 'pattern' && (
                    <div className="space-y-4">
                      <div>
                        <p className="text-sm text-gray-600 mb-3">Pattern Type</p>
                        <div className="flex gap-2">
                          {['stripes', 'dots', 'grid'].map((pattern) => (
                            <button
                              key={pattern}
                              onClick={() => setPatternConfig({ ...patternConfig, type: pattern as 'stripes' | 'dots' | 'grid' })}
                              className={`px-4 py-2 rounded-lg border-2 capitalize transition-all ${
                                patternConfig.type === pattern
                                  ? 'border-indigo-600 bg-indigo-50 text-indigo-600'
                                  : 'border-gray-300 hover:border-gray-400'
                              }`}
                            >
                              {pattern}
                            </button>
                          ))}
                        </div>
                      </div>
                      
                      <div>
                        <label className="text-sm text-gray-600">Pattern Color</label>
                        <input
                          type="color"
                          value={patternConfig.color}
                          onChange={(e) => setPatternConfig({ ...patternConfig, color: e.target.value })}
                          className="w-full h-10 rounded cursor-pointer mt-1"
                        />
                      </div>
                    </div>
                  )}
                  
                  {backgroundType === 'image' && (
                    <div className="space-y-4">
                      {!backgroundImageUrl ? (
                        <div>
                          <input
                            type="file"
                            accept="image/*"
                            onChange={(e) => {
                              const file = e.target.files?.[0]
                              if (file) {
                                setBackgroundImage(file)
                                setBackgroundImageUrl(URL.createObjectURL(file))
                              }
                            }}
                            className="hidden"
                            id="bg-image-upload"
                          />
                          <label
                            htmlFor="bg-image-upload"
                            className="block w-full p-8 border-2 border-dashed border-gray-300 rounded-lg text-center cursor-pointer hover:border-gray-400 transition-colors"
                          >
                            <Upload className="h-8 w-8 text-gray-400 mx-auto mb-2" />
                            <p className="text-gray-600">Click to upload background image</p>
                            <p className="text-sm text-gray-500 mt-1">PNG, JPG, WEBP up to 10MB</p>
                          </label>
                        </div>
                      ) : (
                        <div className="space-y-2">
                          <div className="relative w-full h-32 bg-gray-100 rounded-lg overflow-hidden">
                            <Image
                              src={backgroundImageUrl}
                              alt="Background"
                              fill
                              className="object-cover"
                            />
                          </div>
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => {
                              setBackgroundImage(null)
                              setBackgroundImageUrl('')
                            }}
                          >
                            Change Image
                          </Button>
                        </div>
                      )}
                    </div>
                  )}
                </div>
                
                {/* Action Buttons */}
                <div className="flex justify-between pt-4 border-t">
                  <Button
                    variant="outline"
                    onClick={() => router.push(`/extract/${mode}/results`)}
                  >
                    Skip
                  </Button>
                  <Button
                    onClick={handleApplyBackground}
                    disabled={isLoading || (backgroundType === 'image' && !backgroundImage)}
                    className="bg-gradient-to-r from-indigo-600 to-purple-600"
                  >
                    {isLoading ? (
                      <>
                        <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                        Applying...
                      </>
                    ) : (
                      'Apply Background'
                    )}
                  </Button>
                </div>
              </div>
            </div>
          </Card>
        )
        
      case 'results':
        const toggleIconSelection = (index: number) => {
          setSelectedIcons(prev => {
            const newSet = new Set(prev)
            if (newSet.has(index)) {
              newSet.delete(index)
            } else {
              newSet.add(index)
            }
            return newSet
          })
        }
        
        const selectAll = () => {
          const iconCount = (jobData?.results?.icons || jobData?.results?.extracted_icons || []).length
          if (iconCount > 0) {
            setSelectedIcons(new Set(Array.from({ length: iconCount }, (_, i) => i)))
          }
        }
        
        const deselectAll = () => {
          setSelectedIcons(new Set())
        }
        
        const downloadSelected = async () => {
          if (selectedIcons.size === 0) {
            alert('Please select at least one icon to download')
            return
          }
          
          const selectedArray = Array.from(selectedIcons)
          const icons = jobData?.results?.icons || jobData?.results?.extracted_icons || []
          
          for (let i = 0; i < selectedArray.length; i++) {
            const idx = selectedArray[i]
            const icon = icons[idx]
            
            if (icon) {
              let iconUrl = ''
              let iconName = `icon_${idx + 1}`
              
              if (typeof icon === 'string') {
                iconUrl = icon
              } else if (icon && typeof icon === 'object') {
                iconUrl = icon.download_url || icon.downloadUrls?.png || ''
                iconName = icon.name || iconName
              }
              
              if (iconUrl) {
                await handleDownload(iconUrl, `${iconName}.png`)
                if (i < selectedArray.length - 1) {
                  await new Promise(resolve => setTimeout(resolve, 200))
                }
              }
            }
          }
        }
        
        const downloadZip = async () => {
          if (!jobData?.jobId) return
          
          // Check if we have a zip URL from the API response
          if (jobData.results?.export_urls?.zip || jobData.results?.export_urls?.png) {
            const zipUrl = jobData.results.export_urls.zip || jobData.results.export_urls.png || ''
            if (zipUrl) {
              await handleDownload(zipUrl, `icons_${jobData.jobId}.zip`)
            }
          } else {
            // Fallback to the download endpoint
            const zipUrl = `/api/v1/extractions/${jobData.jobId}/download/png`
            try {
              const token = localStorage.getItem('access_token')
              const headers: Record<string, string> = {}
              if (token) {
                headers['Authorization'] = `Bearer ${token}`
              }
              
              const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}${zipUrl}`, { headers })
              if (!response.ok) throw new Error('Failed to download zip')
              
              const blob = await response.blob()
              const downloadUrl = window.URL.createObjectURL(blob)
              const link = document.createElement('a')
              link.href = downloadUrl
              link.download = `icons_${jobData.jobId}.zip`
              document.body.appendChild(link)
              link.click()
              document.body.removeChild(link)
              window.URL.revokeObjectURL(downloadUrl)
            } catch (error) {
              if (process.env.NODE_ENV === 'development') {
                console.error('Failed to download zip:', error)
              }
              alert('Failed to download zip file')
            }
          }
        }
        
        return (
          <div className="max-w-7xl mx-auto">
            {/* Header */}
            <div className="mb-8">
              <div className="flex items-center justify-between mb-4">
                <div>
                  <h1 className="text-3xl font-bold mb-2 flex items-center gap-2">
                    <CheckCircle className="h-8 w-8 text-green-500" />
                    Your Results Are Ready!
                  </h1>
                  <p className="text-gray-600">
                    {mode === 'icon' && (jobData?.results?.icons || jobData?.results?.extracted_icons) && (
                      <>Successfully extracted {(jobData.results.icons || jobData.results.extracted_icons || []).length} icons from your {jobData.results.grid_info?.rows || jobData.gridConfig?.rows || 0}×{jobData.results.grid_info?.cols || jobData.gridConfig?.cols || 0} grid</>
                    )}
                    {(mode === 'portrait' || mode === 'object') && (
                      <>Your {mode} has been processed successfully</>
                    )}
                  </p>
                </div>
                <Button
                  variant="outline"
                  onClick={() => {
                    sessionStorage.removeItem(JOB_DATA_KEY)
                    router.push(`/extract?mode=${mode}`)
                  }}
                >
                  <ArrowLeft className="mr-2 h-4 w-4" />
                  Process Another
                </Button>
              </div>
              
              {/* Quick Actions for Icon Mode */}
              {mode === 'icon' && (jobData?.results?.icons || jobData?.results?.extracted_icons) && (
                <div className="flex flex-wrap gap-3">
                  <Button 
                    onClick={downloadZip}
                    className="bg-gradient-to-r from-indigo-600 to-purple-600"
                  >
                    <Package className="h-4 w-4 mr-2" />
                    Download All (ZIP)
                  </Button>
                  
                  {selectedIcons.size > 0 && (
                    <Button variant="outline" onClick={downloadSelected}>
                      <Download className="h-4 w-4 mr-2" />
                      Download Selected ({selectedIcons.size})
                    </Button>
                  )}
                  
                </div>
              )}
            </div>
            
            {/* Icon Grid for Icon Mode */}
            {mode === 'icon' && (jobData?.results?.icons || jobData?.results?.extracted_icons) && (
              <Card>
                <div className="p-6">
                  <div className="flex items-center justify-between mb-4">
                    <div>
                      <h3 className="text-lg font-semibold">Extracted Icons ({(jobData.results.icons || jobData.results.extracted_icons || []).length})</h3>
                      <p className="text-sm text-gray-600">Click to select icons for individual download</p>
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
                  
                  <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4">
                    {(jobData.results.icons || jobData.results.extracted_icons || []).map((icon, idx) => {
                      const isSelected = selectedIcons.has(idx)
                      
                      // Get icon URL and metadata
                      let iconUrl = ''
                      let iconName = `icon_${idx + 1}`
                      let position = { row: 0, col: 0 }
                      
                      if (typeof icon === 'string') {
                        iconUrl = icon
                      } else if (icon && typeof icon === 'object') {
                        iconUrl = icon.download_url || icon.downloadUrls?.png || ''
                        iconName = icon.name || iconName
                        position = icon.position || {
                          row: Math.floor(idx / (jobData.gridConfig?.cols || 1)),
                          col: idx % (jobData.gridConfig?.cols || 1)
                        }
                      }
                      
                      if (!iconUrl) return null
                      
                      return (
                        <div
                          key={idx}
                          className={`group relative rounded-lg border-2 transition-all cursor-pointer ${
                            isSelected 
                              ? 'border-indigo-500 bg-indigo-50' 
                              : 'border-gray-200 hover:border-gray-300'
                          }`}
                          onClick={() => toggleIconSelection(idx)}
                        >
                          {/* Selection checkbox */}
                          <div className={`absolute top-2 right-2 w-5 h-5 rounded border-2 transition-all z-10 ${
                            isSelected 
                              ? 'bg-indigo-600 border-indigo-600' 
                              : 'bg-white border-gray-300 group-hover:border-gray-400'
                          }`}>
                            {isSelected && (
                              <Check className="h-3 w-3 text-white absolute top-0.5 left-0.5" />
                            )}
                          </div>
                          
                          {/* Icon Preview */}
                          <div className="aspect-square p-4 flex items-center justify-center bg-gray-50">
                            <AuthenticatedImage
                              src={iconUrl}
                              alt={iconName}
                              className="max-w-full max-h-full object-contain"
                            />
                          </div>
                          
                          {/* Icon Info */}
                          <div className="p-3 border-t">
                            <p className="text-sm font-medium truncate" title={iconName}>{iconName}</p>
                            <p className="text-xs text-gray-500">Position: {position.row + 1}, {position.col + 1}</p>
                            
                            {/* Individual download button */}
                            <Button
                              size="sm"
                              variant="ghost"
                              className="w-full mt-2 h-8 text-xs"
                              onClick={(e) => {
                                e.stopPropagation()
                                handleDownload(iconUrl, `${iconName}.png`)
                              }}
                            >
                              <Download className="h-3 w-3 mr-1" />
                              Download PNG
                            </Button>
                          </div>
                        </div>
                      )
                    }).filter(Boolean)}
                  </div>
                </div>
              </Card>
            )}
            
            {/* Portrait/Object Mode Results */}
            {(mode === 'portrait' || mode === 'object') && (jobData?.results?.final_image_url || jobData?.results?.result_url) && (
              <Card>
                <div className="p-6">
                  <h3 className="text-lg font-semibold mb-4">
                    {jobData?.results?.background_applied ? 'Final Result with Background' : 'Processed Image'}
                  </h3>
                  <div className="max-w-2xl mx-auto">
                    <div className="relative w-full bg-gray-100 rounded-lg overflow-hidden mb-4">
                      <AuthenticatedImage
                        src={jobData.results.final_image_url || jobData.results.result_url || ''}
                        alt="Result"
                        className="w-full h-auto object-contain"
                      />
                    </div>
                    {jobData?.results?.background_applied && (
                      <p className="text-sm text-gray-600 text-center mb-4">
                        Background applied successfully. Download your final image below.
                      </p>
                    )}
                    <div className="flex justify-center">
                      <Button
                        className="bg-gradient-to-r from-indigo-600 to-purple-600"
                        onClick={() => {
                          const url = jobData.results?.final_image_url || jobData.results?.result_url
                          if (url) {
                            const filename = jobData.results?.background_applied 
                              ? `${mode}_final_with_background.png`
                              : `${mode}_result.png`
                            handleDownload(url, filename)
                          }
                        }}
                      >
                        <Download className="mr-2 h-4 w-4" />
                        Download Result
                      </Button>
                    </div>
                  </div>
                </div>
              </Card>
            )}
          </div>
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
            <SmartyCropLogo size={32} />
            <h1 className="text-3xl font-bold text-gray-900">SmartyCrop</h1>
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
      
      {/* Rate Limit Confirmation Dialog */}
      <ConfirmationDialog
        open={showRateLimitDialog}
        onOpenChange={setShowRateLimitDialog}
        title="Rate Limit Reached"
        description="Anonymous users have rate limits. Would you like to sign up for unlimited extractions?"
        confirmText="Sign Up"
        cancelText="Go Home"
        onConfirm={() => router.push('/login')}
        onCancel={() => router.push('/')}
      />
    </div>
  )
}