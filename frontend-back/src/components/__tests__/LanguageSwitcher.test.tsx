import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import { useTranslation } from 'node_modules/react-i18next'
import { LanguageSwitcher } from '../LanguageSwitcher'

// Mock i18n more specifically for this test
vi.mock('react-i18next', () => ({
  useTranslation: vi.fn(() => ({
    i18n: {
      changeLanguage: vi.fn(),
      language: 'en'
    }
  }))
}))

describe('LanguageSwitcher', () => {
  it('renders with current language', () => {
    render(<LanguageSwitcher />)
    
    expect(screen.getByText('English')).toBeInTheDocument()
  })

  it('shows language options when clicked', () => {
    render(<LanguageSwitcher />)
    
    const trigger = screen.getByRole('button')
    fireEvent.click(trigger)
    
    expect(screen.getByText('中文')).toBeInTheDocument()
    expect(screen.getByText('(Chinese)')).toBeInTheDocument()
  })

  it('changes language when option is selected', () => {
    const mockChangeLanguage = vi.fn()
    vi.mocked(useTranslation as any).mockReturnValue({
      i18n: {
        changeLanguage: mockChangeLanguage,
        language: 'en'
      }
    })
    
    render(<LanguageSwitcher />)
    
    const trigger = screen.getByRole('button')
    fireEvent.click(trigger)
    
    const chineseOption = screen.getByText('中文')
    fireEvent.click(chineseOption)
    
    expect(mockChangeLanguage).toHaveBeenCalledWith('zh')
  })

  it('highlights current language in dropdown', () => {
    vi.mocked(useTranslation as any).mockReturnValue({
      i18n: {
        changeLanguage: vi.fn(),
        language: 'zh'
      }
    })
    
    render(<LanguageSwitcher />)
    
    const trigger = screen.getByRole('button')
    fireEvent.click(trigger)
    
    const chineseOption = screen.getByText('中文').closest('[role="menuitem"]')
    expect(chineseOption).toHaveClass('bg-primary/10')
  })
})