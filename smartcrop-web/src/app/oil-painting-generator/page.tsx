import { Metadata } from 'next'
import Link from 'next/link'
import Script from 'next/script'
import { Navigation } from '@/components/marketing/Navigation'
import { Footer } from '@/components/marketing/Footer'
import { Button } from '@/components/ui/button'
import { ArrowRight, Check, Brush, Crown, Sparkles } from 'lucide-react'

export const metadata: Metadata = {
  title: 'Free Oil Painting Generator - Convert Photos to Classical Art',
  description: 'Transform your photos into stunning oil paintings with AI. Create classical, impressionist, or modern oil painting styles from portraits. Professional art generation online.',
  keywords: [
    'oil painting generator',
    'photo to oil painting',
    'classical portrait generator',
    'AI oil painting',
    'portrait painting converter',
    'impressionist art generator',
    'renaissance style portrait',
    'digital oil painting',
    'portrait artist AI',
    'oil painting effect free'
  ],
}

const oilPaintingSchema = {
  "@context": "https://schema.org",
  "@type": "WebApplication",
  "name": "Oil Painting Generator",
  "description": "Free AI-powered tool to convert photos into classical oil paintings",
  "url": "https://smartycrop.com/oil-painting-generator",
  "applicationCategory": "DesignApplication",
  "operatingSystem": "Web Browser",
  "offers": {
    "@type": "Offer",
    "price": "0",
    "priceCurrency": "USD"
  }
}

