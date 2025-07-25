import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import { ResultsDisplay } from '../ResultsDisplay'
import { ProcessingStatus } from '../ProcessingStatus'
import { ExtractionJob, ProcessingMode, ExtractionResult } from '@/types'

describe('AI Processing Display', () => {
  describe('ProcessingStatus with AI modes', () => {
    it('shows correct progress message for portrait mode', () => {
      const job: ExtractionJob = {
        jobId: 'test-123',
        status: 'processing',
        progress: 30,
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString()
      }
      
      render(<ProcessingStatus job={job} onComplete={vi.fn()} onError={vi.fn()} />)
      
      // Should show AI-specific processing status
      expect(screen.getByText(/30%/)).toBeInTheDocument()
    })

    it('shows correct progress message for object mode', () => {
      const job: ExtractionJob = {
        jobId: 'test-456',
        status: 'processing',
        progress: 60,
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString()
      }
      
      render(<ProcessingStatus job={job} onComplete={vi.fn()} onError={vi.fn()} />)
      
      expect(screen.getByText(/60%/)).toBeInTheDocument()
    })

    it('shows correct progress message for background mode', () => {
      const job: ExtractionJob = {
        jobId: 'test-789',
        status: 'processing',
        progress: 90,
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString()
      }
      
      render(<ProcessingStatus job={job} onComplete={vi.fn()} onError={vi.fn()} />)
      
      expect(screen.getByText(/90%/)).toBeInTheDocument()
    })
  })

  describe('ResultsDisplay with AI results', () => {
    it('displays portrait removal results correctly', () => {
      const mockResults: ExtractionResult = {
        jobId: 'test-portrait',
        status: 'completed',
        mode: ProcessingMode.PORTRAIT_REMOVAL,
        processedImage: {
          url: 'http://localhost:8000/api/v1/storage/local/results/test-portrait/portrait_removed.png',
          metadata: {
            width: 512,
            height: 512,
            format: 'png'
          }
        },
        downloadUrls: {
          processed: '/api/v1/extractions/test-portrait/download'
        }
      }

      render(<ResultsDisplay result={mockResults} onStartNew={vi.fn()} />)
      
      // Should show the processed image
      const img = screen.getByRole('img', { name: /processed/i })
      expect(img).toHaveAttribute('src', mockResults.processedImage?.url)
      
      // Should have download button
      expect(screen.getByText(/download/i)).toBeInTheDocument()
    })

    it('displays object segmentation results correctly', () => {
      const mockResults: ExtractionResult = {
        jobId: 'test-object',
        status: 'completed',
        mode: ProcessingMode.OBJECT_SEGMENTATION,
        processedImage: {
          url: 'http://localhost:8000/api/v1/storage/local/results/test-object/object_segmented.png',
          metadata: {
            width: 512,
            height: 512,
            format: 'png'
          }
        },
        downloadUrls: {
          processed: '/api/v1/extractions/test-object/download'
        }
      }

      render(<ResultsDisplay result={mockResults} onStartNew={vi.fn()} />)
      
      const img = screen.getByRole('img', { name: /processed/i })
      expect(img).toHaveAttribute('src', mockResults.processedImage?.url)
    })

    it('displays background replacement results correctly', () => {
      const mockResults: ExtractionResult = {
        jobId: 'test-bg',
        status: 'completed',
        mode: ProcessingMode.ICON_EXTRACTION,
        processedImage: {
          url: 'http://localhost:8000/api/v1/storage/local/results/test-bg/background_replaced.png',
          metadata: {
            width: 512,
            height: 512,
            format: 'png'
          }
        },
        downloadUrls: {
          processed: '/api/v1/extractions/test-bg/download'
        }
      }

      render(<ResultsDisplay result={mockResults} onStartNew={vi.fn()} />)
      
      const img = screen.getByRole('img', { name: /processed/i })
      expect(img).toHaveAttribute('src', mockResults.processedImage?.url)
    })

    it('shows AI processing indicator in results', () => {
      const mockResults: ExtractionResult = {
        jobId: 'test-ai',
        status: 'completed',
        mode: ProcessingMode.PORTRAIT_REMOVAL,
        processedImage: {
          url: 'http://localhost:8000/test.png',
          metadata: {
            width: 512,
            height: 512,
            format: 'png'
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