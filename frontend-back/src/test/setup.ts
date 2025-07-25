import '@testing-library/jest-dom'
import { cleanup } from '@testing-library/react'
import { afterEach, vi } from 'vitest'

// Cleanup after each test case
afterEach(() => {
  cleanup()
})

// Mock i18n with actual translations for testing
const translations: Record<string, any> = {
  'app.title': 'Icon Extractor Pro',
  'modes.title': 'Select Processing Mode',
  'modes.icon': 'Icon Extract',
  'modes.portrait': 'Portrait Removal',
  'modes.object': 'Object Segmentation',
  'modes.background': 'Background Replace',
  'modes.iconDesc': 'Extract icons from grid layouts',
  'modes.portraitDesc': 'Remove background from portraits',
  'modes.objectDesc': 'Extract objects from images',
  'modes.backgroundDesc': 'Replace image backgrounds',
  'upload.title': 'Upload Image',
  'upload.dragDrop': 'Drag and drop image here',
  'upload.clickSelect': 'or click to select file',
  'upload.supportedFormats': 'Support JPG, PNG, WEBP • Max 10MB',
  'upload.processing': 'Processing...',
  'grid.title': 'Configure Grid',
  'background.title': 'Select Background Color',
  'background.presets.white': 'White',
  'background.presets.blue': 'Blue',
  'background.presets.red': 'Red',
  'background.presets.gray': 'Gray',
  'background.showPicker': 'Show Custom Color Picker',
  'background.hidePicker': 'Hide Custom Color Picker',
  'processing.title': 'Processing Your Image',
  'results.title': 'Results',
  'buttons.back': 'Back',
  'buttons.continue': 'Continue',
  'buttons.startNew': 'Start New',
  'errors.uploadFailed': 'Upload failed',
  'errors.processingFailed': 'Processing failed'
}

vi.mock('react-i18next', () => ({
  useTranslation: () => ({
    t: (key: string) => translations[key] || key,
    i18n: {
      changeLanguage: vi.fn(() => Promise.resolve()),
      language: 'en'
    }
  }),
  initReactI18next: {
    type: '3rdParty',
    init: () => {}
  }
}))

// Mock window.matchMedia
Object.defineProperty(window, 'matchMedia', {
  writable: true,
  value: vi.fn().mockImplementation(query => ({
    matches: false,
    media: query,
    onchange: null,
    addListener: vi.fn(),
    removeListener: vi.fn(),
    addEventListener: vi.fn(),
    removeEventListener: vi.fn(),
    dispatchEvent: vi.fn(),
  })),
})