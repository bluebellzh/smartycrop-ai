import { useState, useCallback, useRef } from 'react'
import axios from 'axios'
import toast from 'react-hot-toast'
import { config } from '@/lib/config'
import { api } from '@/lib/api'
import { useWebSocket } from './useWebSocket'
import { parseErrorResponse, getErrorMessage, reportError } from '@/lib/errors'
import type { GridConfig, ExtractionJob, ExtractionResult } from '@/types'
import { ProcessingMode } from '@/types'

export function useExtractionJob() {
  const [isSubmitting, setIsSubmitting] = useState(false)
  const pollIntervalRef = useRef<NodeJS.Timeout | null>(null)
  const jobUpdateCallbackRef = useRef<((job: ExtractionJob) => void) | null>(null)

  // WebSocket for real-time updates
  const { isConnected: wsConnected, subscribeToJob, unsubscribeFromJob } = useWebSocket({
    onProgress: (jobId, progress, _message) => {
      if (jobUpdateCallbackRef.current) {
        jobUpdateCallbackRef.current({
          jobId,
          status: 'processing',
          progress,
          createdAt: new Date().toISOString(),
          updatedAt: new Date().toISOString()
        })
      }
    },
    onStatusChange: (jobId, _oldStatus, newStatus) => {
      if (jobUpdateCallbackRef.current) {
        jobUpdateCallbackRef.current({
          jobId,
          status: newStatus as any,
          createdAt: new Date().toISOString(),
          updatedAt: new Date().toISOString()
        })
      }
    },
    onJobComplete: (jobId, resultUrl) => {
      if (jobUpdateCallbackRef.current) {
        jobUpdateCallbackRef.current({
          jobId,
          status: 'completed',
          progress: 100,
          resultUrl,
          createdAt: new Date().toISOString(),
          updatedAt: new Date().toISOString()
        })
      }
      // Stop polling since job is complete
      if (pollIntervalRef.current) {
        clearInterval(pollIntervalRef.current)
        pollIntervalRef.current = null
      }
    },
    onError: (jobId, error) => {
      if (jobUpdateCallbackRef.current) {
        jobUpdateCallbackRef.current({
          jobId,
          status: 'failed',
          error,
          createdAt: new Date().toISOString(),
          updatedAt: new Date().toISOString()
        })
      }
      // Stop polling on error
      if (pollIntervalRef.current) {
        clearInterval(pollIntervalRef.current)
        pollIntervalRef.current = null
      }
    }
  })

  const submitExtraction = useCallback(async (
    file: File,
    gridConfig: GridConfig,
    mode: ProcessingMode = ProcessingMode.ICON_EXTRACTION
  ): Promise<ExtractionJob> => {
    console.log('submitExtraction called with:', { file: file.name, gridConfig, mode })
    setIsSubmitting(true)
    
    try {
      const formData = new FormData()
      formData.append('file', file)
      
      // Add processing mode
      formData.append('mode', mode)
      
      // Send grid configuration for icon mode
      if (mode === ProcessingMode.ICON_EXTRACTION) {
        formData.append('grid_rows', gridConfig.rows.toString())
        formData.append('grid_cols', gridConfig.cols.toString())
        
        // Include custom grid lines if they exist
        if (gridConfig.customGridLines) {
          formData.append('custom_grid_lines', JSON.stringify(gridConfig.customGridLines))
        }
      }
      
      // Note: Background replacement is now handled by the two-phase process
      // (removeBackground + applyBackground) instead of the extraction job
      
      formData.append('export_formats', 'png,svg')
      
      console.log('Submitting to:', `${config.apiBaseUrl}/extractions/`)
      console.log('FormData entries:')
      for (let [key, value] of formData.entries()) {
        console.log(`  ${key}:`, value instanceof File ? value.name : value)
      }

      console.log('About to make POST request...')
      // Use the api client which includes the user's access token
      const response = await api.post<any>(  // Use any to handle the raw response
        '/extractions/',
        formData,
        {
          headers: {
            // Let axios set the Content-Type for multipart/form-data
            // The api client will automatically add the Authorization header with the user's token
          }
        }
      )
      console.log('POST request completed, response:', response)
      console.log('Response data type:', typeof response.data)
      console.log('Response data keys:', response.data ? Object.keys(response.data) : 'null')

      toast.success('Extraction job submitted successfully')
      
      // Handle API response that might use snake_case (job_id) instead of camelCase (jobId)
      const jobData = response.data as any
      console.log('Raw job response:', jobData)
      console.log('Response headers:', response.headers)
      console.log('Response status:', response.status)
      
      // Check if the response is actually the job data or wrapped in another object
      let actualJobData = jobData
      if (jobData && typeof jobData === 'object') {
        // If it has a data property, unwrap it
        if (jobData.data && typeof jobData.data === 'object') {
          actualJobData = jobData.data
          console.log('Unwrapped job data from data property:', actualJobData)
        }
      }
      
      if (actualJobData && typeof actualJobData === 'object' && 'job_id' in actualJobData && !('jobId' in actualJobData)) {
        const normalizedJob = {
          ...actualJobData,
          jobId: actualJobData.job_id,
          status: actualJobData.status || 'PENDING',
          createdAt: actualJobData.created_at || new Date().toISOString(),
          updatedAt: actualJobData.updated_at || new Date().toISOString()
        } as ExtractionJob
        console.log('Normalized job:', normalizedJob)
        console.log('Job ID type:', typeof normalizedJob.jobId)
        console.log('Job ID value:', normalizedJob.jobId)
        return normalizedJob
      }
      
      // Ensure we have a jobId field
      if (actualJobData && !actualJobData.jobId && actualJobData.job_id) {
        actualJobData.jobId = actualJobData.job_id
      }
      
      console.log('Returning job data:', actualJobData)
      return actualJobData as ExtractionJob
    } catch (error) {
      console.error('Extraction submission error:', error)
      const apiError = parseErrorResponse(error)
      const userMessage = getErrorMessage(apiError)
      
      console.error('Failed to submit extraction:', apiError)
      toast.error(userMessage)
      
      reportError(apiError, {
        action: 'submit_extraction',
        gridConfig,
        fileName: file.name,
        fileSize: file.size
      })
      
      throw apiError
    } finally {
      setIsSubmitting(false)
    }
  }, [config.apiBaseUrl, config.apiKey])

  const pollJobStatus = useCallback((
    jobId: string,
    onUpdate: (job: ExtractionJob) => void
  ) => {
    console.log('pollJobStatus called with jobId:', jobId)
    console.log('jobId type:', typeof jobId)
    console.log('jobId length:', jobId?.length)
    
    // Validate job ID before starting polling
    if (!jobId || jobId === 'undefined' || jobId === 'null' || typeof jobId !== 'string') {
      console.error('Invalid job ID provided for polling:', jobId)
      return
    }

    // Store the callback for WebSocket updates
    jobUpdateCallbackRef.current = onUpdate

    // Try to use WebSocket first, fall back to polling
    if (wsConnected) {
      console.log('Using WebSocket for real-time updates')
      subscribeToJob(jobId)
    } else {
      console.log('WebSocket not available, using polling')
    }

    // Always start polling as backup, but with reasonable interval
    const pollInterval = wsConnected ? 3000 : 1000 // 3s with WS, 1s without

    // Clear any existing polling
    if (pollIntervalRef.current) {
      clearInterval(pollIntervalRef.current)
    }

    pollIntervalRef.current = setInterval(async () => {
      // Double-check job ID is still valid
      if (!jobId || jobId === 'undefined' || jobId === 'null') {
        console.error('Invalid job ID detected during polling:', jobId)
        if (pollIntervalRef.current) {
          clearInterval(pollIntervalRef.current)
          pollIntervalRef.current = null
        }
        return
      }

      try {
        const response = await api.get<ExtractionJob>(
          `/extractions/${jobId}`
        )

        console.log('Poll response:', response.data)
        
        // Handle API response that might use snake_case
        const jobData = response.data as any
        const normalizedData = jobData && typeof jobData === 'object' && 'job_id' in jobData && !('jobId' in jobData) 
          ? { ...jobData, jobId: jobData.job_id } as ExtractionJob
          : jobData as ExtractionJob
          
        onUpdate(normalizedData)

        // Stop polling if job is complete or failed (check both cases)
        const status = response.data.status?.toLowerCase()
        if (status === 'completed' || status === 'failed') {
          if (pollIntervalRef.current) {
            clearInterval(pollIntervalRef.current)
            pollIntervalRef.current = null
          }
          // Unsubscribe from WebSocket updates
          unsubscribeFromJob(jobId)
          jobUpdateCallbackRef.current = null
        }
      } catch (error) {
        const apiError = parseErrorResponse(error)
        console.error('Failed to poll job status:', apiError)
        
        // Don't show toast for polling errors to avoid spam
        reportError(apiError, {
          action: 'poll_job_status',
          jobId
        })
      }
    }, pollInterval)
  }, [wsConnected, subscribeToJob, unsubscribeFromJob, config.apiBaseUrl, config.apiKey])

  const getJobResults = useCallback(async (jobId: string): Promise<ExtractionResult> => {
    try {
      const response = await api.get<ExtractionResult>(
        `/extractions/${jobId}/results`
      )

      // Handle API response that might use snake_case and different structure
      const resultData = response.data as any
      console.log('Raw API results:', resultData)
      
      // Normalize the data structure
      const normalized: any = {
        jobId: resultData.job_id || resultData.jobId,
        status: resultData.status,
        mode: resultData.mode || 'icon_extraction',
        gridInfo: resultData.grid_info || resultData.gridInfo,
        downloadUrls: resultData.export_urls || resultData.downloadUrls || {},
        // Add other fields that might be present
        createdAt: resultData.created_at || resultData.createdAt,
        completedAt: resultData.completed_at || resultData.completedAt,
        processingTimeMs: resultData.processing_time_ms || resultData.processingTimeMs,
        backgroundInfo: resultData.background_info || resultData.backgroundInfo
      }
      
      // Normalize icons array if present
      if (resultData.icons && Array.isArray(resultData.icons)) {
        normalized.icons = resultData.icons.map((icon: any) => ({
          name: icon.name,
          position: icon.grid_position ? {
            row: icon.grid_position[0],
            col: icon.grid_position[1]
          } : { row: 0, col: 0 },
          downloadUrls: {
            png: icon.download_url || icon.downloadUrl,
            svg: icon.svg_url || icon.svgUrl
          }
        }))
      }
      
      // For portrait/object modes with a single result, add processedImage
      if (resultData.mode === 'portrait' || resultData.mode === 'object') {
        if (normalized.icons && normalized.icons.length > 0 && normalized.icons[0].downloadUrls.png) {
          normalized.processedImage = {
            url: normalized.icons[0].downloadUrls.png,
            metadata: {
              mode: resultData.mode,
              ai_processing: true,
              model: resultData.background_info?.model_used || 'ONNX/rembg'
            }
          }
        }
      }
      
      // Handle icons_extracted count
      if (resultData.icons_extracted !== undefined) {
        normalized.iconsExtracted = resultData.icons_extracted
      }
      
      console.log('Normalized results:', normalized)
      console.log('Mode:', normalized.mode)
      console.log('ProcessedImage:', normalized.processedImage)
      console.log('Icons:', normalized.icons)
      return normalized as ExtractionResult
    } catch (error) {
      const apiError = parseErrorResponse(error)
      const userMessage = getErrorMessage(apiError)
      
      console.error('Failed to get job results:', apiError)
      toast.error(userMessage)
      
      reportError(apiError, {
        action: 'get_job_results',
        jobId
      })
      
      throw apiError
    }
  }, [])

  const cancelJob = useCallback(async (jobId: string) => {
    try {
      await api.delete(`/extractions/${jobId}`)

      // Clear polling if active
      if (pollIntervalRef.current) {
        clearInterval(pollIntervalRef.current)
        pollIntervalRef.current = null
      }

      toast.success('Job cancelled successfully')
    } catch (error) {
      const apiError = parseErrorResponse(error)
      const userMessage = getErrorMessage(apiError)
      
      console.error('Failed to cancel job:', apiError)
      toast.error(userMessage)
      
      reportError(apiError, {
        action: 'cancel_job',
        jobId
      })
      
      throw apiError
    }
  }, [])

  // Cleanup on unmount
  const cleanup = useCallback(() => {
    if (pollIntervalRef.current) {
      clearInterval(pollIntervalRef.current)
      pollIntervalRef.current = null
    }
  }, [])

  return {
    submitExtraction,
    pollJobStatus,
    getJobResults,
    cancelJob,
    cleanup,
    isSubmitting
  }
}