import { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'Custom Portrait from Photo | Pet Memorial Art | Faceless Portraits | SmartyCrop',
  description: 'Turn photos into custom portraits. Pet memorial art, rainbow bridge portraits, faceless couple portraits, family illustrations. Professional portrait commission service with instant AI generation. Etsy alternative.',
  keywords: [
    // Core service keywords
    'custom portrait from photo',
    'photo to art',
    'photo to portrait',
    'portrait commission',
    'digital portrait',
    'custom illustration',
    'portrait from photo',
    
    // Pet portrait keywords
    'pet portrait custom',
    'pet memorial portrait',
    'rainbow bridge portrait',
    'pet memorial art',
    'dog portrait custom',
    'cat portrait digital',
    'pet loss gift',
    'pet sympathy gift',
    'custom pet art',
    'pet painting from photo',
    
    // Human portrait keywords
    'faceless portrait',
    'couple portrait custom',
    'family portrait illustration',
    'minimalist portrait',
    'line art portrait',
    'wedding portrait',
    'anniversary portrait gift',
    'baby portrait custom',
    'silhouette portrait',
    'profile portrait art',
    
    // Style keywords
    'watercolor portrait from photo',
    'oil painting from photo',
    'one line art portrait',
    'cartoon portrait',
    'anime portrait custom',
    'digital painting commission',
    
    // Gift keywords
    'personalized portrait gift',
    'custom portrait birthday gift',
    'christmas portrait gift',
    'valentines portrait gift',
    'mothers day portrait',
    'fathers day portrait',
    
    // Competitor/alternative keywords
    'etsy portrait alternative',
    'fiverr portrait better',
    'portrait not etsy',
    'affordable portrait commission',
    'instant portrait delivery',
    'portrait commission online',
    
    // Long-tail keywords
    'turn my dog photo into art',
    'make photo look like painting',
    'convert picture to portrait',
    'create custom portrait from photograph',
    'turn deceased pet photo into memorial art',
    'make faceless portrait from photo',
    'create minimalist family portrait',
    'turn wedding photo into illustration',
  ],
  openGraph: {
    title: 'Custom Portrait Art from Photos - Pet, Family & Couple Portraits',
    description: 'Transform photos into stunning custom portraits. Specializing in pet memorial art, faceless portraits, and couple illustrations.',
    url: 'https://smartycrop.com/templates',
    siteName: 'SmartyCrop',
    type: 'website',
    images: [
      {
        url: 'https://smartycrop.com/images/portrait-after.webp',
        width: 1200,
        height: 630,
        alt: 'Custom portrait examples'
      }
    ]
  },
  twitter: {
    card: 'summary_large_image',
    title: 'Custom Portrait from Photo | Pet Memorial Art',
    description: 'Turn photos into custom digital portraits. Pet memorial art, faceless portraits, couple illustrations.',
    images: ['https://smartycrop.com/images/portrait-after.webp']
  },
  alternates: {
    canonical: 'https://smartycrop.com/templates',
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
  }
}

export default function TemplatesLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return children
}