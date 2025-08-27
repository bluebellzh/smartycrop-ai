import { Metadata } from 'next'
import Link from 'next/link'
import Script from 'next/script'
import { Navigation } from '@/components/marketing/Navigation'
import { Footer } from '@/components/marketing/Footer'
import { Button } from '@/components/ui/button'
import { 
  Layers,
  Zap,
  Clock,
  FolderOpen,
  Download,
  Settings,
  Check,
  ArrowRight,
  Package,
  BarChart3,
  Award
} from 'lucide-react'

export const metadata: Metadata = {
  title: 'Batch Background Removal - Coming Soon | SmartyCrop',
  description: 'Coming Soon: Remove backgrounds from multiple images at once. Batch process hundreds of photos with consistent quality. Bulk background removal for e-commerce, photographers, and businesses.',
  keywords: [
    'batch background removal', 'bulk background removal', 'multiple image background removal',
    'batch remove background', 'bulk remove bg', 'mass background removal',
    'batch image processing', 'bulk photo editor', 'multiple photo background remover',
    'batch PNG maker', 'bulk transparent background', 'batch cutout tool',
    'automated batch processing', 'bulk image background remover',
    'batch photo background removal', 'mass image processing'
  ],
  openGraph: {
    title: 'Batch Background Removal - Process Multiple Images at Once',
    description: 'Remove backgrounds from hundreds of images simultaneously. Perfect for e-commerce, photography, and bulk processing.',
    url: 'https://smartycrop.com/batch-background-removal',
    siteName: 'SmartyCrop',
    type: 'website',
  },
  alternates: {
    canonical: 'https://smartycrop.com/batch-background-removal',
  },
}

const features = [
  {
    icon: Layers,
    title: 'Bulk Upload',
    description: 'Upload hundreds of images at once via drag-and-drop or folder selection'
  },
  {
    icon: Zap,
    title: 'Parallel Processing',
    description: 'Process multiple images simultaneously for maximum speed'
  },
  {
    icon: Settings,
    title: 'Consistent Settings',
    description: 'Apply the same settings across all images for uniform results'
  },
  {
    icon: Download,
    title: 'Bulk Download',
    description: 'Download all processed images as a ZIP file with one click'
  }
]

const useCases = [
  'E-commerce product catalogs',
  'Photography portfolios',
  'Real estate listings',
  'Fashion lookbooks',
  'School photo processing',
  'Event photography'
]

const stats = [
  { value: '1000+', label: 'Images per batch' },
  { value: '10x', label: 'Faster than manual' },
  { value: '99%', label: 'Accuracy rate' },
  { value: '24/7', label: 'Processing available' }
]

