import { Metadata } from 'next'
import Script from 'next/script'

type Props = {
  params: Promise<{ style: string }>
  children: React.ReactNode
}

const styleMetadata: Record<string, { title: string; description: string; keywords: string[] }> = {
  'one-line': {
    title: 'One-Line Art Generator - Minimalist Portrait Drawing',
    description: 'Convert your portrait into elegant one-line art. Create minimalist continuous line drawings from photos with AI. Perfect for modern art, tattoo designs, and wall decor.',
    keywords: [
      'one line art',
      'continuous line drawing',
      'minimalist portrait',
      'single line art',
      'line art generator',
      'minimalist drawing',
      'continuous line portrait',
      'AI line art',
      'tattoo design generator',
      'modern line art'
    ]
  },
  'watercolor': {
    title: 'Watercolor Portrait Generator - Photo to Painting',
    description: 'Transform portraits into beautiful watercolor paintings with AI. Create soft, dreamy watercolor art perfect for gifts, memorials, and home decor.',
    keywords: [
      'watercolor portrait',
      'photo to watercolor',
      'watercolor painting generator',
      'AI watercolor art',
      'portrait painting',
      'watercolor effect',
      'digital watercolor',
      'memorial portrait',
      'pet watercolor',
      'watercolor art maker'
    ]
  },
  'oil-painting': {
    title: 'Oil Painting Generator - Classical Portrait Art',
    description: 'Convert photos into stunning oil paintings with AI. Create classical, impressionist, or modern oil painting styles from your portraits.',
    keywords: [
      'oil painting generator',
      'photo to oil painting',
      'classical portrait',
      'AI oil painting',
      'portrait oil painting',
      'impressionist art',
      'renaissance style portrait',
      'digital oil painting',
      'portrait artist AI',
      'oil painting effect'
    ]
  },
  'professional': {
    title: 'Professional Headshot Generator - LinkedIn & Business Photos',
    description: 'Create professional headshots for LinkedIn, real estate agents, and business profiles. AI-generated corporate portraits perfect for MLS listings, company websites, and professional networking.',
    keywords: [
      'professional headshot generator',
      'LinkedIn headshot',
      'business portrait',
      'corporate headshot',
      'real estate agent photo',
      'MLS listing photo',
      'professional profile picture',
      'executive portrait',
      'AI headshot generator',
      'business photo maker',
      'realtor headshot',
      'broker portrait',
      'company profile photo',
      'professional photo AI'
    ]
  }
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { style } = await params
  const meta = styleMetadata[style] || styleMetadata['one-line']
  
  return {
    title: `${meta.title} | SmartyCrop`,
    description: meta.description,
    keywords: meta.keywords,
    openGraph: {
      title: meta.title,
      description: meta.description,
      type: 'website',
      url: `https://smartycrop.com/styles/${style}`,
      images: [
        {
          url: `/images/styles/${style}-preview.jpg`,
          width: 1200,
          height: 630,
          alt: `${style.replace('-', ' ')} art example`,
        },
      ],
    },
    twitter: {
      card: 'summary_large_image',
      title: meta.title,
      description: meta.description,
    },
    alternates: {
      canonical: `https://smartycrop.com/styles/${style}`,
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
}

const generateStyleSchema = (style: string) => {
  const styleName = style.replace('-', ' ').replace(/\b\w/g, l => l.toUpperCase())
  
  return {
    "@context": "https://schema.org",
    "@type": "CreativeWork",
    "name": `${styleName} Art Generator`,
    "description": styleMetadata[style]?.description || '',
    "creator": {
      "@type": "Organization",
      "name": "SmartyCrop"
    },
    "thumbnailUrl": `https://smartycrop.com/images/styles/${style}-preview.jpg`,
    "educationalUse": "Art Creation",
    "learningResourceType": "Art Generator"
  }
}

export default async function StyleLayout({
  params,
  children,
}: Props) {
  const { style } = await params
  const structuredData = generateStyleSchema(style)
  
  return (
    <>
      <Script
        id={`${style}-structured-data`}
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify(structuredData)
        }}
      />
      {children}
    </>
  )
}