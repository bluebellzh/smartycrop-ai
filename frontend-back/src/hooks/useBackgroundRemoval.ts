import { useState } from 'react'
import { BackgroundRemovalResult } from '../types'
import { api } from '@/lib/api'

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

      const response = await api.post('/extractions/remove-background', formData, {
        headers: {
          // Let axios handle the content-type for FormData
        }
      })

      const data = response.data
      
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
      const response = await api.get(`/extractions/${jobId}`)
      const data = response.data

      if (data.status === 'completed') {
        // Get the actual results from the results endpoint
        const resultsResponse = await api.get(`/extractions/${jobId}/results`)
        const results = resultsResponse.data
        
        // First check if we have the URL from the intermediate result in status
        let imageUrl = data.intermediate_result_url || 
                      results.processedImage?.url || 
                      results.processed_image_url;
        
        // Ensure the URL is absolute
        if (imageUrl && !imageUrl.startsWith('http')) {
          imageUrl = `${window.location.origin}${imageUrl}`;
        }
        
        return {
          jobId: data.job_id || jobId,
          processedImageUrl: imageUrl,
          metadata: results.processedImage?.metadata || results.metadata || data.metadata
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