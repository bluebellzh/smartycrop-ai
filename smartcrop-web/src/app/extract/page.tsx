'use client'

import { useState, useCallback, useEffect } from 'react'
import { useRouter, useSearchParams } from 'next/navigation'
import { motion } from 'framer-motion'
import Image from 'next/image'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import { Upload, Grid3X3, User, Package, ArrowLeft, Info, Sparkles } from 'lucide-react'
import { PointsIcon } from '@/components/ui/points-icon'
import { useDropzone } from 'react-dropzone'
import { apiClient } from '@/lib/api'
import { useAuth } from '@/contexts/AuthContext'
import { UserMenu } from '@/components/shared/UserMenu'
import { SmartyCropLogo } from '@/components/shared/SmartyCropLogo'

type ProcessingMode = 'icon' | 'portrait' | 'object'

interface ModeOption {
  id: ProcessingMode
  title: string
  description: string
  icon: React.ComponentType<{ className?: string }>
  features: string[]
}

const modeOptions: ModeOption[] = [
  {
    id: 'icon',
    title: 'Icon Background Removal',
    description: 'Remove backgrounds from icons, logos, app icons. Create transparent PNGs for favicons and UI elements',
    icon: Grid3X3,
    features: ['Logo background removal', 'App icon transparency', 'Favicon PNG export', 'Bulk icon processing']
  },
  {
    id: 'portrait',
    title: 'Portrait Background Remover',
    description: 'Remove backgrounds from headshots, profile pictures. Perfect hair cutout with edge refinement',
    icon: User,
    features: ['Hair edge detection', 'Profile picture transparent', 'Headshot background removal', 'Avatar cutout']
  },
  {
    id: 'object',
    title: 'Object Background Removal',
    description: 'Extract products, objects from any background. AI-powered segmentation with clipping path quality',
    icon: Package,
    features: ['Product cutout', 'E-commerce ready', 'Alpha channel preservation', 'Deep etching']
  }
]

