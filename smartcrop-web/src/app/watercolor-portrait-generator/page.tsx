import { Metadata } from 'next'
import Link from 'next/link'
import Script from 'next/script'
import { Navigation } from '@/components/marketing/Navigation'
import { Footer } from '@/components/marketing/Footer'
import { Button } from '@/components/ui/button'
import { ArrowRight, Check, Palette, Heart, Gift } from 'lucide-react'

export const metadata: Metadata = {
  title: 'Free Watercolor Portrait Generator - Photo to Painting Converter',
  description: 'Transform your photos into beautiful watercolor paintings with AI. Create soft, dreamy watercolor portraits perfect for gifts, memorials, and home decor. Free online tool.',
  keywords: [
    'watercolor portrait generator',
    'photo to watercolor painting',
    'watercolor effect free',
    'AI watercolor art',
    'portrait to painting',
    'watercolor converter',
    'digital watercolor',
    'memorial portrait art',
    'pet watercolor generator',
    'watercolor art maker'
  ],
}

const watercolorSchema = {
  "@context": "https://schema.org",
  "@type": "WebApplication",
  "name": "Watercolor Portrait Generator",
  "description": "Free AI-powered tool to convert photos into beautiful watercolor paintings",
  "url": "https://smartycrop.com/watercolor-portrait-generator",
  "applicationCategory": "DesignApplication",
  "operatingSystem": "Web Browser",
  "offers": {
    "@type": "Offer",
    "price": "0",
    "priceCurrency": "USD"
  }
}

