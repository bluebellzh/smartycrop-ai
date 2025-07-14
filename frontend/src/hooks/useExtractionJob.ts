import { useState, useCallback, useRef } from 'react'
import axios from 'axios'
import toast from 'react-hot-toast'
import { config } from '@/lib/config'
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
    mode: ProcessingMode = ProcessingMode.ICON_EXTRACTION,
    backgroundColor?: string
  ): Promise<ExtractionJob> => {
    setIsSubmitting(true)
    
    try {
      const formData = new FormData()
      formData.append('file', file)
      
      // Add processing mode (commented out until backend supports it)
      // formData.append('mode', mode)
      
      // Send grid configuration for icon mode
      if (mode === ProcessingMode.ICON_EXTRACTION) {
        formData.append('grid_rows', gridConfig.rows.toString())
        formData.append('grid_cols', gridConfig.cols.toString())
        
        // Include custom grid lines if they exist
        if (gridConfig.customGridLines) {
          formData.append('custom_grid_lines', JSON.stringify(gridConfig.customGridLines))
        }
      }
      
      // Send background color for background replacement mode
      if (mode === ProcessingMode.BACKGROUND_REPLACE && backgroundColor) {
        formData.append('background_color', backgroundColor)
      }
      
      formData.append('export_formats', 'png,svg')

      const response = await axios.post<ExtractionJob>(
        `${config.apiBaseUrl}/extractions/`,
        formData,
        {
          headers: {
            // Let axios set the Content-Type for multipart/form-data
            ...(config.apiKey && { 'X-API-Key': config.apiKey })
          }
        }
      )

      toast.success('Extraction job submitted successfully')
      return response.data
    } catch (error) {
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
  }, [])

  const pollJobStatus = useCallback((
    jobId: string,
    onUpdate: (job: ExtractionJob) => void
  ) => {
    // Store the callback for WebSocket updates
    jobUpdateCallbackRef.current = onUpdate

    // Try to use WebSocket first, fall back to polling
    if (wsConnected) {
      console.log('Using WebSocket for real-time updates')
      subscribeToJob(jobId)
    } else {
      console.log('WebSocket not available, using polling')
    }

    // Always start polling as backup, but with longer interval if WebSocket is available
    const pollInterval = wsConnected ? 10000 : 2000 // 10s with WS, 2s without

    // Clear any existing polling
    if (pollIntervalRef.current) {
      clearInterval(pollIntervalRef.current)
    }

    pollIntervalRef.current = setInterval(async () => {
      try {
        const response = await axios.get<ExtractionJob>(
          `${config.apiBaseUrl}/extractions/${jobId}`,
          {
            headers: {
              ...(config.apiKey && { 'X-API-Key': config.apiKey })
            }
          }
        )

        console.log('Poll response:', response.data)
        onUpdate(response.data)

        // Stop polling if job is complete or failed
        if (response.data.status === 'completed' || response.data.status === 'failed') {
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
      const response = await axios.get<ExtractionResult>(
        `${config.apiBaseUrl}/extractions/${jobId}/results`,
        {
          headers: {
            ...(config.apiKey && { 'X-API-Key': config.apiKey })
          }
        }
      )

      return response.data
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
      await axios.delete(`${config.apiBaseUrl}/extractions/${jobId}`, {
        headers: {
          ...(config.apiKey && { 'X-API-Key': config.apiKey })
        }
      })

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