export default function ExtractPage() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const { user } = useAuth()
  const initialMode = (searchParams.get('mode') as ProcessingMode) || 'icon'
  
  const [selectedMode, setSelectedMode] = useState<ProcessingMode>(initialMode)
  const [uploadedFile, setUploadedFile] = useState<File | null>(null)
  const [previewUrl, setPreviewUrl] = useState<string>('')
  const [isProcessing, setIsProcessing] = useState(false)
  const [error, setError] = useState<string>('')
  const [signupBonusCredits, setSignupBonusCredits] = useState<number>(10) // Default fallback

  // Fetch config on mount
  useEffect(() => {
    const fetchConfig = async () => {
      try {
        const config = await apiClient.getPublicConfig()
        setSignupBonusCredits(config.signup_bonus_credits)
      } catch (err) {
        if (process.env.NODE_ENV === 'development') {
          console.warn('Using default signup bonus credits:', err)
        }
        // Error is already handled in getPublicConfig, just use the default
      }
    }
    fetchConfig()
  }, [])

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const file = acceptedFiles[0]
    if (file) {
      setUploadedFile(file)
      setError('')
      
      // Create preview URL
      const url = URL.createObjectURL(file)
      setPreviewUrl(url)
    }
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg', '.gif', '.webp']
    },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024, // 10MB
  })

  const handleStartProcessing = async () => {
    if (!uploadedFile) {
      setError('Please upload an image first')
      return
    }

    setIsProcessing(true)
    setError('')

    try {
      const formData = new FormData()
      formData.append('file', uploadedFile)
      
      // Map mode to correct API format that backend expects
      const modeMapping: Record<ProcessingMode, string> = {
        'icon': 'icon',
        'portrait': 'portrait_removal', 
        'object': 'object_segmentation'
      }
      formData.append('mode', modeMapping[selectedMode])
      
      // For icon mode, don't create job yet - wait for grid configuration
      if (selectedMode === 'icon') {
        // Store minimal job data - the actual file will be passed via URL state
        const jobData = {
          mode: selectedMode,
          previewUrl,
          uploadedFileName: uploadedFile.name
        }
        sessionStorage.setItem('smartcrop_job_data', JSON.stringify(jobData))
        
        // Store the file in a global variable that can be accessed from the step page
        if (typeof window !== 'undefined') {
          (window as typeof window & { __uploadedFile?: File }).__uploadedFile = uploadedFile
        }
        
        // Navigate to grid configuration
        router.push(`/extract/${selectedMode}/grid`)
      } else {
        // For other modes, create job immediately
        const response = await apiClient.createExtraction(formData)
        
        // Store job data in session storage
        const jobData = {
          jobId: response.job_id,
          mode: selectedMode,
          previewUrl,
          uploadedFile: uploadedFile.name // Store filename for reference
        }
        sessionStorage.setItem('smartcrop_job_data', JSON.stringify(jobData))
        
        // Navigate to processing
        router.push(`/extract/${selectedMode}/processing`)
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to start processing')
      setIsProcessing(false)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 p-4">
      {/* Fixed Top Right Avatar */}
      <div className="fixed top-6 right-6 z-50">
        <UserMenu />
      </div>
      
      <div className="max-w-6xl mx-auto">
        {/* Header */}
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
          
          <div className="flex items-center">
            <div>
              <div className="flex items-center gap-3 mb-2">
                <SmartyCropLogo size={32} />
                <h1 className="text-3xl font-bold text-gray-900">AI Background Remover</h1>
              </div>
              <p className="text-gray-600">Remove backgrounds instantly - One-click transparent PNG maker with automatic edge refinement</p>
            </div>
          </div>
        </motion.div>

        <div className="grid lg:grid-cols-2 gap-8">
          {/* Left Column - Mode Selection */}
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.1 }}
          >
            <h2 className="text-xl font-semibold mb-4">1. Choose Background Removal Type</h2>
            <div className="space-y-4">
              {modeOptions.map((mode) => (
                <motion.div
                  key={mode.id}
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                >
                  <Card
                    className={`p-4 cursor-pointer transition-all duration-200 ${
                      selectedMode === mode.id
                        ? 'border-indigo-500 shadow-lg bg-indigo-50/50'
                        : 'border-gray-200 hover:border-gray-300'
                    }`}
                    onClick={() => setSelectedMode(mode.id)}
                  >
                    <div className="flex items-start gap-4">
                      <div className={`p-2 rounded-lg ${
                        selectedMode === mode.id
                          ? 'bg-gradient-to-r from-indigo-500 to-purple-500'
                          : 'bg-gray-100'
                      }`}>
                        <mode.icon className={`h-5 w-5 ${
                          selectedMode === mode.id ? 'text-white' : 'text-gray-600'
                        }`} />
                      </div>
                      
                      <div className="flex-1">
                        <h3 className="font-semibold text-gray-900 mb-1">
                          {mode.title}
                        </h3>
                        <p className="text-sm text-gray-600 mb-2">
                          {mode.description}
                        </p>
                        <div className="flex flex-wrap gap-2">
                          {mode.features.map((feature, idx) => (
                            <span
                              key={idx}
                              className="text-xs px-2 py-1 bg-gray-100 rounded-full text-gray-600"
                            >
                              {feature}
                            </span>
                          ))}
                        </div>
                      </div>

                      {/* Selection indicator */}
                      <div className={`w-5 h-5 rounded-full border-2 transition-all ${
                        selectedMode === mode.id
                          ? 'border-indigo-500 bg-indigo-500'
                          : 'border-gray-300'
                      }`}>
                        {selectedMode === mode.id && (
                          <motion.div
                            initial={{ scale: 0 }}
                            animate={{ scale: 1 }}
                            className="w-full h-full rounded-full bg-white scale-50"
                          />
                        )}
                      </div>
                    </div>
                  </Card>
                </motion.div>
              ))}
            </div>
          </motion.div>

          {/* Right Column - Image Upload */}
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.2 }}
          >
            <h2 className="text-xl font-semibold mb-4">2. Upload Image to Remove Background</h2>
            
            <Card className="p-6">
              <div
                {...getRootProps()}
                className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all ${
                  isDragActive
                    ? 'border-indigo-500 bg-indigo-50'
                    : 'border-gray-300 hover:border-gray-400'
                }`}
              >
                <input {...getInputProps()} />
                
                {previewUrl ? (
                  <div className="space-y-4">
                    <div className="relative w-full h-64 bg-gray-100 rounded-lg overflow-hidden">
                      <Image
                        src={previewUrl}
                        alt="Preview"
                        fill
                        className="object-contain"
                      />
                    </div>
                    <p className="text-sm text-gray-600">
                      {uploadedFile?.name} ({((uploadedFile?.size || 0) / 1024 / 1024).toFixed(2)} MB)
                    </p>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={(e) => {
                        e.stopPropagation()
                        setUploadedFile(null)
                        setPreviewUrl('')
                      }}
                    >
                      Remove & Choose Another
                    </Button>
                  </div>
                ) : (
                  <div className="space-y-4">
                    <Upload className="h-12 w-12 text-gray-400 mx-auto" />
                    <div>
                      <p className="text-gray-700 font-medium">
                        {isDragActive ? 'Drop image to remove background' : 'Drag & drop to remove background'}
                      </p>
                      <p className="text-sm text-gray-500 mt-1">
                        Click to upload - Instant transparent PNG creation (JPG, PNG, WEBP)
                      </p>
                    </div>
                  </div>
                )}
              </div>

              {error && (
                <motion.p
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="mt-4 text-sm text-red-600"
                >
                  {error}
                </motion.p>
              )}

              {/* Processing Button */}
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: uploadedFile ? 1 : 0.5 }}
                className="mt-6"
              >
                <Button
                  onClick={handleStartProcessing}
                  disabled={!uploadedFile || isProcessing}
                  className="w-full bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 text-white font-semibold py-3 rounded-xl shadow-lg disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {isProcessing ? (
                    <>
                      <SmartyCropLogo size={20} className="mr-2 animate-spin" />
                      Processing...
                    </>
                  ) : (
                    <>
                      <Sparkles className="mr-2 h-5 w-5" />
                      Start {modeOptions.find(m => m.id === selectedMode)?.title}
                      <span className="ml-2 flex items-center">
                        1<PointsIcon className="ml-1 w-4 h-4" />
                      </span>
                    </>
                  )}
                </Button>
              </motion.div>

              {/* Info Box */}
              <div className="mt-4 p-4 bg-blue-50 rounded-lg">
                <p className="text-sm text-blue-800">
                  <strong>Selected Mode:</strong> {modeOptions.find(m => m.id === selectedMode)?.title}
                </p>
                <p className="text-xs text-blue-600 mt-1">
                  {selectedMode === 'icon' && 'Icon transparent background - Logo PNG extraction with alpha channel preservation'}
                  {selectedMode === 'portrait' && 'Portrait cutout with hair edge detection - Professional headshot background removal'}
                  {selectedMode === 'object' && 'AI background removal with image segmentation - Clipping path quality for e-commerce'}
                </p>
              </div>

              {/* Terms and Privacy Notice */}
              <div className="mt-4 text-center px-4">
                <p className="text-xs text-gray-500 leading-relaxed">
                  By uploading an image or URL you agree to our{' '}
                  <a
                    href="/terms"
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-indigo-600 hover:text-indigo-500 underline"
                  >
                    Terms of Service
                  </a>
                  . To learn more about how SmartyCrop handles your personal data, check our{' '}
                  <a
                    href="/privacy"
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-indigo-600 hover:text-indigo-500 underline"
                  >
                    Privacy Policy
                  </a>
                  .
                </p>
              </div>

              {/* Authentication Notice */}
              {!user && (
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="mt-4 p-4 bg-amber-50 rounded-lg border border-amber-200"
                >
                  <div className="flex items-start gap-2">
                    <Info className="h-5 w-5 text-amber-600 flex-shrink-0 mt-0.5" />
                    <div>
                      <p className="text-sm text-amber-800 font-medium">
                        Free processing with watermark
                      </p>
                      <p className="text-xs text-amber-700 mt-1">
                        <button
                          onClick={() => router.push('/login')}
                          className="underline hover:no-underline font-medium"
                        >
                          Sign in
                        </button>
                        {' '}for watermark-free results ({signupBonusCredits} free credits for new users)
                      </p>
                    </div>
                  </div>
                </motion.div>
              )}
            </Card>
          </motion.div>
        </div>
      </div>
    </div>
  )
}