export default function WatercolorPortraitGeneratorPage() {
  return (
    <>
      <Script
        id="watercolor-landing-structured-data"
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify(watercolorSchema)
        }}
      />
      
      <div className="min-h-screen bg-white">
        <Navigation />
        
        {/* Hero Section */}
        <section className="relative py-20 overflow-hidden bg-gradient-to-br from-cyan-500 to-blue-600">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center text-white">
              <h1 className="text-4xl md:text-6xl font-bold mb-6">
                Watercolor Portrait Generator
              </h1>
              <p className="text-xl md:text-2xl mb-8 text-white/90">
                Transform photos into stunning watercolor paintings with AI
              </p>
              <Link href="/styles/watercolor">
                <Button size="lg" className="bg-white text-blue-600 hover:bg-gray-100">
                  Create Watercolor Art Free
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
              Why Choose Our Watercolor Generator?
            </h2>
            
            <div className="grid md:grid-cols-3 gap-8">
              <div className="text-center">
                <div className="w-16 h-16 bg-cyan-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <Palette className="w-8 h-8 text-cyan-600" />
                </div>
                <h3 className="text-xl font-semibold mb-2">Artistic Styles</h3>
                <p className="text-gray-600">
                  Multiple watercolor effects from soft wash to vibrant colors
                </p>
              </div>
              
              <div className="text-center">
                <div className="w-16 h-16 bg-cyan-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <Heart className="w-8 h-8 text-cyan-600" />
                </div>
                <h3 className="text-xl font-semibold mb-2">Perfect for Memories</h3>
                <p className="text-gray-600">
                  Ideal for memorial portraits, pet paintings, and special moments
                </p>
              </div>
              
              <div className="text-center">
                <div className="w-16 h-16 bg-cyan-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <Gift className="w-8 h-8 text-cyan-600" />
                </div>
                <h3 className="text-xl font-semibold mb-2">Gift-Ready Art</h3>
                <p className="text-gray-600">
                  High-resolution output perfect for printing and framing
                </p>
              </div>
            </div>
          </div>
        </section>
        
        {/* Styles Gallery */}
        <section className="py-20 bg-gray-50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <h2 className="text-3xl font-bold text-center mb-12">
              Watercolor Styles Available
            </h2>
            
            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
              <div className="bg-white p-6 rounded-lg shadow-sm">
                <h3 className="font-semibold mb-2">Soft Wash</h3>
                <p className="text-gray-600 text-sm">
                  Light, dreamy effects perfect for ethereal portraits
                </p>
              </div>
              
              <div className="bg-white p-6 rounded-lg shadow-sm">
                <h3 className="font-semibold mb-2">Vibrant Colors</h3>
                <p className="text-gray-600 text-sm">
                  Bold, saturated watercolor with rich pigments
                </p>
              </div>
              
              <div className="bg-white p-6 rounded-lg shadow-sm">
                <h3 className="font-semibold mb-2">Vintage Style</h3>
                <p className="text-gray-600 text-sm">
                  Classic watercolor look with muted, nostalgic tones
                </p>
              </div>
              
              <div className="bg-white p-6 rounded-lg shadow-sm">
                <h3 className="font-semibold mb-2">Ethereal</h3>
                <p className="text-gray-600 text-sm">
                  Heavenly, soft style ideal for memorial portraits
                </p>
              </div>
            </div>
          </div>
        </section>
        
        {/* Use Cases */}
        <section className="py-20">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <h2 className="text-3xl font-bold text-center mb-12">
              Popular Uses for Watercolor Portraits
            </h2>
            
            <div className="grid md:grid-cols-3 gap-8">
              <div>
                <h3 className="text-xl font-semibold mb-4">Memorial Portraits</h3>
                <ul className="space-y-2 text-gray-600">
                  <li className="flex items-start">
                    <Check className="w-5 h-5 text-green-500 mt-0.5 mr-2 flex-shrink-0" />
                    <span>Cherished family members</span>
                  </li>
                  <li className="flex items-start">
                    <Check className="w-5 h-5 text-green-500 mt-0.5 mr-2 flex-shrink-0" />
                    <span>Beloved pet memorials</span>
                  </li>
                  <li className="flex items-start">
                    <Check className="w-5 h-5 text-green-500 mt-0.5 mr-2 flex-shrink-0" />
                    <span>Celebration of life artwork</span>
                  </li>
                </ul>
              </div>
              
              <div>
                <h3 className="text-xl font-semibold mb-4">Gifts & Decor</h3>
                <ul className="space-y-2 text-gray-600">
                  <li className="flex items-start">
                    <Check className="w-5 h-5 text-green-500 mt-0.5 mr-2 flex-shrink-0" />
                    <span>Anniversary presents</span>
                  </li>
                  <li className="flex items-start">
                    <Check className="w-5 h-5 text-green-500 mt-0.5 mr-2 flex-shrink-0" />
                    <span>Wedding portraits</span>
                  </li>
                  <li className="flex items-start">
                    <Check className="w-5 h-5 text-green-500 mt-0.5 mr-2 flex-shrink-0" />
                    <span>Home wall art</span>
                  </li>
                </ul>
              </div>
              
              <div>
                <h3 className="text-xl font-semibold mb-4">Creative Projects</h3>
                <ul className="space-y-2 text-gray-600">
                  <li className="flex items-start">
                    <Check className="w-5 h-5 text-green-500 mt-0.5 mr-2 flex-shrink-0" />
                    <span>Book illustrations</span>
                  </li>
                  <li className="flex items-start">
                    <Check className="w-5 h-5 text-green-500 mt-0.5 mr-2 flex-shrink-0" />
                    <span>Greeting cards</span>
                  </li>
                  <li className="flex items-start">
                    <Check className="w-5 h-5 text-green-500 mt-0.5 mr-2 flex-shrink-0" />
                    <span>Social media art</span>
                  </li>
                </ul>
              </div>
            </div>
          </div>
        </section>
        
        {/* CTA Section */}
        <section className="py-20 bg-gradient-to-r from-cyan-50 to-blue-50">
          <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
            <h2 className="text-3xl font-bold mb-6">
              Create Beautiful Watercolor Art Today
            </h2>
            <p className="text-xl text-gray-600 mb-8">
              Transform your photos into stunning watercolor paintings in seconds.
            </p>
            <Link href="/styles/watercolor">
              <Button size="lg" className="bg-gradient-to-r from-cyan-500 to-blue-600 text-white">
                Start Creating Watercolor Art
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