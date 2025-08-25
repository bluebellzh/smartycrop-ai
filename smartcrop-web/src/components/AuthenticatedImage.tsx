'use client'

import { useState, useEffect } from 'react'
import { useAuth } from '@/contexts/AuthContext'
import { getImageStorage } from '@/lib/imageStorage'

interface AuthenticatedImageProps {
  src: string
  alt: string
  className?: string
  onLoad?: () => void
  onError?: (error: Error) => void
}

export function AuthenticatedImage({ src, alt, className, onLoad, onError }: AuthenticatedImageProps) {
  const [objectUrl, setObjectUrl] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const { user } = useAuth()

  useEffect(() => {
    if (!src) {
      setError('No image URL provided')
      setIsLoading(false)
      return
    }

    const loadImage = async () => {
      try {
        setIsLoading(true)
        setError(null)
        
        // Try to load from cache first if user is authenticated
        if (user) {
          const storage = getImageStorage()
          // Extract job ID from URL to build cache key
          const jobIdMatch = src.match(/\/([a-f0-9-]{36})[\/]?/)
          if (jobIdMatch) {
            const jobId = jobIdMatch[1]
            // Try different cache keys based on URL pattern
            const possibleKeys = [
              `${user.id}_${jobId}_styled`,
              `${user.id}_${jobId}_original`,
              `${user.id}_${jobId}_hd`
            ]
            
            for (const key of possibleKeys) {
              const cached = await storage.getImage(key)
              if (cached) {
                const url = URL.createObjectURL(cached.blob)
                setObjectUrl(url)
                setIsLoading(false)
                if (onLoad) onLoad()
                console.log('Loaded image from cache:', key)
                return
              }
            }
          }
        }
        
        // If not in cache, fetch from network
        const token = localStorage.getItem('access_token')
        
        const headers: Record<string, string> = {}
        if (token) {
          headers['Authorization'] = `Bearer ${token}`
        }
        
        if (process.env.NODE_ENV === 'development') {
          console.log('Fetching authenticated image:', src)
          console.log('Using headers:', headers)
        }
        
        const response = await fetch(src, { headers })
        
        if (process.env.NODE_ENV === 'development') {
          console.log('Image fetch response status:', response.status)
          console.log('Response content-type:', response.headers.get('content-type'))
        }
        
        if (!response.ok) {
          const errorText = await response.text()
          if (process.env.NODE_ENV === 'development') {
            console.error('Image fetch failed:', response.status, errorText)
          }
          throw new Error(`Failed to load image: ${response.status} ${response.statusText}`)
        }
        
        const blob = await response.blob()
        if (process.env.NODE_ENV === 'development') {
          console.log('Image blob created, size:', blob.size, 'type:', blob.type)
        }
        
        // Check if we got a ZIP file instead of an image
        if (blob.type === 'application/zip' || blob.type === 'application/x-zip-compressed') {
          if (process.env.NODE_ENV === 'development') {
            console.warn('Received ZIP file instead of image, trying alternative URLs')
          }
          
          // IMPORTANT: If the URL contains /download/png, it's meant to return a ZIP
          // We need to use the storage URLs or the URL pattern the API actually uses
          if (src.includes('/download/png')) {
            if (process.env.NODE_ENV === 'development') {
              console.log('Download URL detected, this is expected to return ZIP')
            }
          }
          
          // Extract job ID from the URL to construct storage URLs
          const jobIdMatch = src.match(/\/([a-f0-9-]{36})[\/]?/) // Match UUID pattern
          const jobId = jobIdMatch ? jobIdMatch[1] : null
          
          if (process.env.NODE_ENV === 'development') {
            console.log('Extracted job ID from URL:', jobId)
            console.log('Original src URL:', src)
          }
          
          let alternativeUrls: string[] = []
          
          if (jobId) {
            // The API might use a different URL pattern
            // Try the patterns we've seen work: /api/v1/storage.{something}/result.png
            const baseUrl = `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1`
            alternativeUrls = [
              // Standard storage URLs
              `${baseUrl}/storage/local/results/${jobId}/result.png`,
              `${baseUrl}/storage/local/results/${jobId}/portrait_removed.png`,
              `${baseUrl}/storage/local/results/${jobId}/object_segmented.png`,
              // Try without /local/ path
              `${baseUrl}/storage/results/${jobId}/result.png`,
              // Try the pattern we saw work: storage.{hash}/result.png
              src.replace('/extractions/', '/storage/').replace('/download/png', '/result.png')
            ]
          } else {
            // Fallback patterns if we can't extract job ID
            if (process.env.NODE_ENV === 'development') {
              console.warn('Could not extract job ID from URL, using fallback patterns')
            }
            alternativeUrls = [
              src.replace('/download/png', '/result.png'),
              src.replace('/extractions/', '/storage/local/results/').replace('/download/png', '/result.png')
            ]
          }
          
          if (process.env.NODE_ENV === 'development') {
            console.log('Trying alternative URLs:', alternativeUrls)
          }
          
          for (const altUrl of alternativeUrls) {
            try {
              if (process.env.NODE_ENV === 'development') {
                console.log('Trying alternative URL:', altUrl)
              }
              const altResponse = await fetch(altUrl, { headers })
              
              if (process.env.NODE_ENV === 'development') {
                console.log('Alternative URL response status:', altResponse.status)
              }
              
              if (altResponse.ok) {
                const altBlob = await altResponse.blob()
                if (process.env.NODE_ENV === 'development') {
                  console.log('Alternative URL worked, blob type:', altBlob.type, 'size:', altBlob.size)
                }
                
                if (altBlob.type.startsWith('image/')) {
                  const url = URL.createObjectURL(altBlob)
                  setObjectUrl(url)
                  setIsLoading(false)
                  if (onLoad) onLoad()
                  return
                } else {
                  if (process.env.NODE_ENV === 'development') {
                    console.log('Alternative URL returned non-image type:', altBlob.type)
                  }
                }
              }
            } catch (err) {
              if (process.env.NODE_ENV === 'development') {
                console.log('Alternative URL failed:', altUrl, err)
              }
            }
          }
          
          throw new Error('All image URL attempts failed - only ZIP files found')
        }
        
        // Verify it's actually an image
        if (!blob.type.startsWith('image/')) {
          if (process.env.NODE_ENV === 'development') {
            console.warn('Blob type is not an image:', blob.type)
          }
          throw new Error(`Expected image, got ${blob.type}`)
        }
        
        const url = URL.createObjectURL(blob)
        setObjectUrl(url)
        setIsLoading(false)
        
        if (onLoad) {
          onLoad()
        }
      } catch (err) {
        if (process.env.NODE_ENV === 'development') {
          console.error('AuthenticatedImage error:', err)
        }
        const error = err instanceof Error ? err : new Error('Failed to load image')
        setError(error.message)
        setIsLoading(false)
        
        if (onError) {
          onError(error)
        }
      }
    }

    loadImage()
    
    // Cleanup function to revoke object URL
    return () => {
      if (objectUrl) {
        URL.revokeObjectURL(objectUrl)
      }
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [src, user, onLoad, onError]) // objectUrl intentionally omitted to avoid re-running effect

  // Cleanup object URL when component unmounts
  useEffect(() => {
    return () => {
      if (objectUrl) {
        URL.revokeObjectURL(objectUrl)
      }
    }
  }, [objectUrl])

  if (isLoading) {
    return (
      <div className={`flex items-center justify-center bg-gray-100 ${className || ''}`}>
        <div className="text-gray-500 text-sm">Loading image...</div>
      </div>
    )
  }

  if (error || !objectUrl) {
    return (
      <div className={`flex items-center justify-center bg-gray-100 ${className || ''}`}>
        <div className="text-red-500 text-sm text-center">
          <p>Failed to load image</p>
          {error && <p className="text-xs mt-1">{error}</p>}
        </div>
      </div>
    )
  }

  return (
    // eslint-disable-next-line @next/next/no-img-element
    <img
      src={objectUrl}
      alt={alt}
      className={className}
      onLoad={() => {
        if (process.env.NODE_ENV === 'development') {
          console.log('Image rendered successfully')
        }
        if (onLoad) onLoad()
      }}
      onError={(e) => {
        if (process.env.NODE_ENV === 'development') {
          console.error('Image render error:', e)
        }
        const error = new Error('Image render failed')
        setError(error.message)
        if (onError) onError(error)
      }}
    />
  )
}