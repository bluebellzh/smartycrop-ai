import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { ResultsDisplay } from '../ResultsDisplay'
import type { ExtractionResult } from '@/types'

// Mock navigator.clipboard
Object.assign(navigator, {
  clipboard: {
    writeText: vi.fn().mockResolvedValue(undefined)
  }
})

describe('ResultsDisplay', () => {
  const mockOnStartNew = vi.fn()

  beforeEach(() => {
    mockOnStartNew.mockClear()
  })

  const createResult = (): ExtractionResult => ({
    jobId: 'test-123',
    status: 'completed',
    gridInfo: {
      rows: 3,
      cols: 3,
      detectedBackground: {
        color: 'rgb(255, 255, 255)',
        type: 'white'
      }
    },
    icons: [
      {
        name: 'icon_r01_c01',
        position: { row: 0, col: 0 },
        downloadUrls: {
          png: 'http://localhost:8000/icon1.png',
          svg: 'http://localhost:8000/icon1.svg'
        }
      },
      {
        name: 'icon_r01_c02',
        position: { row: 0, col: 1 },
        downloadUrls: {
          png: 'http://localhost:8000/icon2.png'
        }
      }
    ],
    downloadUrls: {
      zipAll: 'http://localhost:8000/all.zip',
      spriteSheet: 'http://localhost:8000/sprite.png'
    }
  })

  it('renders extraction results', () => {
    const result = createResult()
    render(<ResultsDisplay result={result} onStartNew={mockOnStartNew} />)
    
    expect(screen.getByText('Extraction Complete!')).toBeInTheDocument()
    expect(screen.getByText(/Successfully extracted 2 icons from your 3×3 grid/)).toBeInTheDocument()
  })

  it('displays grid information', () => {
    const result = createResult()
    render(<ResultsDisplay result={result} onStartNew={mockOnStartNew} />)
    
    expect(screen.getByText('Grid Information')).toBeInTheDocument()
    expect(screen.getByText('3 × 3')).toBeInTheDocument()
    expect(screen.getByText('2')).toBeInTheDocument() // Total icons
    expect(screen.getByText('white')).toBeInTheDocument() // Background type
  })

  it('shows all extracted icons', () => {
    const result = createResult()
    render(<ResultsDisplay result={result} onStartNew={mockOnStartNew} />)
    
    expect(screen.getByText('icon_r01_c01')).toBeInTheDocument()
    expect(screen.getByText('icon_r01_c02')).toBeInTheDocument()
    expect(screen.getByText('Position: 1, 1')).toBeInTheDocument()
    expect(screen.getByText('Position: 1, 2')).toBeInTheDocument()
  })

  it('allows copying icon names', async () => {
    const result = createResult()
    render(<ResultsDisplay result={result} onStartNew={mockOnStartNew} />)
    
    const copyButtons = screen.getAllByRole('button').filter(btn => 
      btn.querySelector('svg')?.classList.contains('h-3')
    )
    
    await userEvent.click(copyButtons[0])
    
    expect(navigator.clipboard.writeText).toHaveBeenCalledWith('icon_r01_c01')
  })

  it('allows selecting icons', async () => {
    const result = createResult()
    render(<ResultsDisplay result={result} onStartNew={mockOnStartNew} />)
    
    const iconCards = screen.getAllByRole('img', { name: /icon_r/ })
    await userEvent.click(iconCards[0].closest('.group')!)
    
    expect(screen.getByText('Download Selected (1)')).toBeInTheDocument()
  })

  it('supports select all and deselect all', async () => {
    const result = createResult()
    render(<ResultsDisplay result={result} onStartNew={mockOnStartNew} />)
    
    const selectAllBtn = screen.getByText('Select All')
    await userEvent.click(selectAllBtn)
    
    expect(screen.getByText('Download Selected (2)')).toBeInTheDocument()
    
    const deselectAllBtn = screen.getByText('Deselect All')
    await userEvent.click(deselectAllBtn)
    
    expect(screen.queryByText(/Download Selected/)).not.toBeInTheDocument()
  })

  it('shows download buttons for each icon', () => {
    const result = createResult()
    render(<ResultsDisplay result={result} onStartNew={mockOnStartNew} />)
    
    const pngButtons = screen.getAllByRole('button', { name: /PNG/ })
    expect(pngButtons).toHaveLength(2)
    
    const svgButtons = screen.getAllByRole('button', { name: /SVG/ })
    expect(svgButtons).toHaveLength(1) // Only first icon has SVG
  })

  it('shows bulk download options', () => {
    const result = createResult()
    render(<ResultsDisplay result={result} onStartNew={mockOnStartNew} />)
    
    expect(screen.getByText('Download All (ZIP)')).toBeInTheDocument()
    expect(screen.getByText('Download Sprite Sheet')).toBeInTheDocument()
  })

  it('calls onStartNew when clicking extract another', async () => {
    const result = createResult()
    render(<ResultsDisplay result={result} onStartNew={mockOnStartNew} />)
    
    const newBtn = screen.getByText('Extract Another Image')
    await userEvent.click(newBtn)
    
    expect(mockOnStartNew).toHaveBeenCalled()
  })

  it('handles missing download URLs gracefully', () => {
    const result = {
      ...createResult(),
      downloadUrls: {}
    }
    render(<ResultsDisplay result={result} onStartNew={mockOnStartNew} />)
    
    expect(screen.queryByText('Download All (ZIP)')).not.toBeInTheDocument()
    expect(screen.queryByText('Download Sprite Sheet')).not.toBeInTheDocument()
  })
})