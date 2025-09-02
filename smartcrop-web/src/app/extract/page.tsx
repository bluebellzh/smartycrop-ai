'use client'

import { useState, useCallback, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { motion } from 'framer-motion'
import Image from 'next/image'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import { Upload, Grid3X3, Info, CheckCircle, Zap, Shield } from 'lucide-react'
import { PointsIcon } from '@/components/ui/points-icon'
import { useDropzone } from 'react-dropzone'
import { apiClient } from '@/lib/api'
import { useAuth } from '@/contexts/AuthContext'
import { SmartyCropLogo } from '@/components/shared/SmartyCropLogo'
import { Navigation } from '@/components/marketing/Navigation'
import { Footer } from '@/components/marketing/Footer'

// Icon extraction only - no mode selection needed
const iconFeatures = [
  {
    icon: Grid3X3,
    title: 'Multiple Icon Extraction',
    description: 'Extract up to 100 icons from a single image'
  },
  {
    icon: Zap,
    title: 'Instant Processing',
    description: 'AI-powered icon detection in seconds'
  },
  {
    icon: Shield,
    title: 'Perfect Transparency',
    description: 'Clean PNG export with alpha channel'
  }
]

export default function ExtractPage() {
  const router = useRouter()
  const { user } = useAuth()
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
      // Store job data for grid configuration
      const jobData = {
        mode: 'icon',
        previewUrl,
        uploadedFileName: uploadedFile.name
      }
      sessionStorage.setItem('smartcrop_job_data', JSON.stringify(jobData))
      
      // Store the file in a global variable that can be accessed from the grid page
      if (typeof window !== 'undefined') {
        (window as typeof window & { __uploadedFile?: File }).__uploadedFile = uploadedFile
      }
      
      // Navigate to grid configuration for icon extraction
      router.push('/extract/icon/grid')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to start processing')
      setIsProcessing(false)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100">
      <Navigation />
      
      <div className="max-w-6xl mx-auto px-4 py-8 pt-24">
        {/* Hero Section */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center mb-12"
        >
          <div className="flex items-center justify-center gap-3 mb-4">
            <SmartyCropLogo size={48} className="text-indigo-600" />
            <h1 className="text-4xl font-bold text-gray-900">Icon Extractor</h1>
          </div>
          <p className="text-xl text-gray-600 mb-6">
            Extract Multiple Icons from Any Image - AI-Powered Icon Detection & Transparent PNG Export
          </p>
          <div className="flex flex-wrap justify-center gap-4 text-sm text-gray-500">
            <span className="flex items-center gap-1">
              <CheckCircle className="h-4 w-4 text-green-500" />
              Extract up to 100 icons
            </span>
            <span className="flex items-center gap-1">
              <CheckCircle className="h-4 w-4 text-green-500" />
              Perfect transparency
            </span>
            <span className="flex items-center gap-1">
              <CheckCircle className="h-4 w-4 text-green-500" />
              Batch download
            </span>
          </div>
        </motion.div>

        <div className="grid lg:grid-cols-3 gap-8 mb-12">
          {/* Feature Cards */}
          {iconFeatures.map((feature, idx) => (
            <motion.div
              key={idx}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: idx * 0.1 }}
            >
              <Card className="p-6 text-center h-full">
                <div className="inline-flex p-3 bg-indigo-100 rounded-full mb-4">
                  <feature.icon className="h-6 w-6 text-indigo-600" />
                </div>
                <h3 className="font-semibold text-gray-900 mb-2">{feature.title}</h3>
                <p className="text-sm text-gray-600">{feature.description}</p>
              </Card>
            </motion.div>
          ))}
        </div>

        {/* Main Upload Section */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="max-w-2xl mx-auto"
        >
          <h2 className="text-2xl font-semibold text-center mb-6">Upload Image to Extract Icons</h2>
            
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
                      <Grid3X3 className="mr-2 h-5 w-5" />
                      Configure Icon Grid
                      <span className="ml-2 flex items-center">
                        1<PointsIcon className="ml-1 w-4 h-4" />
                      </span>
                    </>
                  )}
                </Button>
              </motion.div>

              {/* Info Box */}
              <div className="mt-4 p-4 bg-blue-50 rounded-lg">
                <div className="flex items-start gap-2">
                  <Info className="h-5 w-5 text-blue-600 flex-shrink-0 mt-0.5" />
                  <div>
                    <p className="text-sm text-blue-800 font-medium">
                      AI-Powered Icon Extraction
                    </p>
                    <p className="text-xs text-blue-600 mt-1">
                      Our AI automatically detects and extracts multiple icons, logos, and symbols from your image. 
                      Perfect for extracting app icons, UI elements, favicons, and brand logos with transparent backgrounds.
                    </p>
                  </div>
                </div>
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

        {/* SEO Content Section */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.5 }}
          className="mt-16 max-w-4xl mx-auto"
        >
          <Card className="p-8 bg-gradient-to-br from-indigo-50 to-purple-50">
            <h2 className="text-2xl font-bold text-gray-900 mb-4">Professional Icon Extraction Tool</h2>
            <div className="space-y-4 text-gray-700">
              <p>
                Extract icons, logos, and symbols from screenshots, mockups, or any image with our advanced AI icon extractor. 
                Perfect for designers, developers, and content creators who need to quickly extract multiple icons with transparent backgrounds.
              </p>
              <div className="grid md:grid-cols-2 gap-4">
                <div>
                  <h3 className="font-semibold mb-2">Use Cases:</h3>
                  <ul className="space-y-1 text-sm">
                    <li>• Extract app icons from screenshots</li>
                    <li>• Separate UI elements from mockups</li>
                    <li>• Extract logos from brand sheets</li>
                    <li>• Create icon libraries from images</li>
                  </ul>
                </div>
                <div>
                  <h3 className="font-semibold mb-2">Features:</h3>
                  <ul className="space-y-1 text-sm">
                    <li>• Batch icon extraction</li>
                    <li>• Transparent PNG export</li>
                    <li>• Multiple size options</li>
                    <li>• Automatic edge detection</li>
                  </ul>
                </div>
              </div>
            </div>
          </Card>
        </motion.div>
      </div>
      
      <Footer />
    </div>
  )
}