export default function BatchBackgroundRemovalPage() {
  return (
    <>
      <Script
        id="batch-background-removal-schema"
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify({
            "@context": "https://schema.org",
            "@type": "SoftwareApplication",
            "name": "SmartyCrop Batch Background Remover",
            "applicationCategory": "MultimediaApplication",
            "offers": {
              "@type": "Offer",
              "price": "0",
              "priceCurrency": "USD"
            },
            "featureList": [
              "Batch background removal",
              "Bulk image processing",
              "Parallel processing",
              "ZIP download",
              "Consistent quality",
              "API access"
            ]
          })
        }}
      />

      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100">
        <Navigation />
        
        {/* Hero Section */}
        <section className="relative overflow-hidden pt-20 pb-32">
          <div className="absolute inset-0 bg-gradient-to-br from-orange-500/10 to-red-500/10" />
          <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-20">
            <div
              className="text-center"
            >
              <div className="inline-flex items-center gap-2 bg-yellow-100 text-yellow-800 px-4 py-2 rounded-full text-sm font-medium mb-6">
                <Clock className="w-4 h-4" />
                Coming Soon
              </div>
              
              <h1 className="text-5xl sm:text-6xl font-bold text-gray-900 mb-6 leading-tight">
                Batch Background Removal
                <span className="block text-transparent bg-clip-text bg-gradient-to-r from-orange-600 to-red-600">
                  Coming Soon
                </span>
              </h1>
              
              <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
                Soon you&apos;ll be able to remove backgrounds from multiple images simultaneously with our upcoming batch processing tool. 
                Perfect for e-commerce, photographers, and businesses needing to process large 
                volumes of images with consistent, professional results.
              </p>
              
              <div className="flex flex-col sm:flex-row gap-4 justify-center">
                <Button disabled size="lg" className="text-lg px-8 opacity-60 cursor-not-allowed">
                  Coming Soon
                  <Clock className="ml-2 h-5 w-5" />
                </Button>
                <Button asChild size="lg" variant="outline" className="text-lg px-8">
                  <Link href="/extract">
                    Try Single Image Removal
                  </Link>
                </Button>
              </div>
            </div>
          </div>
        </section>

        {/* Stats Section */}
        <section className="py-12 bg-white border-y border-gray-200">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
              {stats.map((stat, index) => (
                <div
                  key={index}
                  className="text-center"
                >
                  <div className="text-3xl font-bold text-gray-900">{stat.value}</div>
                  <div className="text-sm text-gray-600 mt-1">{stat.label}</div>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Features Grid */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            {/* Coming Soon Notice */}
            <div className="mb-12 bg-yellow-50 border border-yellow-200 rounded-xl p-6 max-w-3xl mx-auto">
              <div className="flex items-center justify-center gap-3">
                <Clock className="w-6 h-6 text-yellow-600" />
                <p className="text-lg font-medium text-yellow-800">
                  This feature is under development and will be available soon
                </p>
              </div>
            </div>
            
            <div
              className="text-center mb-12"
            >
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Built for High-Volume Processing
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Our batch background removal tool is optimized for speed and consistency, 
                handling large volumes with enterprise-grade reliability.
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
              {features.map((feature, index) => (
                <div
                  key={index}
                  className="text-center"
                >
                  <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br from-orange-500 to-red-600 text-white rounded-2xl mb-4">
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
                How Batch Processing Will Work
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                When available, you&apos;ll be able to process hundreds of images as easily as processing one. 
                Our streamlined workflow will save hours of manual work.
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-8">
              {[
                {
                  icon: FolderOpen,
                  step: '1',
                  title: 'Upload Batch',
                  description: 'Select multiple images or entire folders. Support for ZIP uploads.',
                  color: 'from-orange-500 to-red-500'
                },
                {
                  icon: Zap,
                  step: '2',
                  title: 'Batch Process',
                  description: 'AI processes all images simultaneously with consistent quality.',
                  color: 'from-red-500 to-pink-500'
                },
                {
                  icon: Download,
                  step: '3',
                  title: 'Bulk Download',
                  description: 'Download all results as individual files or a convenient ZIP.',
                  color: 'from-pink-500 to-purple-500'
                }
              ].map((item, index) => (
                <div
                  key={index}
                  className="relative"
                >
                  <div className="text-center">
                    <div className={`inline-flex items-center justify-center w-20 h-20 bg-gradient-to-br ${item.color} text-white rounded-2xl mb-4`}>
                      <item.icon className="w-10 h-10" />
                    </div>
                    <div className="absolute top-0 right-1/2 transform translate-x-1/2 -translate-y-2">
                      <span className="text-4xl font-bold text-gray-200">{item.step}</span>
                    </div>
                    <h3 className="text-xl font-semibold text-gray-900 mb-2">
                      {item.title}
                    </h3>
                    <p className="text-gray-600">
                      {item.description}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Use Cases */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="grid lg:grid-cols-2 gap-12 items-center">
              <div
              >
                <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-6">
                  Perfect for High-Volume Industries
                </h2>
                <p className="text-xl text-gray-600 mb-8">
                  Whether you&apos;re managing an e-commerce store, photography business, 
                  or marketing agency, our batch processing saves valuable time and resources.
                </p>
                <div className="grid sm:grid-cols-2 gap-4">
                  {useCases.map((useCase, index) => (
                    <div
                      key={index}
                      className="flex items-center gap-3"
                    >
                      <Check className="w-5 h-5 text-green-600 flex-shrink-0" />
                      <span className="text-gray-700">{useCase}</span>
                    </div>
                  ))}
                </div>
              </div>

              <div
                className="relative"
              >
                <div className="bg-gradient-to-br from-orange-100 to-red-100 rounded-2xl p-8">
                  <div className="grid grid-cols-2 gap-4">
                    {[Package, Clock, BarChart3, Settings].map((Icon, index) => (
                      <div
                        key={index}
                        className="bg-white rounded-xl p-6 flex items-center justify-center shadow-md hover:scale-105 transition-transform"
                      >
                        <Icon className="w-12 h-12 text-orange-600" />
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Efficiency Section */}
        <section className="py-20 bg-gradient-to-br from-gray-50 to-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div
              className="text-center mb-12"
            >
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Save Time and Money with Batch Processing
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Manual background removal takes 3-5 minutes per image. 
                Our batch processor handles 100 images in the same time.
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-8">
              {[
                {
                  title: 'Time Savings',
                  metric: '95%',
                  description: 'Reduction in processing time compared to manual editing',
                  icon: Clock
                },
                {
                  title: 'Cost Efficiency',
                  metric: '80%',
                  description: 'Lower cost than hiring photo editors or doing it manually',
                  icon: BarChart3
                },
                {
                  title: 'Quality Consistency',
                  metric: '100%',
                  description: 'Same high-quality results across all processed images',
                  icon: Award
                }
              ].map((item, index) => (
                <div
                  key={index}
                  className="bg-white rounded-2xl p-6 shadow-lg text-center"
                >
                  <item.icon className="w-12 h-12 text-orange-600 mx-auto mb-4" />
                  <div className="text-3xl font-bold text-gray-900 mb-2">{item.metric}</div>
                  <h3 className="text-xl font-semibold text-gray-900 mb-2">
                    {item.title}
                  </h3>
                  <p className="text-gray-600">
                    {item.description}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* CTA Section */}
        <section className="py-20 bg-gradient-to-r from-orange-600 to-red-600">
          <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
            <div
            >
              <h2 className="text-3xl sm:text-4xl font-bold text-white mb-4">
                Batch Processing Coming Soon
              </h2>
              <p className="text-xl text-white/90 mb-8">
                We&apos;re working hard to bring you batch background removal. 
                In the meantime, try our single image processor.
              </p>
              <Button
                asChild
                size="lg"
                variant="secondary"
                className="text-lg px-8"
              >
                <Link href="/extract">
                  Try Single Image Removal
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