export default function OilPaintingGeneratorPage() {
  return (
    <>
      <Script
        id="oil-painting-landing-structured-data"
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify(oilPaintingSchema)
        }}
      />
      
      <div className="min-h-screen bg-white">
        <Navigation />
        
        {/* Hero Section */}
        <section className="relative py-20 overflow-hidden bg-gradient-to-br from-amber-500 to-orange-600">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center text-white">
              <h1 className="text-4xl md:text-6xl font-bold mb-6">
                Oil Painting Generator
              </h1>
              <p className="text-xl md:text-2xl mb-8 text-white/90">
                Transform your photos into masterful oil paintings with AI
              </p>
              <Link href="/styles/oil-painting">
                <Button size="lg" className="bg-white text-orange-600 hover:bg-gray-100">
                  Create Oil Painting Free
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
              Professional Oil Painting Effects
            </h2>
            
            <div className="grid md:grid-cols-3 gap-8">
              <div className="text-center">
                <div className="w-16 h-16 bg-amber-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <Crown className="w-8 h-8 text-amber-600" />
                </div>
                <h3 className="text-xl font-semibold mb-2">Classical Masters</h3>
                <p className="text-gray-600">
                  Renaissance and baroque styles inspired by the great masters
                </p>
              </div>
              
              <div className="text-center">
                <div className="w-16 h-16 bg-amber-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <Brush className="w-8 h-8 text-amber-600" />
                </div>
                <h3 className="text-xl font-semibold mb-2">Brush Textures</h3>
                <p className="text-gray-600">
                  Authentic brush strokes and oil paint textures
                </p>
              </div>
              
              <div className="text-center">
                <div className="w-16 h-16 bg-amber-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <Sparkles className="w-8 h-8 text-amber-600" />
                </div>
                <h3 className="text-xl font-semibold mb-2">Gallery Quality</h3>
                <p className="text-gray-600">
                  Museum-worthy results suitable for printing and display
                </p>
              </div>
            </div>
          </div>
        </section>
        
        {/* Styles Gallery */}
        <section className="py-20 bg-gray-50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <h2 className="text-3xl font-bold text-center mb-12">
              Oil Painting Styles
            </h2>
            
            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
              <div className="bg-white p-6 rounded-lg shadow-sm">
                <h3 className="font-semibold mb-2">Classical</h3>
                <p className="text-gray-600 text-sm">
                  Traditional portrait style with rich, deep colors
                </p>
              </div>
              
              <div className="bg-white p-6 rounded-lg shadow-sm">
                <h3 className="font-semibold mb-2">Impressionist</h3>
                <p className="text-gray-600 text-sm">
                  Loose brushstrokes and vibrant color palettes
                </p>
              </div>
              
              <div className="bg-white p-6 rounded-lg shadow-sm">
                <h3 className="font-semibold mb-2">Modern</h3>
                <p className="text-gray-600 text-sm">
                  Contemporary style with bold colors and abstract elements
                </p>
              </div>
              
              <div className="bg-white p-6 rounded-lg shadow-sm">
                <h3 className="font-semibold mb-2">Renaissance</h3>
                <p className="text-gray-600 text-sm">
                  Dramatic lighting and classical composition
                </p>
              </div>
            </div>
          </div>
        </section>
        
        {/* Art History Section */}
        <section className="py-20">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <h2 className="text-3xl font-bold text-center mb-12">
              Inspired by Art History
            </h2>
            
            <div className="grid md:grid-cols-2 gap-12">
              <div>
                <h3 className="text-xl font-semibold mb-4">Classical Techniques</h3>
                <p className="text-gray-600 mb-4">
                  Our AI has been trained on thousands of masterpieces, understanding the techniques that made artists like Rembrandt, Vermeer, and da Vinci legendary.
                </p>
                <ul className="space-y-2">
                  <li className="flex items-start">
                    <Check className="w-5 h-5 text-green-500 mt-0.5 mr-2 flex-shrink-0" />
                    <span>Chiaroscuro lighting effects</span>
                  </li>
                  <li className="flex items-start">
                    <Check className="w-5 h-5 text-green-500 mt-0.5 mr-2 flex-shrink-0" />
                    <span>Sfumato soft transitions</span>
                  </li>
                  <li className="flex items-start">
                    <Check className="w-5 h-5 text-green-500 mt-0.5 mr-2 flex-shrink-0" />
                    <span>Impasto texture simulation</span>
                  </li>
                </ul>
              </div>
              
              <div>
                <h3 className="text-xl font-semibold mb-4">Modern Applications</h3>
                <p className="text-gray-600 mb-4">
                  While rooted in classical techniques, our generator creates art perfect for contemporary needs.
                </p>
                <ul className="space-y-2">
                  <li className="flex items-start">
                    <Check className="w-5 h-5 text-green-500 mt-0.5 mr-2 flex-shrink-0" />
                    <span>Professional portraits</span>
                  </li>
                  <li className="flex items-start">
                    <Check className="w-5 h-5 text-green-500 mt-0.5 mr-2 flex-shrink-0" />
                    <span>Corporate artwork</span>
                  </li>
                  <li className="flex items-start">
                    <Check className="w-5 h-5 text-green-500 mt-0.5 mr-2 flex-shrink-0" />
                    <span>Personal collections</span>
                  </li>
                </ul>
              </div>
            </div>
          </div>
        </section>
        
        {/* Use Cases */}
        <section className="py-20 bg-gray-50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <h2 className="text-3xl font-bold text-center mb-12">
              Perfect For Every Occasion
            </h2>
            
            <div className="grid md:grid-cols-3 gap-8">
              <div className="bg-white p-6 rounded-lg shadow-sm">
                <h3 className="font-semibold mb-3">Family Portraits</h3>
                <p className="text-gray-600">
                  Transform family photos into timeless oil paintings that capture the essence of your loved ones.
                </p>
              </div>
              
              <div className="bg-white p-6 rounded-lg shadow-sm">
                <h3 className="font-semibold mb-3">Executive Portraits</h3>
                <p className="text-gray-600">
                  Create distinguished oil paintings for offices, boardrooms, and professional settings.
                </p>
              </div>
              
              <div className="bg-white p-6 rounded-lg shadow-sm">
                <h3 className="font-semibold mb-3">Pet Portraits</h3>
                <p className="text-gray-600">
                  Immortalize beloved pets in classical oil painting style with personality and charm.
                </p>
              </div>
              
              <div className="bg-white p-6 rounded-lg shadow-sm">
                <h3 className="font-semibold mb-3">Wedding Art</h3>
                <p className="text-gray-600">
                  Convert wedding photos into romantic oil paintings for anniversaries and displays.
                </p>
              </div>
              
              <div className="bg-white p-6 rounded-lg shadow-sm">
                <h3 className="font-semibold mb-3">Historical Recreation</h3>
                <p className="text-gray-600">
                  Give modern photos a historical feel with period-appropriate oil painting styles.
                </p>
              </div>
              
              <div className="bg-white p-6 rounded-lg shadow-sm">
                <h3 className="font-semibold mb-3">Art Collections</h3>
                <p className="text-gray-600">
                  Build personal galleries with consistent oil painting styles across multiple works.
                </p>
              </div>
            </div>
          </div>
        </section>
        
        {/* CTA Section */}
        <section className="py-20 bg-gradient-to-r from-amber-50 to-orange-50">
          <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
            <h2 className="text-3xl font-bold mb-6">
              Create Your Masterpiece Today
            </h2>
            <p className="text-xl text-gray-600 mb-8">
              Transform ordinary photos into extraordinary oil paintings with our AI artist.
            </p>
            <Link href="/styles/oil-painting">
              <Button size="lg" className="bg-gradient-to-r from-amber-500 to-orange-600 text-white">
                Generate Oil Painting Now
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