import { describe, it, expect, vi } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'
import { ProcessingStatus } from '../ProcessingStatus'
import type { ExtractionJob } from '@/types'

describe('ProcessingStatus', () => {
  const mockOnComplete = vi.fn()
  const mockOnError = vi.fn()

  beforeEach(() => {
    mockOnComplete.mockClear()
    mockOnError.mockClear()
  })

  const createJob = (status: string, progress?: number): ExtractionJob => ({
    jobId: 'test-123',
    status: status as any,
    progress,
    createdAt: new Date().toISOString(),
    updatedAt: new Date().toISOString()
  })

  it('shows pending status', () => {
    const job = createJob('pending')
    render(
      <ProcessingStatus 
        job={job} 
        onComplete={mockOnComplete} 
        onError={mockOnError} 
      />
    )
    
    expect(screen.getByText('Your job is queued for processing...')).toBeInTheDocument()
    expect(screen.getByText(/Your request has been received/)).toBeInTheDocument()
  })

  it('shows processing status with progress', () => {
    const job = createJob('processing', 45)
    render(
      <ProcessingStatus 
        job={job} 
        onComplete={mockOnComplete} 
        onError={mockOnError} 
      />
    )
    
    expect(screen.getByText('Extracting icons from your image...')).toBeInTheDocument()
    expect(screen.getByText('45%')).toBeInTheDocument()
  })

  it('shows processing steps based on progress', () => {
    const job = createJob('processing', 75)
    render(
      <ProcessingStatus 
        job={job} 
        onComplete={mockOnComplete} 
        onError={mockOnError} 
      />
    )
    
    expect(screen.getByText('Analyzing image structure')).toBeInTheDocument()
    expect(screen.getByText('Detecting grid layout')).toBeInTheDocument()
    expect(screen.getByText('Extracting individual icons')).toBeInTheDocument()
  })

  it('calls onComplete when job completes', async () => {
    const job = createJob('completed', 100)
    render(
      <ProcessingStatus 
        job={job} 
        onComplete={mockOnComplete} 
        onError={mockOnError} 
      />
    )
    
    expect(screen.getByText('Icons extracted successfully!')).toBeInTheDocument()
    await waitFor(() => {
      expect(mockOnComplete).toHaveBeenCalled()
    })
  })

  it('calls onError when job fails', async () => {
    const job = { ...createJob('failed'), error: 'Test error message' }
    render(
      <ProcessingStatus 
        job={job} 
        onComplete={mockOnComplete} 
        onError={mockOnError} 
      />
    )
    
    expect(screen.getByText('Failed to extract icons')).toBeInTheDocument()
    expect(screen.getByText('Test error message')).toBeInTheDocument()
    await waitFor(() => {
      expect(mockOnError).toHaveBeenCalled()
    })
  })

  it('shows elapsed time', async () => {
    const job = createJob('processing', 50)
    render(
      <ProcessingStatus 
        job={job} 
        onComplete={mockOnComplete} 
        onError={mockOnError} 
      />
    )
    
    expect(screen.getByText('Time elapsed: 0:00')).toBeInTheDocument()
    
    await waitFor(() => {
      expect(screen.getByText('Time elapsed: 0:01')).toBeInTheDocument()
    }, { timeout: 1500 })
  })

  it('displays job ID', () => {
    const job = createJob('processing')
    render(
      <ProcessingStatus 
        job={job} 
        onComplete={mockOnComplete} 
        onError={mockOnError} 
      />
    )
    
    expect(screen.getByText('Job ID: test-123')).toBeInTheDocument()
  })
})