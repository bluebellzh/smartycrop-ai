import { Metadata } from 'next'
import Script from 'next/script'

export const metadata: Metadata = {
  title: 'AI Art Styles - Portrait to Art Converter',
  description: 'Transform your portraits into stunning art with AI. Convert photos to one-line drawings, watercolor paintings, and oil painting masterpieces. Professional AI art generation.',
  keywords: [
    'AI art generator',
    'portrait to art',
    'one-line art',
    'watercolor portrait',
    'oil painting generator',
    'AI portrait artist',
    'photo to painting',
    'digital art conversion',
    'artistic style transfer',
    'AI watercolor',
    'minimalist line art',
    'portrait transformation'
  ],
  openGraph: {
    title: 'AI Art Styles - Transform Portraits into Masterpieces',
    description: 'Convert your photos into one-line art, watercolor paintings, and oil masterpieces with advanced AI technology.',
    images: [
      {
        url: '/images/styles-preview.jpg',
        width: 1200,
        height: 630,
        alt: 'AI Art Styles Examples',
      },
    ],
  },
  twitter: {
    card: 'summary_large_image',
    title: 'AI Art Styles - Portrait to Art Converter',
    description: 'Transform photos into one-line art, watercolor, and oil paintings with AI',
  },
}

// Structured data for the art styles feature
const artStylesSchema = {
  "@context": "https://schema.org",
  "@type": "SoftwareApplication",
  "name": "SmartyCrop AI Art Styles",
  "applicationCategory": "DesignApplication",
  "description": "AI-powered portrait to art converter. Transform photos into one-line drawings, watercolor paintings, and oil painting masterpieces.",
  "offers": {
    "@type": "Offer",
    "price": "0",
    "priceCurrency": "USD"
  },
  "featureList": [
    "One-line minimalist art generation",
    "Watercolor painting conversion",
    "Oil painting transformation",
    "Multiple artistic templates",
    "High-resolution output",
    "Instant AI processing"
  ],
  "screenshot": [
    {
      "@type": "ImageObject",
      "url": "https://smartycrop.com/images/one-line-example.jpg",
      "caption": "One-line art example"
    },
    {
      "@type": "ImageObject",
      "url": "https://smartycrop.com/images/watercolor-example.jpg",
      "caption": "Watercolor painting example"
    },
    {
      "@type": "ImageObject",
      "url": "https://smartycrop.com/images/oil-painting-example.jpg",
      "caption": "Oil painting example"
    }
  ]
}

const faqSchema = {
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [
    {
      "@type": "Question",
      "name": "What art styles can I convert my portrait to?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "You can transform your portraits into three stunning art styles: minimalist one-line drawings, beautiful watercolor paintings, and classic oil painting masterpieces. Each style offers multiple templates for different artistic effects."
      }
    },
    {
      "@type": "Question",
      "name": "How does AI portrait to art conversion work?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Our advanced AI analyzes your portrait photo and applies sophisticated style transfer algorithms to recreate it in your chosen artistic style. The AI preserves important features while applying authentic artistic techniques."
      }
    },
    {
      "@type": "Question",
      "name": "Can I use the AI-generated art commercially?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Yes, all artwork generated through SmartyCrop AI Art Styles can be used for both personal and commercial purposes. You retain full rights to the transformed images."
      }
    },
    {
      "@type": "Question",
      "name": "What resolution are the generated artworks?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Our AI generates high-resolution artwork suitable for printing and professional use. The output resolution maintains the quality of your original image while applying the artistic transformation."
      }
    }
  ]
}

export default function StylesLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <>
      <Script
        id="art-styles-structured-data"
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify([artStylesSchema, faqSchema])
        }}
      />
      {children}
    </>
  )
}