import { describe, it, expect, vi, beforeEach } from 'vitest'
import { vi as viGlobal } from 'vitest'
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useTranslation } from 'react-i18next'
import App from '../App'
import { ProcessingMode } from '@/types'
import axios from 'axios'

// Mock axios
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

describe('App Integration Tests', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  describe('Icon Extraction Flow', () => {
    it('completes full icon extraction workflow', async () => {
      const user = userEvent.setup()
      render(<App />)

      // Step 1: Select Icon Extract mode
      expect(screen.getByRole('heading', { name: 'Select Processing Mode' })).toBeInTheDocument()
      const iconModeButton = screen.getByText('Icon Extract').closest('button')
      await user.click(iconModeButton!)

      // Step 2: Upload image
      expect(screen.getByText('Upload Image')).toBeInTheDocument()
      
      // Create a mock file
      const file = new File(['test'], 'test.png', { type: 'image/png' })
      const input = document.querySelector('input[type="file"]') as HTMLInputElement
      
      await user.upload(input, file)

      // Step 3: Configure grid
      await waitFor(() => {
        expect(screen.getByText('Configure Grid')).toBeInTheDocument()
      })

      // Click continue
      const continueButton = screen.getByText('Continue')
      await user.click(continueButton)

      // Step 4: Processing
      await waitFor(() => {
        expect(screen.getByText('Processing Your Image')).toBeInTheDocument()
      })
    })
  })

  describe('Portrait Removal Flow', () => {
    it('skips configuration step for portrait mode', async () => {
      const user = userEvent.setup()
      render(<App />)

      // Step 1: Select Portrait mode
      const portraitButton = screen.getByText('Portrait Removal').closest('button')
      await user.click(portraitButton!)

      // Step 2: Upload image
      const file = new File(['test'], 'portrait.jpg', { type: 'image/jpeg' })
      const input = document.querySelector('input[type="file"]') as HTMLInputElement
      
      await user.upload(input, file)

      // Should go directly to processing
      await waitFor(() => {
        expect(screen.getByText('Processing Your Image')).toBeInTheDocument()
      })

      // Should not show grid configuration
      expect(screen.queryByText('Configure Grid')).not.toBeInTheDocument()
    })
  })

  describe('Background Replace Flow', () => {
    it('shows background color selector', async () => {
      const user = userEvent.setup()
      render(<App />)

      // Step 1: Select Background Replace mode
      const bgButton = screen.getByText('Background Replace').closest('button')
      await user.click(bgButton!)

      // Step 2: Upload image
      const file = new File(['test'], 'photo.jpg', { type: 'image/jpeg' })
      const input = document.querySelector('input[type="file"]') as HTMLInputElement
      
      await user.upload(input, file)

      // Step 3: Should show background selector
      await waitFor(() => {
        expect(screen.getByText('Select Background Color')).toBeInTheDocument()
      })

      // Select a color
      const blueButton = screen.getByText('Blue').closest('button')
      await user.click(blueButton!)

      // Continue
      const continueButton = screen.getByText('Continue')
      await user.click(continueButton)

      // Should proceed to processing
      await waitFor(() => {
        expect(screen.getByText('Processing Your Image')).toBeInTheDocument()
      })
    })
  })

  describe('Navigation', () => {
    it('allows going back through steps', async () => {
      const user = userEvent.setup()
      render(<App />)

      // Go to upload
      const iconButton = screen.getByText('Icon Extract').closest('button')
      await user.click(iconButton!)

      // Should be on upload step
      expect(screen.getByText('Upload Image')).toBeInTheDocument()

      // Go back
      const backButton = screen.getByText('Back')
      await user.click(backButton)

      // Should be back on mode selection
      expect(screen.getByRole('heading', { name: 'Select Processing Mode' })).toBeInTheDocument()
    })
  })

  describe('Language Switching', () => {
    it('switches language when selected', async () => {
      const user = userEvent.setup()
      const mockChangeLanguage = vi.fn()
      
      vi.mocked(useTranslation as any).mockReturnValue({
        t: (key: string) => key,
        i18n: {
          changeLanguage: mockChangeLanguage,
          language: 'en'
        }
      })

      render(<App />)

      // Click language switcher
      const langButton = screen.getByRole('button', { name: /English/i })
      await user.click(langButton)

      // Select Chinese
      const zhOption = screen.getByText('中文')
      await user.click(zhOption)

      expect(mockChangeLanguage).toHaveBeenCalledWith('zh')
    })
  })

  describe('Error Handling', () => {
    it('shows error when upload fails', async () => {
      const user = userEvent.setup()
      
      // Mock axios to fail
      const axiosMock = vi.mocked(axios)
      axiosMock.post.mockRejectedValueOnce(new Error('Upload failed'))

      render(<App />)

      // Select mode and upload
      const iconButton = screen.getByText('Icon Extract').closest('button')
      await user.click(iconButton!)

      const file = new File(['test'], 'test.png', { type: 'image/png' })
      const input = document.querySelector('input[type="file"]') as HTMLInputElement
      
      await user.upload(input, file)

      // Try to continue (should fail)
      await waitFor(() => {
        const continueButton = screen.getByText('buttons.continue')
        user.click(continueButton)
      })

      // Should show error toast
      await waitFor(() => {
        expect(screen.getByText('Processing failed')).toBeInTheDocument()
      })
    })
  })
})