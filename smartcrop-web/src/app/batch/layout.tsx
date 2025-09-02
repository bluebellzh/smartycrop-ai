import { Suspense } from 'react'
import { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'Batch Background Removal - Remove BG from Multiple Images | SmartyCrop',
  description: 'Batch background removal tool for multiple images. AI-powered portrait and object segmentation. Remove backgrounds from up to 50 images at once. Professional bulk image processing with transparent PNG export.',
  keywords: [
    // Primary batch actions
    'batch background removal', 'bulk background remover', 'multiple image background removal',
    'mass background removal', 'batch remove bg', 'bulk remove background',
    'batch image processing', 'bulk photo editor', 'multiple photo background remover',
    
    // Portrait-specific batch
    'batch portrait background removal', 'bulk headshot editor', 'multiple portrait cutout',
    'mass profile picture editor', 'batch headshot background removal',
    'bulk portrait transparent', 'multiple person cutout', 'batch face isolation',
    
    // Object/Product batch
    'batch product background removal', 'bulk product photo editor',
    'multiple product cutout', 'mass e-commerce image processing',
    'batch object segmentation', 'bulk item background removal',
    'multiple object isolation', 'batch product photography',
    
    // Technical features
    'batch PNG transparent', 'bulk alpha channel', 'multiple image masking',
    'mass image segmentation', 'batch clipping path', 'bulk deep etching',
    'multiple foreground extraction', 'batch matting algorithm',
    
    // Background application
    'batch apply background', 'bulk background replacement', 'multiple background change',
    'mass background editor', 'batch background color', 'bulk gradient background',
    'multiple pattern background', 'batch custom background',
    
    // Professional use cases
    'e-commerce batch processing', 'photography bulk editing',
    'studio batch workflow', 'professional bulk editor',
    'commercial image processing', 'enterprise background removal',
    
    // Tool features
    'batch download PNG', 'bulk export transparent', 'multiple file processing',
    'mass image converter', 'batch image automation', 'bulk workflow tool',
    
    // Workflow keywords
    'batch photo workflow', 'bulk image pipeline', 'multiple file upload',
    'mass processing queue', 'batch job management', 'bulk operation tool',
    
    // AI and automation
    'AI batch processing', 'automated background removal', 'smart bulk editor',
    'intelligent batch tool', 'machine learning batch', 'automated bulk workflow',
    
    // Industry specific
    'photographer batch tool', 'designer bulk editor', 'marketer image processor',
    'e-commerce batch tool', 'social media bulk editor', 'content creator batch tool'
  ],
  openGraph: {
    title: 'Batch Background Removal - Process Multiple Images at Once | SmartyCrop',
    description: 'Professional batch background removal tool. Process up to 50 images simultaneously with AI-powered portrait and object segmentation. Perfect for e-commerce, photography, and bulk workflows.',
    url: 'https://smartycrop.com/batch',
    siteName: 'SmartyCrop',
    locale: 'en_US',
    type: 'website',
    images: [
      {
        url: 'https://smartycrop.com/og-batch.jpg',
        width: 1200,
        height: 630,
        alt: 'SmartyCrop Batch Background Removal Tool',
      },
    ],
  },
  twitter: {
    card: 'summary_large_image',
    title: 'Batch Background Removal - Process Multiple Images',
    description: 'Remove backgrounds from multiple images at once. AI-powered batch processing for portraits and products.',
    images: ['https://smartycrop.com/og-batch.jpg'],
  },
  alternates: {
    canonical: 'https://smartycrop.com/batch',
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

export default function BatchLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <Suspense fallback={
      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading batch processor...</p>
        </div>
      </div>
    }>
      {children}
    </Suspense>
  )
}