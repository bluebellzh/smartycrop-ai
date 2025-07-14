import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { ImageUploader } from '../ImageUploader'

describe('ImageUploader', () => {
  const mockOnImageSelect = vi.fn()

  beforeEach(() => {
    mockOnImageSelect.mockClear()
  })

  it('renders upload interface', () => {
    render(<ImageUploader onImageSelect={mockOnImageSelect} />)
    
    expect(screen.getByText('Upload an image')).toBeInTheDocument()
    expect(screen.getByText(/drag and drop your icon grid image/i)).toBeInTheDocument()
  })

  it('accepts valid image files', async () => {
    render(<ImageUploader onImageSelect={mockOnImageSelect} />)
    
    const file = new File(['test'], 'test.png', { type: 'image/png' })
    const input = screen.getByRole('button', { hidden: true }) as HTMLInputElement
    
    await userEvent.upload(input, file)
    
    await waitFor(() => {
      expect(mockOnImageSelect).toHaveBeenCalledWith(
        expect.any(File),
        expect.stringContaining('data:')
      )
    })
  })

  it('shows preview after upload', async () => {
    render(<ImageUploader onImageSelect={mockOnImageSelect} />)
    
    const file = new File(['test'], 'test.png', { type: 'image/png' })
    const input = screen.getByRole('button', { hidden: true }) as HTMLInputElement
    
    await userEvent.upload(input, file)
    
    await waitFor(() => {
      expect(screen.getByText('test.png')).toBeInTheDocument()
      expect(screen.getByText('Image uploaded successfully')).toBeInTheDocument()
      expect(screen.getByAltText('Preview')).toBeInTheDocument()
    })
  })

  it('allows clearing uploaded image', async () => {
    render(<ImageUploader onImageSelect={mockOnImageSelect} />)
    
    const file = new File(['test'], 'test.png', { type: 'image/png' })
    const input = screen.getByRole('button', { hidden: true }) as HTMLInputElement
    
    await userEvent.upload(input, file)
    
    await waitFor(() => {
      expect(screen.getByText('test.png')).toBeInTheDocument()
    })
    
    const clearButton = screen.getByRole('button', { name: /upload a different image/i })
    await userEvent.click(clearButton)
    
    expect(screen.getByText('Upload an image')).toBeInTheDocument()
    expect(screen.queryByText('test.png')).not.toBeInTheDocument()
  })

  it('shows error for rejected files', async () => {
    render(<ImageUploader onImageSelect={mockOnImageSelect} />)
    
    const file = new File(['test'], 'test.txt', { type: 'text/plain' })
    const input = screen.getByRole('button', { hidden: true }) as HTMLInputElement
    
    await userEvent.upload(input, file)
    
    await waitFor(() => {
      expect(screen.getByText('Upload failed')).toBeInTheDocument()
    })
  })

  it('handles drag and drop', async () => {
    render(<ImageUploader onImageSelect={mockOnImageSelect} />)
    
    const dropzone = screen.getByText('Upload an image').closest('div')!
    const file = new File(['test'], 'test.png', { type: 'image/png' })
    
    fireEvent.dragEnter(dropzone, {
      dataTransfer: {
        files: [file],
        types: ['Files']
      }
    })
    
    expect(screen.getByText('Drop your image here')).toBeInTheDocument()
    
    fireEvent.drop(dropzone, {
      dataTransfer: {
        files: [file]
      }
    })
    
    await waitFor(() => {
      expect(mockOnImageSelect).toHaveBeenCalled()
    })
  })
})