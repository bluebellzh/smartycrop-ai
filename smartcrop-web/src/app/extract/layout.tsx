import { Suspense } from 'react'
import { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'AI Background Remover - Remove Background from Images | SmartyCrop',
  description: 'Remove backgrounds instantly with AI. One-click background removal for icons, portraits, logos. Create transparent PNGs with automatic edge refinement, alpha channel support, and professional cutout quality. Free background eraser tool.',
  keywords: [
    // Primary actions
    'remove background', 'remove bg', 'transparent background', 'delete background',
    'erase background', 'cut out', 'cutout', 'extract', 'isolate',
    
    // Icon-specific
    'icon transparent', 'icon no background', 'app icon transparency',
    'logo background removal', 'icon PNG transparent', 'favicon transparent',
    
    // Portrait-specific
    'portrait cutout', 'headshot background', 'profile picture transparent',
    'person cutout', 'face isolation', 'avatar background removal',
    
    // Technical terms
    'alpha channel', 'PNG transparency', 'image masking', 'foreground extraction',
    'background subtraction', 'clipping path', 'deep etching', 'image segmentation', 'matting',
    
    // Tool/method keywords
    'background eraser', 'magic wand', 'AI background removal', 'automatic background removal',
    'one-click background removal', 'instant cutout',
    
    // Common phrases
    'make transparent', 'how to remove background', 'get rid of background',
    'clear background', 'no background', 'without background', 'take away background',
    
    // Contextual modifiers
    'white background removal', 'solid background removal', 'complex background removal',
    'hair cutout', 'edge refinement', 'smooth edges'
  ],
  openGraph: {
    title: 'AI Background Remover - Instant Transparent PNG Export | SmartyCrop',
    description: 'Professional background removal tool with AI technology. Remove backgrounds from icons, portraits, and logos instantly. Create transparent PNGs with perfect edges.',
    url: 'https://smartycrop.com/extract',
    siteName: 'SmartyCrop',
    locale: 'en_US',
    type: 'website',
    images: [
      {
        url: 'https://smartycrop.com/og-extract.jpg',
        width: 1200,
        height: 630,
        alt: 'SmartyCrop AI Background Remover Tool',
      },
    ],
  },
  twitter: {
    card: 'summary_large_image',
    title: 'AI Background Remover - Remove BG Instantly',
    description: 'One-click background removal for icons, portraits & logos. Create transparent PNGs with AI.',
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