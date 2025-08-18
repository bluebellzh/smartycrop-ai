import { Metadata } from 'next'
import Link from 'next/link'
import Script from 'next/script'
import { Navigation } from '@/components/marketing/Navigation'
import { Footer } from '@/components/marketing/Footer'
import { Button } from '@/components/ui/button'
import { ArrowRight, Check } from 'lucide-react'

export const metadata: Metadata = {
  title: 'Free One-Line Art Generator - Create Minimalist Line Drawings',
  description: 'Transform your photos into elegant one-line art with AI. Create continuous line drawings perfect for tattoos, wall art, and modern decor. Free online tool.',
  keywords: [
    'one line art generator free',
    'continuous line drawing',
    'single line portrait',
    'minimalist art creator',
    'tattoo design generator',
    'line art converter',
    'photo to line drawing',
    'AI line art',
    'free line art maker',
    'modern minimalist art'
  ],
}

const oneLineSchema = {
  "@context": "https://schema.org",
  "@type": "WebApplication",
  "name": "One-Line Art Generator",
  "description": "Free AI-powered tool to convert photos into elegant one-line drawings",
  "url": "https://smartycrop.com/one-line-art-generator",
  "applicationCategory": "DesignApplication",
  "operatingSystem": "Web Browser",
  "offers": {
    "@type": "Offer",
    "price": "0",
    "priceCurrency": "USD"
  }
}

export default function OneLineArtGeneratorPage() {
  return (
    <>
      <Script
        id="one-line-landing-structured-data"
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify(oneLineSchema)
        }}
      />
      
      <div className="min-h-screen bg-white">
        <Navigation />
        
        {/* Hero Section */}
        <section className="relative py-20 overflow-hidden bg-gradient-to-br from-purple-600 to-pink-600">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center text-white">
              <h1 className="text-4xl md:text-6xl font-bold mb-6">
                One-Line Art Generator
              </h1>
              <p className="text-xl md:text-2xl mb-8 text-white/90">
                Transform portraits into elegant continuous line drawings with AI
              </p>
              <Link href="/styles/one-line">
                <Button size="lg" className="bg-white text-purple-600 hover:bg-gray-100">
                  Create One-Line Art Free
                  <ArrowRight className="ml-2 h-5 w-5" />
                </Button>
              </Link>
            </div>
          </div>
        </section>
        
        {/* Features Section */}
        <section className="py-20">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <h2 className="text-3xl font-bold text-center mb-12">
              Why Choose Our One-Line Art Generator?
            </h2>
            
            <div className="grid md:grid-cols-3 gap-8">
              <div className="text-center">
                <div className="w-16 h-16 bg-purple-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <Check className="w-8 h-8 text-purple-600" />
                </div>
                <h3 className="text-xl font-semibold mb-2">AI-Powered Precision</h3>
                <p className="text-gray-600">
                  Advanced algorithms capture essential features in a single continuous line
                </p>
              </div>
              
              <div className="text-center">
                <div className="w-16 h-16 bg-purple-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <Check className="w-8 h-8 text-purple-600" />
                </div>
                <h3 className="text-xl font-semibold mb-2">Multiple Styles</h3>
                <p className="text-gray-600">
                  Choose from minimal, detailed, flowing, or abstract line art styles
                </p>
              </div>
              
              <div className="text-center">
                <div className="w-16 h-16 bg-purple-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <Check className="w-8 h-8 text-purple-600" />
                </div>
                <h3 className="text-xl font-semibold mb-2">Instant Results</h3>
                <p className="text-gray-600">
                  Get your one-line artwork in seconds, ready for download and use
                </p>
              </div>
            </div>
          </div>
        </section>
        
        {/* Use Cases */}
        <section className="py-20 bg-gray-50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <h2 className="text-3xl font-bold text-center mb-12">
              Perfect For
            </h2>
            
            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
              <div className="bg-white p-6 rounded-lg shadow-sm">
                <h3 className="font-semibold mb-2">Tattoo Designs</h3>
                <p className="text-gray-600 text-sm">
                  Create unique minimalist tattoo concepts
                </p>
              </div>
              
              <div className="bg-white p-6 rounded-lg shadow-sm">
                <h3 className="font-semibold mb-2">Wall Art</h3>
                <p className="text-gray-600 text-sm">
                  Modern decor for homes and offices
                </p>
              </div>
              
              <div className="bg-white p-6 rounded-lg shadow-sm">
                <h3 className="font-semibold mb-2">Social Media</h3>
                <p className="text-gray-600 text-sm">
                  Eye-catching profile pictures and posts
                </p>
              </div>
              
              <div className="bg-white p-6 rounded-lg shadow-sm">
                <h3 className="font-semibold mb-2">Gifts</h3>
                <p className="text-gray-600 text-sm">
                  Personalized artwork for loved ones
                </p>
              </div>
            </div>
          </div>
        </section>
        
        {/* CTA Section */}
        <section className="py-20">
          <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
            <h2 className="text-3xl font-bold mb-6">
              Start Creating One-Line Art Today
            </h2>
            <p className="text-xl text-gray-600 mb-8">
              No signup required. Upload your photo and get instant results.
            </p>
            <Link href="/styles/one-line">
              <Button size="lg" className="bg-gradient-to-r from-purple-600 to-pink-600 text-white">
                Generate One-Line Art Now
                <ArrowRight className="ml-2 h-5 w-5" />
              </Button>
            </Link>
          </div>
        </section>
        
        <Footer />
      </div>
    </>
  )
}