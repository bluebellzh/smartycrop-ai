import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import { BackgroundSelector } from '../BackgroundSelector'

describe('BackgroundSelector', () => {
  const mockOnChange = vi.fn()

  beforeEach(() => {
    mockOnChange.mockClear()
  })

  it('renders preset color options', () => {
    render(<BackgroundSelector selected={{ type: 'color', value: '#FFFFFF' }} onChange={mockOnChange} />)
    
    expect(screen.getByText('background.presets.white')).toBeInTheDocument()
    expect(screen.getByText('background.presets.blue')).toBeInTheDocument()
    expect(screen.getByText('background.presets.red')).toBeInTheDocument()
    expect(screen.getByText('background.presets.gray')).toBeInTheDocument()
  })

  it('highlights the selected color', () => {
    render(<BackgroundSelector selected={{ type: 'color', value: '#438EDB' }} onChange={mockOnChange} />)
    
    const blueButton = screen.getByText('background.presets.blue').closest('button')
    expect(blueButton).toHaveClass('border-primary')
  })

  it('calls onChange when a preset is clicked', () => {
    render(<BackgroundSelector selected={{ type: 'color', value: '#FFFFFF' }} onChange={mockOnChange} />)
    
    const redButton = screen.getByText('background.presets.red').closest('button')
    fireEvent.click(redButton!)
    
    expect(mockOnChange).toHaveBeenCalledWith({ type: 'color', value: '#C41E3A' })
  })

  it('shows/hides custom color picker', () => {
    render(<BackgroundSelector selected={{ type: 'color', value: '#FFFFFF' }} onChange={mockOnChange} />)
    
    expect(screen.queryByDisplayValue('#FFFFFF')).not.toBeInTheDocument()
    
    const toggleButton = screen.getByText('Show Custom Color Picker')
    fireEvent.click(toggleButton)
    
    expect(screen.getByDisplayValue('#FFFFFF')).toBeInTheDocument()
    expect(screen.getByText('background.hidePicker')).toBeInTheDocument()
  })

  it('updates custom color when input changes', () => {
    render(<BackgroundSelector selected={{ type: 'color', value: '#FFFFFF' }} onChange={mockOnChange} />)
    
    const toggleButton = screen.getByText('Show Custom Color Picker')
    fireEvent.click(toggleButton)
    
    const colorInput = screen.getByDisplayValue('#FFFFFF')
    fireEvent.change(colorInput, { target: { value: '#FF0000' } })
    
    expect(mockOnChange).toHaveBeenCalledWith({ type: 'color', value: '#FF0000' })
  })

  it('displays current selection', () => {
    render(<BackgroundSelector selected={{ type: 'color', value: '#A8A8A8' }} onChange={mockOnChange} />)
    
    expect(screen.getByText('#A8A8A8')).toBeInTheDocument()
  })
})