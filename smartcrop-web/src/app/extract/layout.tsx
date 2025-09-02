import { Suspense } from 'react'
import { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'Icon Extractor - Extract Multiple Icons from Images | SmartyCrop',
  description: 'Extract icons, logos, and symbols from any image with AI. Batch icon extraction tool for screenshots, mockups, and UI designs. Export multiple transparent PNG icons instantly. Free icon extractor online.',
  keywords: [
    // Primary actions
    'icon extractor', 'extract icons', 'icon extraction', 'extract multiple icons',
    'batch icon extraction', 'icon separator', 'icon finder', 'icon detector',
    
    // Icon-specific
    'extract app icons', 'screenshot icon extractor', 'UI icon extraction',
    'logo extractor', 'symbol extraction', 'favicon extractor', 'icon grabber',
    'icon ripper', 'icon picker', 'icon collector', 'icon harvester',
    
    // Technical features
    'multiple icon extraction', 'batch icon export', 'icon grid detection',
    'automatic icon detection', 'AI icon recognition', 'smart icon extraction',
    'icon segmentation', 'icon isolation', 'icon separation',
    
    // File formats and outputs
    'extract icons to PNG', 'transparent icon export', 'icon PNG download',
    'bulk icon download', 'icon pack creator', 'icon set generator',
    
    // Use cases
    'extract icons from screenshot', 'extract icons from mockup',
    'extract icons from website', 'extract icons from app',
    'extract UI elements', 'extract design assets', 'extract graphics',
    
    // Tool keywords
    'online icon extractor', 'free icon extractor', 'icon extraction tool',
    'icon extraction software', 'icon extraction app', 'web icon extractor',
    
    // Common phrases
    'how to extract icons', 'get icons from image', 'pull icons from screenshot',
    'save icons from image', 'download icons from image', 'copy icons from image',
    
    // Professional terms
    'icon asset extraction', 'design asset extractor', 'UI component extraction',
    'graphic element extraction', 'visual asset extraction', 'icon mining'
  ],
  openGraph: {
    title: 'Icon Extractor - Extract Multiple Icons from Any Image | SmartyCrop',
    description: 'Professional icon extraction tool with AI technology. Extract multiple icons, logos, and UI elements from screenshots and mockups. Batch export transparent PNGs instantly.',
    url: 'https://smartycrop.com/extract',
    siteName: 'SmartyCrop',
    locale: 'en_US',
    type: 'website',
    images: [
      {
        url: 'https://smartycrop.com/og-extract.jpg',
        width: 1200,
        height: 630,
        alt: 'SmartyCrop Icon Extractor Tool',
      },
    ],
  },
  twitter: {
    card: 'summary_large_image',
    title: 'Icon Extractor - Extract Icons from Images Instantly',
    description: 'AI-powered icon extraction from screenshots & mockups. Extract multiple icons with transparent backgrounds.',
    images: ['https://smartycrop.com/og-extract.jpg'],
  },
  alternates: {
    canonical: 'https://smartycrop.com/extract',
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      'max-video-preview': -1,
      'max-image-preview': 'large',
      'max-snippet': -1,
    },
  },
}

export default function ExtractLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <Suspense fallback={
      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading...</p>
        </div>
      </div>
    }>
      {children}
    </Suspense>
  )
}