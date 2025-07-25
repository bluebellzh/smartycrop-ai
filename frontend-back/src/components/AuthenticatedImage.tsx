import { useState, useEffect } from 'react'
import { FileImage } from 'lucide-react'
import { config } from '@/lib/config'

interface AuthenticatedImageProps {
  src: string
  alt: string
  className?: string
  onLoad?: () => void
  onError?: (error: Error) => void
}

export function AuthenticatedImage({ src, alt, className, onLoad, onError }: AuthenticatedImageProps) {
  const [imageSrc, setImageSrc] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(false)

  useEffect(() => {
    let cancelled = false

    const loadImage = async () => {
      try {
        setLoading(true)
        setError(false)

        // Fetch the image with authentication
        const response = await fetch(src, {
          headers: {
            ...(config.apiKey && { 'Authorization': `Bearer ${config.apiKey}` })
          }
        })

        if (!response.ok) {
          throw new Error(`Failed to load image: ${response.status} ${response.statusText}`)
        }

        const blob = await response.blob()
        const objectUrl = URL.createObjectURL(blob)

        if (!cancelled) {
          setImageSrc(objectUrl)
          setLoading(false)
          onLoad?.()
        }
      } catch (err) {
        if (!cancelled) {
          console.error(`Failed to load image ${alt}:`, err)
          setError(true)
          setLoading(false)
          onError?.(err as Error)
        }
      }
    }

    loadImage()

    // Cleanup function to revoke object URL
    return () => {
      cancelled = true
      if (imageSrc) {
        URL.revokeObjectURL(imageSrc)
      }
    }
  }, [src, alt, onLoad, onError])

  if (loading) {
    return (
      <div className={className}>
        <div className="flex items-center justify-center h-full w-full animate-pulse bg-muted">
          <FileImage className="h-8 w-8 text-muted-foreground" />
        </div>
      </div>
    )
  }

  if (error || !imageSrc) {
    return (
      <div className={className}>
        <div className="flex flex-col items-center justify-center h-full w-full text-muted-foreground">
          <FileImage className="h-8 w-8 mb-2" />
          <span className="text-xs">Failed to load</span>
        </div>
      </div>
    )
  }

  return <img src={imageSrc} alt={alt} className={className} />
}