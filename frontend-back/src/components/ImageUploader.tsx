import { useCallback, useState, useEffect } from 'react'
import { useDropzone } from 'react-dropzone'
import { CloudArrowUpIcon } from '@heroicons/react/24/outline'
import { Image, X, ChevronLeft } from 'lucide-react'
import { useTranslation } from 'node_modules/react-i18next'
import { cn } from '@/lib/utils'
import { Button } from './ui/Button'
import { Card, CardContent } from './ui/Card'
import { LoadingSpinner } from './ui/LoadingSpinner'

interface ImageUploaderProps {
  onImageSelect: (file: File, previewUrl: string) => void
  onBack?: () => void
}

export function ImageUploader({ onImageSelect, onBack }: ImageUploaderProps) {
  const { t } = useTranslation()
  const [preview, setPreview] = useState<string | null>(null)
  const [fileName, setFileName] = useState<string | null>(null)
  const [isProcessing, setIsProcessing] = useState(false)
  
  // Reset state when component mounts (when navigating back to upload)
  useEffect(() => {
    setPreview(null)
    setFileName(null)
    setIsProcessing(false)
  }, [])

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const file = acceptedFiles[0]
    if (file) {
      setIsProcessing(true)
      const reader = new FileReader()
      reader.onload = () => {
        const previewUrl = reader.result as string
        setPreview(previewUrl)
        setFileName(file.name)
        setIsProcessing(false)
        onImageSelect(file, previewUrl)
      }
      reader.onerror = () => {
        setIsProcessing(false)
      }
      reader.readAsDataURL(file)
    }
  }, [onImageSelect])

  const { getRootProps, getInputProps, isDragActive, fileRejections } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg', '.gif', '.webp']
      // HEIC files excluded until backend supports them
    },
    maxFiles: 1,
    maxSize: 50 * 1024 * 1024, // 50MB
    validator: (file) => {
      // Block HEIC files with helpful message
      if (file?.name && (file.name.toLowerCase().endsWith('.heic') || file.name.toLowerCase().endsWith('.heif'))) {
        return {
          code: 'unsupported-format',
          message: 'HEIC files are not supported yet. Please convert to JPEG/PNG or use a different image.'
        };
      }
      return null;
    }
  })

  const clearImage = () => {
    setPreview(null)
    setFileName(null)
    setIsProcessing(false)
  }

  return (
    <div className="max-w-2xl mx-auto">
      {onBack && (
        <Button
          variant="ghost"
          onClick={onBack}
          className="mb-4 gap-2"
        >
          <ChevronLeft className="h-4 w-4" />
          {t('buttons.back')}
        </Button>
      )}
      {!preview ? (
        <div
          {...getRootProps()}
          className={cn(
            "w-full max-w-2xl mx-auto h-64 rounded-2xl transition-all duration-200",
            "border-2 border-dashed flex flex-col items-center justify-center gap-4",
            "cursor-pointer bg-gray-50",
            isDragActive
              ? "border-primary-500 bg-primary-50"
              : "border-gray-300 hover:border-gray-400"
          )}
        >
          <input {...getInputProps()} />
          {isProcessing ? (
            <LoadingSpinner size="lg" />
          ) : (
            <CloudArrowUpIcon className="w-12 h-12 text-gray-400" />
          )}
          
          <p className="text-lg font-medium text-gray-700">
            {isProcessing ? t('upload.processing') : 
             isDragActive ? 'Drop your image here' : 'Drop your image here'}
          </p>
          
          <p className="text-sm text-gray-500">
            {isProcessing ? '' : 'or click to browse'}
          </p>
          
          <p className="text-xs text-gray-400">
            Supports: JPG, PNG, WEBP
          </p>
        </div>
      ) : (
        <Card>
          <CardContent className="p-6">
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <Image className="h-5 w-5 text-muted-foreground" />
                  <div>
                    <p className="font-medium">{fileName}</p>
                    <p className="text-sm text-muted-foreground">{t('upload.uploading')}</p>
                  </div>
                </div>
                <Button
                  variant="ghost"
                  size="icon"
                  onClick={clearImage}
                  className="h-8 w-8"
                >
                  <X className="h-4 w-4" />
                </Button>
              </div>
              
              <div className="relative rounded-lg overflow-hidden bg-muted/10">
                <img
                  src={preview}
                  alt="Preview"
                  className="max-w-full h-auto mx-auto"
                  style={{ maxHeight: '400px' }}
                />
              </div>
              
              <Button
                variant="outline"
                onClick={clearImage}
                className="w-full"
              >
                {t('buttons.startNew')}
              </Button>
            </div>
          </CardContent>
        </Card>
      )}
      
      {fileRejections.length > 0 && (
        <div className="mt-4 p-4 bg-destructive/10 text-destructive rounded-lg">
          <p className="text-sm font-medium">{t('errors.uploadFailed')}</p>
          <p className="text-sm mt-1">
            {fileRejections[0].errors[0].message}
          </p>
        </div>
      )}
    </div>
  )
}