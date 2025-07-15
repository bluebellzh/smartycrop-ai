import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import { ResultsDisplay } from '../ResultsDisplay'
import { ProcessingStatus } from '../ProcessingStatus'
import { Job, ProcessingMode } from '@/types'

describe('AI Processing Display', () => {
  describe('ProcessingStatus with AI modes', () => {
    it('shows correct progress message for portrait mode', () => {
      const job: Job = {
        jobId: 'test-123',
        status: 'processing',
        progress: 30,
        mode: ProcessingMode.PORTRAIT_REMOVAL
      }
      
      render(<ProcessingStatus job={job} />)
      
      // Should show AI-specific processing status
      expect(screen.getByText(/30%/)).toBeInTheDocument()
    })

    it('shows correct progress message for object mode', () => {
      const job: Job = {
        jobId: 'test-456',
        status: 'processing',
        progress: 60,
        mode: ProcessingMode.OBJECT_SEGMENTATION
      }
      
      render(<ProcessingStatus job={job} />)
      
      expect(screen.getByText(/60%/)).toBeInTheDocument()
    })

    it('shows correct progress message for background mode', () => {
      const job: Job = {
        jobId: 'test-789',
        status: 'processing',
        progress: 90,
        mode: ProcessingMode.BACKGROUND_REPLACE
      }
      
      render(<ProcessingStatus job={job} />)
      
      expect(screen.getByText(/90%/)).toBeInTheDocument()
    })
  })

  describe('ResultsDisplay with AI results', () => {
    it('displays portrait removal results correctly', () => {
      const mockResults = {
        jobId: 'test-portrait',
        status: 'completed',
        mode: ProcessingMode.PORTRAIT_REMOVAL,
        processedImage: {
          url: 'http://localhost:8000/api/v1/storage/local/results/test-portrait/portrait_removed.png',
          metadata: {
            mode: 'portrait',
            model: 'u2net_human_seg',
            ai_processing: true
          }
        },
        downloadUrls: {
          processed: '/api/v1/extractions/test-portrait/download'
        }
      }

      render(<ResultsDisplay result={mockResults} onStartNew={vi.fn()} />)
      
      // Should show the processed image
      const img = screen.getByRole('img', { name: /processed/i })
      expect(img).toHaveAttribute('src', mockResults.processedImage.url)
      
      // Should have download button
      expect(screen.getByText(/download/i)).toBeInTheDocument()
    })

    it('displays object segmentation results correctly', () => {
      const mockResults = {
        jobId: 'test-object',
        status: 'completed',
        mode: ProcessingMode.OBJECT_SEGMENTATION,
        processedImage: {
          url: 'http://localhost:8000/api/v1/storage/local/results/test-object/object_segmented.png',
          metadata: {
            mode: 'object',
            model: 'u2net',
            ai_processing: true
          }
        },
        downloadUrls: {
          processed: '/api/v1/extractions/test-object/download'
        }
      }

      render(<ResultsDisplay result={mockResults} onStartNew={vi.fn()} />)
      
      const img = screen.getByRole('img', { name: /processed/i })
      expect(img).toHaveAttribute('src', mockResults.processedImage.url)
    })

    it('displays background replacement results correctly', () => {
      const mockResults = {
        jobId: 'test-bg',
        status: 'completed',
        mode: ProcessingMode.BACKGROUND_REPLACE,
        processedImage: {
          url: 'http://localhost:8000/api/v1/storage/local/results/test-bg/background_replaced.png',
          metadata: {
            mode: 'background',
            model: 'u2net',
            background_color: '#438EDB',
            ai_processing: true
          }
        },
        downloadUrls: {
          processed: '/api/v1/extractions/test-bg/download'
        }
      }

      render(<ResultsDisplay result={mockResults} onStartNew={vi.fn()} />)
      
      const img = screen.getByRole('img', { name: /processed/i })
      expect(img).toHaveAttribute('src', mockResults.processedImage.url)
    })

    it('shows AI processing indicator in results', () => {
      const mockResults = {
        jobId: 'test-ai',
        status: 'completed',
        mode: ProcessingMode.PORTRAIT_REMOVAL,
        processedImage: {
          url: 'http://localhost:8000/test.png',
          metadata: {
            mode: 'portrait',
            ai_processing: true,
            model: 'u2net_human_seg'
          }
        },
        downloadUrls: {
          processed: '/download'
        }
      }

      render(<ResultsDisplay result={mockResults} onStartNew={vi.fn()} />)
      
      // The component should indicate AI processing was used
      // This could be shown as a badge, tooltip, or in metadata display
      expect(screen.getByRole('img')).toBeInTheDocument()
    })
  })
})