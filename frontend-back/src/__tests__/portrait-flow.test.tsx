import { describe, it, expect, vi } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import App from '../App'

// Mock axios for successful flow
vi.mock('axios', () => ({
  default: {
    post: vi.fn(() => Promise.resolve({ 
      data: { 
        jobId: 'test-job-123',
        status: 'processing',
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString()
      }
    })),
    get: vi.fn(() => Promise.resolve({
      data: {
        jobId: 'test-job-123',
        status: 'completed',
        progress: 100
      }
    })),
    delete: vi.fn(() => Promise.resolve({}))
  }
}))

// Mock WebSocket
vi.mock('@/hooks/useWebSocket', () => ({
  useWebSocket: () => ({
    isConnected: true,
    subscribeToJob: vi.fn(),
    unsubscribeFromJob: vi.fn()
  })
}))

describe('Portrait Removal Flow', () => {
  it('completes portrait removal workflow without configuration step', async () => {
    const user = userEvent.setup()
    render(<App />)

    // Step 1: We start on mode selection
    const modeTitle = screen.getByRole('heading', { name: 'Select Processing Mode' })
    expect(modeTitle).toBeInTheDocument()

    // Click Portrait Removal
    const portraitButton = screen.getByText('Portrait Removal').closest('button')
    expect(portraitButton).toBeInTheDocument()
    await user.click(portraitButton!)

    // Step 2: Should be on upload step
    await waitFor(() => {
      const uploadTitle = screen.getByRole('heading', { level: 3, name: 'Upload Image' })
      expect(uploadTitle).toBeInTheDocument()
    })

    // Upload a file
    const file = new File(['test'], 'portrait.jpg', { type: 'image/jpeg' })
    const input = document.querySelector('input[type="file"]') as HTMLInputElement
    expect(input).toBeInTheDocument()
    
    await user.upload(input, file)

    // Step 3: Should go directly to processing (no configuration)
    await waitFor(() => {
      // Look for processing status component
      const processingText = screen.getByText('Processing Your Image')
      expect(processingText).toBeInTheDocument()
    }, { timeout: 5000 })

    // Verify no grid configuration is shown
    expect(screen.queryByText('Configure Grid')).not.toBeInTheDocument()
    expect(screen.queryByText('Select Background Color')).not.toBeInTheDocument()

    // Verify step indicators show only 4 steps
    const stepNumbers = screen.getAllByText(/^[1-4]$/).filter(el => 
      el.className.includes('rounded-full')
    )
    expect(stepNumbers).toHaveLength(4)
  })

  it('shows correct step progression for portrait mode', async () => {
    const user = userEvent.setup()
    render(<App />)

    // Select Portrait Removal
    const portraitButton = screen.getByText('Portrait Removal').closest('button')
    await user.click(portraitButton!)

    // Check active step indicator
    await waitFor(() => {
      // Step 2 should be active (Upload)
      const activeStep = document.querySelector('.bg-primary.text-primary-foreground')
      expect(activeStep?.textContent).toBe('2')
    })

    // Upload file
    const file = new File(['test'], 'portrait.jpg', { type: 'image/jpeg' })
    const input = document.querySelector('input[type="file"]') as HTMLInputElement
    await user.upload(input, file)

    // Check processing step is active
    await waitFor(() => {
      const activeStep = document.querySelector('.bg-primary.text-primary-foreground')
      expect(activeStep?.textContent).toBe('3')
    })
  })
})