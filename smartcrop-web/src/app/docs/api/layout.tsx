import { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'API Documentation - SmartyCrop',
  description: 'Coming soon: Comprehensive API documentation for integrating SmartyCrop\'s image processing capabilities into your applications.',
  openGraph: {
    title: 'SmartyCrop API Documentation',
    description: 'Powerful image processing API for background removal, icon extraction, and more.',
    type: 'website',
  },
}

export default function ApiDocsLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return children
}