import { describe, it, expect, vi, beforeEach } from 'vitest'
import { renderHook, act, waitFor } from '@testing-library/react'
import axios from 'axios'
import { useExtractionJob } from '../useExtractionJob'

vi.mock('axios')

describe('useExtractionJob', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  describe('submitExtraction', () => {
    it('submits extraction job successfully', async () => {
      const mockResponse = {
        data: {
          jobId: 'test-123',
          status: 'processing',
          createdAt: new Date().toISOString(),
          updatedAt: new Date().toISOString()
        }
      }
      
      vi.mocked(axios.post).mockResolvedValueOnce(mockResponse)
      
      const { result } = renderHook(() => useExtractionJob())
      
      const file = new File(['test'], 'test.png', { type: 'image/png' })
      const gridConfig = { rows: 3, cols: 3, isAutoDetected: false }
      
      let job
      await act(async () => {
        job = await result.current.submitExtraction(file, gridConfig)
      })
      
      expect(job).toEqual(mockResponse.data)
      expect(axios.post).toHaveBeenCalledWith(
        expect.stringContaining('/extractions/'),
        expect.any(FormData),
        expect.any(Object)
      )
    })

    it('handles submission errors', async () => {
      vi.mocked(axios.post).mockRejectedValueOnce(new Error('Network error'))
      
      const { result } = renderHook(() => useExtractionJob())
      
      const file = new File(['test'], 'test.png', { type: 'image/png' })
      const gridConfig = { rows: 3, cols: 3, isAutoDetected: false }
      
      await expect(
        result.current.submitExtraction(file, gridConfig)
      ).rejects.toThrow()
    })
  })

  describe('pollJobStatus', () => {
    it('polls job status until completion', async () => {
      const jobId = 'test-123'
      const onUpdate = vi.fn()
      
      const processingResponse = {
        data: {
          jobId,
          status: 'processing',
          progress: 50
        }
      }
      
      const completedResponse = {
        data: {
          jobId,
          status: 'completed',
          progress: 100
        }
      }
      
      vi.mocked(axios.get)
        .mockResolvedValueOnce(processingResponse)
        .mockResolvedValueOnce(completedResponse)
      
      const { result } = renderHook(() => useExtractionJob())
      
      act(() => {
        result.current.pollJobStatus(jobId, onUpdate)
      })
      
      await waitFor(() => {
        expect(onUpdate).toHaveBeenCalledWith(processingResponse.data)
      })
      
      await waitFor(() => {
        expect(onUpdate).toHaveBeenCalledWith(completedResponse.data)
      }, { timeout: 3000 })
    })

    it('stops polling on job failure', async () => {
      const jobId = 'test-123'
      const onUpdate = vi.fn()
      
      const failedResponse = {
        data: {
          jobId,
          status: 'failed',
          error: 'Extraction failed'
        }
      }
      
      vi.mocked(axios.get).mockResolvedValueOnce(failedResponse)
      
      const { result } = renderHook(() => useExtractionJob())
      
      act(() => {
        result.current.pollJobStatus(jobId, onUpdate)
      })
      
      await waitFor(() => {
        expect(onUpdate).toHaveBeenCalledWith(failedResponse.data)
      })
      
      // Should not poll again
      await new Promise(resolve => setTimeout(resolve, 3000))
      expect(axios.get).toHaveBeenCalledTimes(1)
    })
  })

  describe('getJobResults', () => {
    it('fetches job results successfully', async () => {
      const jobId = 'test-123'
      const mockResults = {
        data: {
          jobId,
          status: 'completed',
          icons: [],
          gridInfo: { rows: 3, cols: 3 }
        }
      }
      
      vi.mocked(axios.get).mockResolvedValueOnce(mockResults)
      
      const { result } = renderHook(() => useExtractionJob())
      
      const results = await result.current.getJobResults(jobId)
      
      expect(results).toEqual(mockResults.data)
      expect(axios.get).toHaveBeenCalledWith(
        expect.stringContaining(`/extractions/${jobId}/results`),
        expect.any(Object)
      )
    })
  })

  describe('cancelJob', () => {
    it('cancels job successfully', async () => {
      const jobId = 'test-123'
      vi.mocked(axios.delete).mockResolvedValueOnce({ data: {} })
      
      const { result } = renderHook(() => useExtractionJob())
      
      await act(async () => {
        await result.current.cancelJob(jobId)
      })
      
      expect(axios.delete).toHaveBeenCalledWith(
        expect.stringContaining(`/extractions/${jobId}`),
        expect.any(Object)
      )
    })
  })
})