import { Metadata } from 'next'
import Link from 'next/link'
import Script from 'next/script'
import { Navigation } from '@/components/marketing/Navigation'
import { Footer } from '@/components/marketing/Footer'
import { Button } from '@/components/ui/button'
import { 
  Sparkles, 
  Zap, 
  Shield, 
  Download,
  Cpu,
  Check,
  ArrowRight
} from 'lucide-react'

export const metadata: Metadata = {
  title: 'AI Background Removal - Instant AI-Powered Background Remover | SmartyCrop',
  description: 'Remove backgrounds from images instantly using advanced AI technology. Automatic background removal with one-click processing, perfect edge detection, and transparent PNG export. Professional AI background eraser for icons, portraits, and products.',
  keywords: [
    'AI background removal', 'AI background remover', 'artificial intelligence background removal',
    'machine learning background removal', 'deep learning background removal',
    'automatic background removal', 'smart background removal', 'intelligent background removal',
    'neural network background removal', 'computer vision background removal',
    'AI-powered background eraser', 'AI cutout tool', 'AI image segmentation',
    'automated background extraction', 'AI transparent background maker'
  ],
  openGraph: {
    title: 'AI Background Removal - Professional AI-Powered Tool',
    description: 'Remove backgrounds instantly with cutting-edge AI technology. Perfect edges, transparent PNGs, batch processing.',
    url: 'https://smartycrop.com/ai-background-removal',
    siteName: 'SmartyCrop',
    type: 'website',
  },
  alternates: {
    canonical: 'https://smartycrop.com/ai-background-removal',
  },
}

const features = [
  {
    icon: Cpu,
    title: 'Advanced AI Technology',
    description: 'Powered by state-of-the-art deep learning models trained on millions of images'
  },
  {
    icon: Zap,
    title: 'Lightning Fast Processing',
    description: 'Remove backgrounds in seconds with our optimized AI algorithms'
  },
  {
    icon: Shield,
    title: 'Perfect Edge Detection',
    description: 'AI precisely detects edges, including complex details like hair and fur'
  },
  {
    icon: Download,
    title: 'High-Quality Export',
    description: 'Download transparent PNGs with preserved alpha channel and full resolution'
  }
]

const useCases = [
  'E-commerce product photos',
  'Professional headshots',
  'Social media content',
  'Marketing materials',
  'App and web icons',
  'Logo extraction'
]

