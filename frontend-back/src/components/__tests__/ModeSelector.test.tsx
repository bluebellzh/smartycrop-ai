import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import { ModeSelector } from '../ModeSelector'
import { ProcessingMode } from '@/types'

describe('ModeSelector', () => {
  const mockOnChange = vi.fn()

  beforeEach(() => {
    mockOnChange.mockClear()
  })

  it('renders all processing modes', () => {
    render(<ModeSelector mode={ProcessingMode.ICON_EXTRACTION} onChange={mockOnChange} />)
    
    expect(screen.getByText('Icon Extract')).toBeInTheDocument()
    expect(screen.getByText('Portrait Removal')).toBeInTheDocument()
    expect(screen.getByText('Object Segmentation')).toBeInTheDocument()
    expect(screen.getByText('Background Replace')).toBeInTheDocument()
  })

  it('highlights the selected mode', () => {
    render(<ModeSelector mode={ProcessingMode.PORTRAIT_REMOVAL} onChange={mockOnChange} />)
    
    const portraitButton = screen.getByText('Portrait Removal').closest('button')
    expect(portraitButton).toHaveClass('border-primary')
  })

  it('calls onChange when a mode is clicked', () => {
    render(<ModeSelector mode={ProcessingMode.ICON_EXTRACTION} onChange={mockOnChange} />)
    
    const objectButton = screen.getByText('Object Segmentation').closest('button')
    fireEvent.click(objectButton!)
    
    expect(mockOnChange).toHaveBeenCalledWith(ProcessingMode.OBJECT_SEGMENTATION)
  })

  it('shows description on desktop', () => {
    render(<ModeSelector mode={ProcessingMode.ICON_EXTRACTION} onChange={mockOnChange} />)
    
    expect(screen.getByText('Extract icons from grid layouts')).toBeInTheDocument()
    expect(screen.getByText('Remove background from portraits')).toBeInTheDocument()
  })

  it('shows pulse animation on active mode', () => {
    render(<ModeSelector mode={ProcessingMode.PORTRAIT_REMOVAL} onChange={mockOnChange} />)
    
    const portraitButton = screen.getByText('Portrait Removal').closest('button')
    const pulseIndicator = portraitButton?.querySelector('.animate-pulse')
    
    expect(pulseIndicator).toBeInTheDocument()
  })
})