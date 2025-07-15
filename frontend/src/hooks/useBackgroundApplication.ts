import { useState } from 'react'
import { BackgroundConfig, BackgroundApplicationResult } from '../types'

interface UseBackgroundApplicationOptions {
  onSuccess?: (result: BackgroundApplicationResult) => void
  onError?: (error: Error) => void
}

export const useBackgroundApplication = (options?: UseBackgroundApplicationOptions) => {
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<Error | null>(null)

  const applyBackground = async (
    processedImageUrl: string,
    backgroundConfig: BackgroundConfig
  ): Promise<BackgroundApplicationResult | null> => {
    setIsLoading(true)
    setError(null)

    try {
      const formData = new FormData()
      formData.append('processed_image_url', processedImageUrl)
      formData.append('background_type', backgroundConfig.type)

      // Add type-specific parameters
      switch (backgroundConfig.type) {
        case 'color':
          if (backgroundConfig.value) {
            formData.append('background_color', backgroundConfig.value)
          }
          break
        
        case 'gradient':
          if (backgroundConfig.gradientStart) {
            formData.append('gradient_start', backgroundConfig.gradientStart)
          }
          if (backgroundConfig.gradientEnd) {
            formData.append('gradient_end', backgroundConfig.gradientEnd)
          }
          if (backgroundConfig.gradientDirection) {
            formData.append('gradient_direction', backgroundConfig.gradientDirection)
          }
          break
        
        case 'pattern':
          if (backgroundConfig.patternType) {
            formData.append('pattern_type', backgroundConfig.patternType)
          }
          if (backgroundConfig.patternColor) {
            formData.append('pattern_color', backgroundConfig.patternColor)
          }
          if (backgroundConfig.patternSize) {
            formData.append('pattern_size', backgroundConfig.patternSize.toString())
          }
          break
        
        case 'image':
          if (backgroundConfig.imageFile) {
            formData.append('background_image', backgroundConfig.imageFile)
          }
          if (backgroundConfig.imageBlur !== undefined) {
            formData.append('image_blur', backgroundConfig.imageBlur.toString())
          }
          break
      }

      const response = await fetch('/api/v1/extractions/apply-background', {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        throw new Error(`Background application failed: ${response.statusText}`)
      }

      const data = await response.json()
      console.log('Apply background response:', data)
      
      // Poll for completion if job-based
      if (data.job_id) {
        const result = await pollForCompletion(data.job_id)
        if (!result) {
          throw new Error('Failed to get result from polling')
        }
        options?.onSuccess?.(result)
        return result
      }
      
      // Direct result (shouldn't happen with current implementation)
      const result: BackgroundApplicationResult = {
        jobId: data.job_id || data.id || 'unknown',
        finalImageUrl: data.final_image_url || data.url || '',
        metadata: {
          backgroundType: backgroundConfig.type,
          processingTime: data.processing_time || 0
        }
      }
      
      if (!result.finalImageUrl) {
        throw new Error('No final image URL in response')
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

  const pollForCompletion = async (jobId: string): Promise<BackgroundApplicationResult> => {
    const maxAttempts = 60
    const pollInterval = 1000

    for (let i = 0; i < maxAttempts; i++) {
      const response = await fetch(`/api/v1/extractions/${jobId}`)
      
      if (!response.ok) {
        throw new Error(`Failed to check job status: ${response.statusText}`)
      }

      const data = await response.json()
      console.log('Job status:', data)

      if (data.status === 'completed') {
        // Ensure we have the full URL
        let finalUrl = data.result_url || data.final_image_url
        if (finalUrl && !finalUrl.startsWith('http')) {
          finalUrl = `${window.location.origin}${finalUrl}`
        }
        
        console.log('Returning result:', { jobId, finalUrl })
        return {
          jobId: data.job_id || data.jobId || jobId,
          finalImageUrl: finalUrl,
          metadata: data.metadata || {}
        }
      }

      if (data.status === 'failed') {
        throw new Error(data.error || 'Background application failed')
      }

      await new Promise(resolve => setTimeout(resolve, pollInterval))
    }

    console.error('Background application timed out after', maxAttempts, 'attempts')
    throw new Error('Background application timed out')
  }

  return {
    applyBackground,
    isLoading,
    error
  }
}