export default function AIBackgroundRemovalPage() {
  return (
    <>
      <Script
        id="ai-background-removal-schema"
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify({
            "@context": "https://schema.org",
            "@type": "SoftwareApplication",
            "name": "SmartyCrop AI Background Remover",
            "applicationCategory": "MultimediaApplication",
            "offers": {
              "@type": "Offer",
              "price": "0",
              "priceCurrency": "USD"
            },
            "featureList": [
              "AI-powered background removal",
              "Automatic edge detection",
              "Transparent PNG export",
              "Batch processing",
              "Hair and fur detection",
              "Complex background handling"
            ]
          })
        }}
      />

      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100">
        <Navigation />
        
        {/* Hero Section */}
        <section className="relative overflow-hidden pt-20 pb-32">
          <div className="absolute inset-0 bg-gradient-to-br from-indigo-500/10 to-purple-500/10" />
          <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-20">
            <div
              className="text-center"
            >
              <div className="inline-flex items-center gap-2 bg-indigo-100 text-indigo-700 px-4 py-2 rounded-full text-sm font-medium mb-6">
                <Sparkles className="w-4 h-4" />
                Powered by Advanced AI
              </div>
              
              <h1 className="text-5xl sm:text-6xl font-bold text-gray-900 mb-6 leading-tight">
                AI Background Removal
                <span className="block text-transparent bg-clip-text bg-gradient-to-r from-indigo-600 to-purple-600">
                  Instant & Automatic
                </span>
              </h1>
              
              <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
                Remove backgrounds from any image using cutting-edge artificial intelligence. 
                Our AI-powered background remover delivers professional results with one-click 
                automatic processing, perfect edge detection, and transparent PNG export.
              </p>
              
              <div className="flex flex-col sm:flex-row gap-4 justify-center">
                <Button asChild size="lg" className="text-lg px-8">
                  <Link href="/extract">
                    Try AI Background Remover
                    <ArrowRight className="ml-2 h-5 w-5" />
                  </Link>
                </Button>
                <Button asChild size="lg" variant="outline" className="text-lg px-8">
                  <Link href="#how-it-works">
                    See How It Works
                  </Link>
                </Button>
              </div>
            </div>
          </div>
        </section>

        {/* Features Grid */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div
              className="text-center mb-12"
            >
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Advanced AI Technology for Perfect Results
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Our AI background removal tool uses state-of-the-art machine learning algorithms 
                trained on millions of images to deliver professional-quality results instantly.
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
              {features.map((feature, index) => (
                <div
                  key={index}
                  className="text-center"
                >
                  <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br from-indigo-500 to-purple-600 text-white rounded-2xl mb-4">
                    <feature.icon className="w-8 h-8" />
                  </div>
                  <h3 className="text-xl font-semibold text-gray-900 mb-2">
                    {feature.title}
                  </h3>
                  <p className="text-gray-600">
                    {feature.description}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* How It Works */}
        <section id="how-it-works" className="py-20 bg-gradient-to-br from-gray-50 to-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div
              className="text-center mb-12"
            >
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                How Our AI Background Remover Works
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Advanced neural networks automatically detect and remove backgrounds 
                with incredible precision in just three simple steps.
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-8">
              {[
                {
                  step: '1',
                  title: 'Upload Your Image',
                  description: 'Simply drag and drop or click to upload any image format'
                },
                {
                  step: '2',
                  title: 'AI Processing',
                  description: 'Our AI automatically detects and removes the background'
                },
                {
                  step: '3',
                  title: 'Download Result',
                  description: 'Get your transparent PNG with perfect edges instantly'
                }
              ].map((item, index) => (
                <div
                  key={index}
                  className="relative"
                >
                  <div className="text-center">
                    <div className="inline-flex items-center justify-center w-12 h-12 bg-gradient-to-br from-indigo-500 to-purple-600 text-white rounded-full text-xl font-bold mb-4">
                      {item.step}
                    </div>
                    <h3 className="text-xl font-semibold text-gray-900 mb-2">
                      {item.title}
                    </h3>
                    <p className="text-gray-600">
                      {item.description}
                    </p>
                  </div>
                  {index < 2 && (
                    <div className="hidden md:block absolute top-12 -right-4 w-8 text-gray-400">
                      <ArrowRight className="w-full h-full" />
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Use Cases */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div
              className="text-center mb-12"
            >
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Perfect for Every Use Case
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Our AI background removal tool adapts to your specific needs, 
                delivering professional results for any application.
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
              {useCases.map((useCase, index) => (
                <div
                  key={index}
                  className="flex items-center gap-3 bg-gray-50 rounded-lg p-4 hover:bg-gray-100 transition-colors"
                >
                  <Check className="w-5 h-5 text-green-600 flex-shrink-0" />
                  <span className="text-gray-700">{useCase}</span>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* CTA Section */}
        <section className="py-20 bg-gradient-to-r from-indigo-600 to-purple-600">
          <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
            <div
            >
              <h2 className="text-3xl sm:text-4xl font-bold text-white mb-4">
                Start Using AI Background Removal Now
              </h2>
              <p className="text-xl text-white/90 mb-8">
                Join thousands of users who trust our AI technology for 
                professional background removal. Free to try, no credit card required.
              </p>
              <Button
                asChild
                size="lg"
                variant="secondary"
                className="text-lg px-8"
              >
                <Link href="/extract">
                  Remove Background with AI
                  <ArrowRight className="ml-2 h-5 w-5" />
                </Link>
              </Button>
            </div>
          </div>
        </section>

        <Footer />
      </div>
    </>
  )
}