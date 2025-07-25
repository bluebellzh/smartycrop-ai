import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import App from '../App'

describe('Feature Verification Tests', () => {
  it('renders the application title', () => {
    render(<App />)
    expect(screen.getByText('Icon Extractor Pro')).toBeInTheDocument()
  })

  it('shows all four processing modes', () => {
    render(<App />)
    
    expect(screen.getByText('Icon Extract')).toBeInTheDocument()
    expect(screen.getByText('Portrait Removal')).toBeInTheDocument()
    expect(screen.getByText('Object Segmentation')).toBeInTheDocument()
    expect(screen.getByText('Background Replace')).toBeInTheDocument()
  })

  it('has language switcher in header', () => {
    render(<App />)
    
    const langButton = screen.getByRole('button', { name: /English/i })
    expect(langButton).toBeInTheDocument()
  })

  it('shows correct steps for Portrait Removal mode', async () => {
    const user = userEvent.setup()
    render(<App />)
    
    // Select Portrait Removal
    const portraitButton = screen.getByText('Portrait Removal').closest('button')
    await user.click(portraitButton!)
    
    // Should show only 4 steps (no Configure step)
    const steps = screen.getAllByText(/^[1-5]$/)
    expect(steps).toHaveLength(4)
    
    // Verify step labels
    expect(screen.getByText('Upload Image')).toBeInTheDocument()
    expect(screen.queryByText('Configure Grid')).not.toBeInTheDocument()
    expect(screen.queryByText('Select Background Color')).not.toBeInTheDocument()
  })

  it('shows correct steps for Background Replace mode', async () => {
    const user = userEvent.setup()
    render(<App />)
    
    // Select Background Replace
    const bgButton = screen.getByText('Background Replace').closest('button')
    await user.click(bgButton!)
    
    // Should show all 5 steps
    const steps = screen.getAllByText(/^[1-5]$/)
    expect(steps).toHaveLength(5)
    
    // Upload a file
    const file = new File(['test'], 'test.jpg', { type: 'image/jpeg' })
    const input = document.querySelector('input[type="file"]') as HTMLInputElement
    await user.upload(input, file)
    
    // Should show background selector
    await screen.findByText('Select Background Color')
    expect(screen.getByText('White')).toBeInTheDocument()
    expect(screen.getByText('Blue')).toBeInTheDocument()
    expect(screen.getByText('Red')).toBeInTheDocument()
    expect(screen.getByText('Gray')).toBeInTheDocument()
  })

  it('shows correct steps for Icon Extract mode', async () => {
    const user = userEvent.setup()
    render(<App />)
    
    // Select Icon Extract
    const iconButton = screen.getByText('Icon Extract').closest('button')
    await user.click(iconButton!)
    
    // Should show all 5 steps
    const steps = screen.getAllByText(/^[1-5]$/)
    expect(steps).toHaveLength(5)
    
    // Upload a file
    const file = new File(['test'], 'test.png', { type: 'image/png' })
    const input = document.querySelector('input[type="file"]') as HTMLInputElement
    await user.upload(input, file)
    
    // Should show grid configuration
    await screen.findByText('Configure Grid')
  })

  it('navigation works correctly', async () => {
    const user = userEvent.setup()
    render(<App />)
    
    // Go to Icon Extract mode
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