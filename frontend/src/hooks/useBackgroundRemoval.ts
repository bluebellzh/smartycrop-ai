import { useState } from 'react'
import { BackgroundRemovalResult } from '../types'

interface UseBackgroundRemovalOptions {
  onSuccess?: (result: BackgroundRemovalResult) => void
  onError?: (error: Error) => void
}

export const useBackgroundRemoval = (options?: UseBackgroundRemovalOptions) => {
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<Error | null>(null)

  const removeBackground = async (file: File): Promise<BackgroundRemovalResult | null> => {
    setIsLoading(true)
    setError(null)

    try {
      const formData = new FormData()
      formData.append('file', file)

      const response = await fetch('/api/v1/extractions/remove-background', {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        throw new Error(`Background removal failed: ${response.statusText}`)
      }

      const data = await response.json()
      
      // Poll for completion if job-based
      if (data.job_id) {
        const result = await pollForCompletion(data.job_id)
        options?.onSuccess?.(result)
        return result
      }
      
      // Direct result
      const result: BackgroundRemovalResult = {
        jobId: data.job_id || data.id,
        processedImageUrl: data.processed_image_url || data.url,
        metadata: data.metadata
      }
      
      options?.onSuccess?.(result)
      return result
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Unknown error')
      setError(error)
      options?.onError?.(error)
      return null
    } finally {
      setIsLoading(false)
    }
  }

  const pollForCompletion = async (jobId: string): Promise<BackgroundRemovalResult> => {
    const maxAttempts = 60
    const pollInterval = 1000

    for (let i = 0; i < maxAttempts; i++) {
      const response = await fetch(`/api/v1/extractions/${jobId}`)
      
      if (!response.ok) {
        throw new Error(`Failed to check job status: ${response.statusText}`)
      }

      const data = await response.json()

      if (data.status === 'completed') {
        return {
          jobId: data.id,
          processedImageUrl: data.result_url || data.processed_image_url,
          metadata: data.metadata
        }
      }

      if (data.status === 'failed') {
        throw new Error(data.error || 'Background removal failed')
      }

      await new Promise(resolve => setTimeout(resolve, pollInterval))
    }

    throw new Error('Background removal timed out')
  }

  return {
    removeBackground,
    isLoading,
    error
  }
}