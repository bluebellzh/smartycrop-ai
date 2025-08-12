'use client'

import { useState, useEffect, useCallback } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import Image from 'next/image'
import { Card } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { useDropzone } from 'react-dropzone'
import { Upload, Sparkles, Clock, X, Download, Loader2, Palette } from 'lucide-react'
import { apiClient, type Style, type StyleTemplate, type AIModel, type StyleJob } from '@/lib/api'
import { useAuth } from '@/contexts/AuthContext'
import { PointsIcon } from '@/components/ui/points-icon'
import { toast } from '@/lib/toast'

interface StyleGalleryProps {
  onClose?: () => void
}

export function StyleGallery({ onClose }: StyleGalleryProps) {
  const { user, refreshUser } = useAuth()
  const [styles, setStyles] = useState<Style[]>([])
  const [models, setModels] = useState<AIModel[]>([])
  const [selectedStyle, setSelectedStyle] = useState<Style | null>(null)
  const [selectedTemplate, setSelectedTemplate] = useState<StyleTemplate | null>(null)
  const [selectedModel, setSelectedModel] = useState<AIModel | null>(null)
  const [customPrompt, setCustomPrompt] = useState('')
  const [uploadedFile, setUploadedFile] = useState<File | null>(null)
  const [previewUrl, setPreviewUrl] = useState<string>('')
  const [isLoading, setIsLoading] = useState(false)
  const [currentJob, setCurrentJob] = useState<StyleJob | null>(null)
  const [pollingInterval, setPollingInterval] = useState<NodeJS.Timeout | null>(null)
  const [step, setStep] = useState<'select' | 'upload' | 'processing' | 'result'>('select')

  // Load styles and models on mount
  useEffect(() => {
    loadStylesAndModels()
  }, [])

  // Cleanup polling on unmount
  useEffect(() => {
    return () => {
      if (pollingInterval) {
        clearInterval(pollingInterval)
      }
    }
  }, [pollingInterval])

  const loadStylesAndModels = async () => {
    try {
      const [stylesRes, modelsRes] = await Promise.all([
        apiClient.getAvailableStyles(),
        apiClient.getStyleModels()
      ])
      setStyles(stylesRes.styles)
      setModels(modelsRes.models)
      
      // Set default model
      const defaultModel = modelsRes.models.find(m => m.code === 'flux_dev')
      if (defaultModel) setSelectedModel(defaultModel)
    } catch (error) {
      console.error('Failed to load styles:', error)
      toast.error('Failed to load styles')
    }
  }

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const file = acceptedFiles[0]
    if (file) {
      setUploadedFile(file)
      const url = URL.createObjectURL(file)
      setPreviewUrl(url)
      setStep('upload')
    }
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg', '.webp']
    },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024, // 10MB
  })

  const handleStyleSelect = (style: Style) => {
    setSelectedStyle(style)
    // Select first template by default
    if (style.templates && style.templates.length > 0) {
      setSelectedTemplate(style.templates[0])
    }
  }

  const handleGenerateStyle = async () => {
    if (!uploadedFile || !selectedStyle || !selectedModel) {
      toast.error('Please select a style and upload an image')
      return
    }

    // Check authentication
    if (!user) {
      toast.error('Please log in to generate styles')
      // Optionally redirect to login or show login modal
      return
    }

    setIsLoading(true)
    setStep('processing')

    try {
      // Refresh user data to ensure we have the latest points balance and valid token
      await refreshUser()
      
      // Re-check user after refresh
      const currentUser = await apiClient.getCurrentUser()
      if (!currentUser) {
        toast.error('Please log in to generate styles')
        setIsLoading(false)
        setStep('upload')
        return
      }
      
      // Check user points with fresh data
      if (currentUser.points_balance < selectedStyle.generation_cost) {
        toast.error(`Insufficient points. You need ${selectedStyle.generation_cost} points, but have ${currentUser.points_balance}`)
        setIsLoading(false)
        setStep('upload')
        return
      }
      
      const response = await apiClient.generateStyle(uploadedFile, {
        style_code: selectedStyle.code,
        model_code: selectedModel.code,
        template_code: selectedTemplate?.code,
        custom_prompt: customPrompt || undefined
      })

      // Start polling for job status
      const interval = setInterval(async () => {
        try {
          const job = await apiClient.getStyleJobStatus(response.job_id)
          setCurrentJob(job)

          if (job.status === 'completed') {
            clearInterval(interval)
            setPollingInterval(null)
            setStep('result')
            setIsLoading(false)
            toast.success('Style transformation completed!')
          } else if (job.status === 'failed') {
            clearInterval(interval)
            setPollingInterval(null)
            setIsLoading(false)
            toast.error(job.error_message || 'Style generation failed')
            setStep('upload')
          }
        } catch (error) {
          console.error('Failed to check job status:', error)
        }
      }, 2000) // Poll every 2 seconds

      setPollingInterval(interval)
    } catch (error) {
      setIsLoading(false)
      setStep('upload')
      
      if (error instanceof Error) {
        // Check if it's an authentication error
        if (error.message.includes('Authentication required') || error.message.includes('Invalid token')) {
          toast.error('Your session has expired. Please log in again to generate styles.')
        } else if (error.message.includes('Insufficient points')) {
          toast.error(error.message)
        } else {
          toast.error(`Failed to generate style: ${error.message}`)
        }
      } else {
        toast.error('Failed to generate style. Please try again.')
      }
    }
  }

  const handleDownloadHD = async () => {
    if (!currentJob) return

    try {
      const response = await apiClient.downloadStyleHD(currentJob.id)
      // Open download URL in new tab
      window.open(response.download_url, '_blank')
      toast.success(`HD download successful! ${response.points_charged} points used.`)
    } catch (error) {
      toast.error(error instanceof Error ? error.message : 'Failed to download HD version')
    }
  }

  const handleReset = () => {
    setStep('select')
    setUploadedFile(null)
    setPreviewUrl('')
    setCurrentJob(null)
    setCustomPrompt('')
    setSelectedTemplate(null)
  }

  return (
    <div className="max-w-7xl mx-auto p-6">
      <div className="mb-8">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-3">
            <Palette className="h-8 w-8 text-indigo-600" />
            <div>
              <h1 className="text-3xl font-bold text-gray-900">AI Style Gallery</h1>
              <p className="text-gray-600">Transform your images with artistic AI styles</p>
            </div>
          </div>
          {onClose && (
            <Button variant="ghost" onClick={onClose}>
              <X className="h-5 w-5" />
            </Button>
          )}
        </div>
      </div>

      <AnimatePresence mode="wait">
        {step === 'select' && (
          <motion.div
            key="select"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
          >
            <div className="grid lg:grid-cols-3 gap-6 mb-8">
              {styles.map((style) => (
                <motion.div
                  key={style.id}
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                >
                  <Card
                    className={`p-6 cursor-pointer transition-all ${
                      selectedStyle?.id === style.id
                        ? 'ring-2 ring-indigo-500 shadow-lg'
                        : 'hover:shadow-md'
                    }`}
                    onClick={() => handleStyleSelect(style)}
                  >
                    <div
                      className="h-32 rounded-lg mb-4 flex items-center justify-center text-4xl"
                      style={{ background: style.gradient || 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}
                    >
                      {style.icon}
                    </div>
                    <h3 className="font-semibold text-lg mb-2">{style.name}</h3>
                    <p className="text-sm text-gray-600 mb-4">{style.description}</p>
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-1">
                        <span className="text-sm font-medium">{style.generation_cost}</span>
                        <PointsIcon className="w-4 h-4" />
                      </div>
                      {selectedStyle?.id === style.id && (
                        <Badge className="bg-indigo-100 text-indigo-800">Selected</Badge>
                      )}
                    </div>
                  </Card>
                </motion.div>
              ))}
            </div>

            {selectedStyle && selectedStyle.templates && (
              <div className="mb-8">
                <h3 className="text-lg font-semibold mb-4">Choose a Template</h3>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  {selectedStyle.templates.map((template) => (
                    <Card
                      key={template.id}
                      className={`p-3 cursor-pointer transition-all ${
                        selectedTemplate?.id === template.id
                          ? 'ring-2 ring-indigo-500'
                          : 'hover:shadow-md'
                      }`}
                      onClick={() => setSelectedTemplate(template)}
                    >
                      <div className="aspect-square bg-gray-100 rounded mb-2" />
                      <p className="text-sm font-medium">{template.name}</p>
                      <p className="text-xs text-gray-500">{template.description}</p>
                    </Card>
                  ))}
                </div>
              </div>
            )}

            {selectedStyle && (
              <div className="mb-8">
                <h3 className="text-lg font-semibold mb-4">Select AI Model</h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  {models
                    .filter(model => model.supports_styles.includes(selectedStyle.code))
                    .map((model) => (
                      <Card
                        key={model.id}
                        className={`p-4 cursor-pointer transition-all ${
                          selectedModel?.id === model.id
                            ? 'ring-2 ring-indigo-500'
                            : 'hover:shadow-md'
                        }`}
                        onClick={() => setSelectedModel(model)}
                      >
                        <div className="flex items-center justify-between mb-2">
                          <h4 className="font-medium">{model.name}</h4>
                          {model.is_premium && (
                            <Badge className="bg-gradient-to-r from-purple-500 to-pink-500 text-white">
                              Premium
                            </Badge>
                          )}
                        </div>
                        <p className="text-sm text-gray-600">{model.provider}</p>
                      </Card>
                    ))}
                </div>
              </div>
            )}

            {selectedStyle && (
              <div className="flex justify-center">
                <div
                  {...getRootProps()}
                  className={`w-full max-w-2xl border-2 border-dashed rounded-xl p-12 text-center cursor-pointer transition-all ${
                    isDragActive
                      ? 'border-indigo-500 bg-indigo-50'
                      : 'border-gray-300 hover:border-gray-400'
                  }`}
                >
                  <input {...getInputProps()} />
                  <Upload className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                  <p className="text-gray-700 font-medium mb-2">
                    {isDragActive ? 'Drop your image here' : 'Drag & drop your image here'}
                  </p>
                  <p className="text-sm text-gray-500">
                    or click to browse (PNG, JPG, WEBP up to 10MB)
                  </p>
                  <Button className="mt-4">
                    Choose Image
                  </Button>
                </div>
              </div>
            )}
          </motion.div>
        )}

        {step === 'upload' && (
          <motion.div
            key="upload"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            className="max-w-4xl mx-auto"
          >
            <Card className="p-8">
              <div className="grid md:grid-cols-2 gap-8">
                <div>
                  <h3 className="font-semibold mb-4">Original Image</h3>
                  <div className="relative aspect-square bg-gray-100 rounded-lg overflow-hidden">
                    {previewUrl && (
                      <Image
                        src={previewUrl}
                        alt="Original"
                        fill
                        className="object-contain"
                      />
                    )}
                  </div>
                </div>

                <div>
                  <h3 className="font-semibold mb-4">Style Settings</h3>
                  <div className="space-y-4">
                    <div className="p-4 bg-gray-50 rounded-lg">
                      <p className="text-sm font-medium text-gray-700">Selected Style</p>
                      <p className="text-lg font-semibold">{selectedStyle?.name}</p>
                    </div>

                    {selectedTemplate && (
                      <div className="p-4 bg-gray-50 rounded-lg">
                        <p className="text-sm font-medium text-gray-700">Template</p>
                        <p className="text-lg font-semibold">{selectedTemplate.name}</p>
                      </div>
                    )}

                    <div className="p-4 bg-gray-50 rounded-lg">
                      <p className="text-sm font-medium text-gray-700">AI Model</p>
                      <p className="text-lg font-semibold">{selectedModel?.name}</p>
                    </div>

                    <div>
                      <Label htmlFor="custom-prompt">Custom Prompt (Optional)</Label>
                      <Input
                        id="custom-prompt"
                        placeholder="Add additional style instructions..."
                        value={customPrompt}
                        onChange={(e) => setCustomPrompt(e.target.value)}
                        className="mt-2"
                      />
                    </div>

                    <div className="pt-4 space-y-3">
                      <Button
                        onClick={handleGenerateStyle}
                        disabled={isLoading || !user || Boolean(user && selectedStyle && user.points_balance < selectedStyle.generation_cost)}
                        className="w-full bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 disabled:opacity-50"
                      >
                        <Sparkles className="mr-2 h-5 w-5" />
                        {!user 
                          ? 'Sign In to Generate Style'
                          : user && selectedStyle && user.points_balance < selectedStyle.generation_cost
                          ? 'Insufficient Points'
                          : 'Generate Style'
                        }
                        {user && selectedStyle && (
                          <span className="ml-2 flex items-center">
                            {selectedStyle.generation_cost}
                            <PointsIcon className="ml-1 w-4 h-4" />
                          </span>
                        )}
                      </Button>

                      <Button
                        variant="outline"
                        onClick={handleReset}
                        className="w-full"
                      >
                        Choose Different Style
                      </Button>

                      {/* User Balance Info */}
                      {user && (
                        <div className="text-center text-sm text-gray-600">
                          Your balance: {user.points_balance} <PointsIcon className="inline w-4 h-4" />
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </div>
            </Card>
          </motion.div>
        )}

        {step === 'processing' && (
          <motion.div
            key="processing"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            className="max-w-2xl mx-auto"
          >
            <Card className="p-12 text-center">
              <Loader2 className="h-16 w-16 animate-spin text-indigo-600 mx-auto mb-6" />
              <h2 className="text-2xl font-semibold mb-4">Creating Your Artistic Style</h2>
              <p className="text-gray-600 mb-8">
                Our AI is transforming your image with the {selectedStyle?.name} style.
                This usually takes 30-60 seconds.
              </p>
              <div className="flex items-center justify-center gap-2 text-sm text-gray-500">
                <Clock className="h-4 w-4" />
                <span>Processing...</span>
              </div>
            </Card>
          </motion.div>
        )}

        {step === 'result' && currentJob && (
          <motion.div
            key="result"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            className="max-w-5xl mx-auto"
          >
            <Card className="p-8">
              <div className="grid md:grid-cols-2 gap-8 mb-8">
                <div>
                  <h3 className="font-semibold mb-4">Original</h3>
                  <div className="relative aspect-square bg-gray-100 rounded-lg overflow-hidden">
                    {previewUrl && (
                      <Image
                        src={previewUrl}
                        alt="Original"
                        fill
                        className="object-contain"
                      />
                    )}
                  </div>
                </div>

                <div>
                  <h3 className="font-semibold mb-4">Styled Result</h3>
                  <div className="relative aspect-square bg-gray-100 rounded-lg overflow-hidden">
                    {currentJob.preview_file_key && (
                      <Image
                        src={`${apiClient['baseURL'] || ''}/storage/local/${currentJob.preview_file_key}`}
                        alt="Styled"
                        fill
                        className="object-contain"
                      />
                    )}
                  </div>
                </div>
              </div>

              <div className="flex gap-4 justify-center">
                <Button
                  onClick={handleDownloadHD}
                  className="bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700"
                >
                  <Download className="mr-2 h-5 w-5" />
                  Download HD
                  <span className="ml-2 flex items-center">
                    {selectedStyle?.hd_download_cost}
                    <PointsIcon className="ml-1 w-4 h-4" />
                  </span>
                </Button>

                <Button
                  variant="outline"
                  onClick={handleReset}
                >
                  Try Another Style
                </Button>
              </div>

              {currentJob.processing_time_ms && (
                <p className="text-center text-sm text-gray-500 mt-4">
                  Generated in {(currentJob.processing_time_ms / 1000).toFixed(1)} seconds
                </p>
              )}
            </Card>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}