import { useState } from 'react'
import { config } from '@/lib/config'
import { BackgroundConfig, BackgroundApplicationResult } from '../types'

interface UseBackgroundApplicationOptions {
  onSuccess?: (result: BackgroundApplicationResult) => void
  onError?: (error: Error) => void
}

export const useBackgroundApplication = (options?: UseBackgroundApplicationOptions) => {
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<Error | null>(null)

  const applyBackground = async (
    jobId: string,
    backgroundConfig: BackgroundConfig,
    processedImageUrl?: string,
    mode?: string
  ): Promise<BackgroundApplicationResult | null> => {
    setIsLoading(true)
    setError(null)

    try {
      // For portrait/object modes, use instant endpoint
      if (mode === 'portrait' || mode === 'object') {
        return await applyBackgroundInstant(processedImageUrl || '', backgroundConfig)
      }
      
      // Use provided processed image URL or construct a fallback
      const imageUrl = processedImageUrl || `/api/v1/storage/local/results/${jobId}/background_replaced.png`
      
      // Create form data for the lite API
      const formData = new FormData()
      formData.append('processed_image_url', imageUrl)
      formData.append('background_type', backgroundConfig.type)
      
      // Add background-specific fields
      if (backgroundConfig.type === 'color' && backgroundConfig.value) {
        formData.append('background_color', backgroundConfig.value)
      } else if (backgroundConfig.type === 'gradient') {
        if (backgroundConfig.gradientStart) formData.append('gradient_start', backgroundConfig.gradientStart)
        if (backgroundConfig.gradientEnd) formData.append('gradient_end', backgroundConfig.gradientEnd)
        if (backgroundConfig.gradientDirection) formData.append('gradient_direction', backgroundConfig.gradientDirection)
      } else if (backgroundConfig.type === 'pattern') {
        if (backgroundConfig.patternType) formData.append('pattern_type', backgroundConfig.patternType)
        if (backgroundConfig.patternColor) formData.append('pattern_color', backgroundConfig.patternColor)
        if (backgroundConfig.patternSize) formData.append('pattern_size', backgroundConfig.patternSize.toString())
      } else if (backgroundConfig.type === 'image') {
        if (backgroundConfig.imageFile) formData.append('background_image', backgroundConfig.imageFile)
        if (backgroundConfig.imageBlur) formData.append('image_blur', backgroundConfig.imageBlur.toString())
      }

      // First, we need to prepare the request properly
      // Convert frontend BackgroundConfig to API format
      const apiBackground: any = {
        background_type: backgroundConfig.type
      }
      
      // Map fields based on type
      if (backgroundConfig.type === 'color') {
        apiBackground.color = backgroundConfig.value
      } else if (backgroundConfig.type === 'gradient') {
        apiBackground.gradient = {
          start_color: backgroundConfig.gradientStart,
          end_color: backgroundConfig.gradientEnd,
          direction: backgroundConfig.gradientDirection
        }
      } else if (backgroundConfig.type === 'pattern') {
        apiBackground.pattern = {
          pattern_type: backgroundConfig.patternType,
          color: backgroundConfig.patternColor,
          size: backgroundConfig.patternSize
        }
      } else if (backgroundConfig.type === 'image' && backgroundConfig.imageFile) {
        // For image backgrounds, we need to upload the image first
        // For now, we'll skip this case
        throw new Error('Image backgrounds not yet supported via this endpoint')
      }
      
      const requestBody = {
        job_id: jobId,
        background: apiBackground,
        output_format: 'png',
        quality: 95
      }

      console.log('Sending background application request:', requestBody)

      const response = await fetch(`${config.apiBaseUrl}/extractions/apply-background`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...(config.apiKey && { 'Authorization': `Bearer ${config.apiKey}` })
        },
        body: JSON.stringify(requestBody)
      })

      if (!response.ok) {
        let errorMessage = `Background application failed: ${response.status} ${response.statusText}`
        try {
          const errorData = await response.json()
          console.error('API Error Response:', errorData)
          errorMessage = errorData.detail || errorData.message || errorMessage
        } catch (e) {
          console.error('Failed to parse error response')
        }
        throw new Error(errorMessage)
      }

      const data = await response.json()
      console.log('Background application response:', data)
      
      // The lite API returns job_id (not jobId) and starts processing immediately
      if (data.job_id) {
        const result = await pollForCompletion(data.job_id)
        if (!result) {
          throw new Error('Failed to get result from polling')
        }
        options?.onSuccess?.(result)
        return result
      }
      
      // Fallback for direct result (shouldn't happen with lite API)
      const result: BackgroundApplicationResult = {
        jobId: data.job_id || data.jobId || 'unknown',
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
      const response = await fetch(`${config.apiBaseUrl}/extractions/${jobId}`, {
        headers: {
          ...(config.apiKey && { 'X-API-Key': config.apiKey })
        }
      })
      
      if (!response.ok) {
        throw new Error(`Failed to check job status: ${response.statusText}`)
      }

      const data = await response.json()
      console.log('Job status:', data)

      if (data.status === 'completed') {
        // The lite API returns final_image_url when completed
        let finalUrl = data.final_image_url || data.result_url
        if (finalUrl && !finalUrl.startsWith('http')) {
          // Use the API base URL instead of window.location.origin
          const apiOrigin = config.apiBaseUrl.replace(/\/api\/v1$/, '')
          finalUrl = `${apiOrigin}${finalUrl}`
        }
        
        // If no specific final image URL, construct it from job ID
        if (!finalUrl) {
          const apiOrigin = config.apiBaseUrl.replace(/\/api\/v1$/, '')
          finalUrl = `${apiOrigin}/api/v1/storage/local/results/${jobId}/final_result.png`
        }
        
        console.log('Returning result:', { jobId, finalUrl })
        return {
          jobId: data.jobId || data.job_id || jobId,
          finalImageUrl: finalUrl,
          metadata: data.results || data.metadata || {}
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

  const applyBackgroundInstant = async (
    imageUrl: string,
    backgroundConfig: BackgroundConfig
  ): Promise<BackgroundApplicationResult> => {
    const params = new URLSearchParams({
      image_url: imageUrl,
    })

    const response = await fetch(`${config.apiBaseUrl}/background/apply-instant?${params}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...(config.apiKey && { 'Authorization': `Bearer ${config.apiKey}` })
      },
      body: JSON.stringify({
        background_type: backgroundConfig.type,
        ...(backgroundConfig.type === 'color' && { color: backgroundConfig.value }),
        ...(backgroundConfig.type === 'gradient' && {
          gradient: {
            start_color: backgroundConfig.gradientStart,
            end_color: backgroundConfig.gradientEnd,
            direction: backgroundConfig.gradientDirection
          }
        })
      })
    })

    if (!response.ok) {
      throw new Error(`Background application failed: ${response.statusText}`)
    }

    // The instant endpoint returns the image directly
    const blob = await response.blob()
    const finalImageUrl = URL.createObjectURL(blob)

    return {
      jobId: 'instant',
      finalImageUrl,
      metadata: {
        backgroundType: backgroundConfig.type,
        processingTime: 0
      }
    }
  }

  return {
    applyBackground,
    isLoading,
    error
  }
}