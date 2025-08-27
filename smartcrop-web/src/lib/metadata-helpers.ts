import { Metadata } from 'next'

interface PageMetadataProps {
  title?: string
  description: string
  keywords?: string[]
  path: string
  ogImage?: string
}

export function generatePageMetadata({
  title,
  description,
  keywords = [],
  path,
  ogImage = '/og-default.jpg'
}: PageMetadataProps): Metadata {
  const fullTitle = title ? `${title} | SmartyCrop` : 'SmartyCrop'
  const canonicalUrl = `https://smartycrop.com${path}`
  
  return {
    title: fullTitle,
    description,
    keywords: keywords.length > 0 ? keywords : undefined,
    alternates: {
      canonical: canonicalUrl,
    },
    openGraph: {
      title: fullTitle,
      description,
      url: canonicalUrl,
      images: [
        {
          url: `https://smartycrop.com${ogImage}`,
          width: 1200,
          height: 630,
          alt: fullTitle,
        },
      ],
    },
    twitter: {
      card: 'summary_large_image',
      title: fullTitle,
      description,
      images: [`https://smartycrop.com${ogImage}`],
    },
  }
}