import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { ImageUploader } from '../ImageUploader'

describe('ImageUploader', () => {
  const mockOnImageSelect = vi.fn()
  const mockOnBack = vi.fn()

  beforeEach(() => {
    mockOnImageSelect.mockClear()
    mockOnBack.mockClear()
  })

  it('renders upload area', () => {
    render(<ImageUploader onImageSelect={mockOnImageSelect} />)
    
    expect(screen.getByText('Upload Image')).toBeInTheDocument()
    expect(screen.getByText('upload.clickSelect')).toBeInTheDocument()
  })

  it('shows back button when onBack is provided', () => {
    render(<ImageUploader onImageSelect={mockOnImageSelect} onBack={mockOnBack} />)
    
    expect(screen.getByText('buttons.back')).toBeInTheDocument()
  })

  it('handles file upload', async () => {
    const user = userEvent.setup()
    render(<ImageUploader onImageSelect={mockOnImageSelect} />)
    
    const file = new File(['test'], 'test.png', { type: 'image/png' })
    const input = document.querySelector('input[type="file"]') as HTMLInputElement
    
    await user.upload(input, file)
    
    await waitFor(() => {
      expect(mockOnImageSelect).toHaveBeenCalledWith(
        file,
        expect.stringContaining('data:')
      )
    })
  })

  it('shows preview after upload', async () => {
    const user = userEvent.setup()
    render(<ImageUploader onImageSelect={mockOnImageSelect} />)
    
    const file = new File(['test'], 'test.png', { type: 'image/png' })
    const input = document.querySelector('input[type="file"]') as HTMLInputElement
    
    await user.upload(input, file)
    
    await waitFor(() => {
      expect(screen.getByText('test.png')).toBeInTheDocument()
      expect(screen.getByAltText('Preview')).toBeInTheDocument()
    })
  })

  it('supports drag and drop', async () => {
    render(<ImageUploader onImageSelect={mockOnImageSelect} />)
    
    const dropzone = screen.getByText('upload.title').closest('div')
    const file = new File(['test'], 'test.png', { type: 'image/png' })
    
    fireEvent.dragEnter(dropzone!, {
      dataTransfer: {
        files: [file],
        types: ['Files']
      }
    })
    
    fireEvent.drop(dropzone!, {
      dataTransfer: {
        files: [file],
        types: ['Files']
      }
    })
    
    await waitFor(() => {
      expect(mockOnImageSelect).toHaveBeenCalled()
    })
  })

  it('shows error for invalid file types', async () => {
    const user = userEvent.setup()
    render(<ImageUploader onImageSelect={mockOnImageSelect} />)
    
    const file = new File(['test'], 'test.txt', { type: 'text/plain' })
    const input = document.querySelector('input[type="file"]') as HTMLInputElement
    
    await user.upload(input, file)
    
    await waitFor(() => {
      expect(screen.getByText('errors.uploadFailed')).toBeInTheDocument()
    })
  })

  it('allows clearing uploaded image', async () => {
    const user = userEvent.setup()
    render(<ImageUploader onImageSelect={mockOnImageSelect} />)
    
    const file = new File(['test'], 'test.png', { type: 'image/png' })
    const input = document.querySelector('input[type="file"]') as HTMLInputElement
    
    await user.upload(input, file)
    
    await waitFor(() => {
      expect(screen.getByText('test.png')).toBeInTheDocument()
    })
    
    const clearButton = screen.getByText('buttons.startNew')
    await user.click(clearButton)
    
    expect(screen.getByText('Upload Image')).toBeInTheDocument()
  })
})