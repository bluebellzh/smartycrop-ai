import { Metadata } from 'next'
import Link from 'next/link'
import Script from 'next/script'
import Image from 'next/image'
import { Navigation } from '@/components/marketing/Navigation'
import { Footer } from '@/components/marketing/Footer'
import { Button } from '@/components/ui/button'
import { 
  ShoppingCart,
  Package,
  TrendingUp,
  Clock,
  Shield,
  Zap,
  Check,
  ArrowRight,
  Download,
  Globe,
  DollarSign,
  Camera
} from 'lucide-react'

export const metadata: Metadata = {
  title: 'E-commerce Product Photo Background Removal | Product Photography Editing | SmartyCrop',
  description: 'Professional background removal for e-commerce product photos. Perfect for Amazon, Shopify, eBay sellers. Bulk processing, white background, transparent PNG. Increase sales with clean product images.',
  keywords: [
    'ecommerce background removal', 'product photo editing', 'ecommerce photo editing',
    'amazon product photos', 'shopify product images', 'ebay listing photos',
    'product photography background removal', 'white background product photos',
    'transparent background products', 'product catalog images', 'marketplace photos',
    'bulk product photo editing', 'product image optimization', 'ecommerce photography',
    'online store photos', 'product listing images', 'retail product photos',
    'wholesale product images', 'dropshipping photos', 'inventory photos',
    'product shoot editing', 'commercial product photography', 'catalog photography',
    'product photo retouching', 'ecommerce image requirements', 'marketplace image specs'
  ],
  openGraph: {
    title: 'E-commerce Product Background Removal - Boost Sales with Clean Images',
    description: 'Professional background removal for product photos. Perfect for Amazon, Shopify, and eBay sellers.',
    url: 'https://smartycrop.com/ecommerce-background-removal',
    siteName: 'SmartyCrop',
    type: 'website',
  },
  alternates: {
    canonical: 'https://smartycrop.com/ecommerce-background-removal',
  },
}

const marketplaceSpecs = [
  {
    name: 'Amazon',
    requirements: 'White background, 85% product fill, 1000x1000px minimum',
    icon: '🛒'
  },
  {
    name: 'Shopify',
    requirements: 'Transparent PNG support, consistent sizing, HD quality',
    icon: '🏪'
  },
  {
    name: 'eBay',
    requirements: 'Clean background, multiple angles, 500x500px minimum',
    icon: '🏬'
  },
  {
    name: 'Etsy',
    requirements: 'Natural or white background, lifestyle shots supported',
    icon: '🎨'
  }
]

const benefits = [
  {
    stat: '38%',
    label: 'Higher conversion rate',
    description: 'Clean product images increase buyer confidence'
  },
  {
    stat: '90%',
    label: 'Time saved',
    description: 'vs manual editing in Photoshop'
  },
  {
    stat: '22%',
    label: 'More sales',
    description: 'Professional images drive purchases'
  },
  {
    stat: '1000+',
    label: 'Images per hour',
    description: 'Bulk processing capability'
  }
]

export default function EcommerceBackgroundRemovalPage() {
  return (
    <>
      <Script
        id="ecommerce-schema"
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify({
            "@context": "https://schema.org",
            "@type": "SoftwareApplication",
            "name": "SmartyCrop E-commerce Background Removal",
            "applicationCategory": "PhotoEditingApplication",
            "description": "Professional background removal tool for e-commerce product photos",
            "offers": {
              "@type": "Offer",
              "price": "0",
              "priceCurrency": "USD"
            },
            "aggregateRating": {
              "@type": "AggregateRating",
              "ratingValue": "4.9",
              "ratingCount": "2847",
              "bestRating": "5"
            }
          })
        }}
      />

      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100">
        <Navigation />
        
        {/* Hero Section */}
        <section className="relative overflow-hidden pt-20 pb-32">
          <div className="absolute inset-0 bg-gradient-to-br from-blue-500/10 to-purple-500/10" />
          <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-20">
            <div className="text-center">
              <div className="inline-flex items-center gap-2 bg-blue-100 text-blue-700 px-4 py-2 rounded-full text-sm font-medium mb-6">
                <ShoppingCart className="w-4 h-4" />
                Trusted by 50,000+ Online Sellers
              </div>
              
              <h1 className="text-5xl sm:text-6xl font-bold text-gray-900 mb-6 leading-tight">
                E-commerce Product
                <span className="block text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-purple-600">
                  Background Removal
                </span>
              </h1>
              
              <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
                Professional product photo editing for Amazon, Shopify, eBay, and all 
                e-commerce platforms. Get marketplace-ready images with perfect white or 
                transparent backgrounds in seconds.
              </p>
              
              <div className="flex flex-col sm:flex-row gap-4 justify-center">
                <Button asChild size="lg" className="text-lg px-8">
                  <Link href="/extract">
                    Start Editing Products
                    <ArrowRight className="ml-2 h-5 w-5" />
                  </Link>
                </Button>
                <Button asChild size="lg" variant="outline" className="text-lg px-8">
                  <Link href="#bulk-processing">
                    Bulk Processing
                    <Package className="ml-2 h-5 w-5" />
                  </Link>
                </Button>
              </div>

              <div className="mt-8 flex items-center justify-center gap-6 text-sm text-gray-600">
                <div className="flex items-center gap-2">
                  <Zap className="w-4 h-4 text-yellow-500" />
                  <span>Instant processing</span>
                </div>
                <div className="flex items-center gap-2">
                  <Shield className="w-4 h-4 text-green-500" />
                  <span>Marketplace compliant</span>
                </div>
                <div className="flex items-center gap-2">
                  <Clock className="w-4 h-4 text-blue-500" />
                  <span>Bulk upload</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Marketplace Requirements */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Meet Every Marketplace Requirement
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Automatically format your product photos to match each platform&apos;s specifications
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
              {marketplaceSpecs.map((marketplace, index) => (
                <div
                  key={index}
                  className="bg-gradient-to-br from-gray-50 to-white rounded-xl p-6 border border-gray-200"
                >
                  <div className="text-3xl mb-3">{marketplace.icon}</div>
                  <h3 className="text-xl font-semibold text-gray-900 mb-2">
                    {marketplace.name}
                  </h3>
                  <p className="text-sm text-gray-600">
                    {marketplace.requirements}
                  </p>
                  <div className="mt-4 flex items-center text-green-600">
                    <Check className="w-4 h-4 mr-1" />
                    <span className="text-sm font-medium">Auto-optimized</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Benefits with Stats */}
        <section className="py-20 bg-gradient-to-br from-blue-50 to-purple-50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Boost Your E-commerce Success
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Professional product images directly impact your sales and conversion rates
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
              {benefits.map((benefit, index) => (
                <div key={index} className="text-center">
                  <div className="text-4xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-purple-600 mb-2">
                    {benefit.stat}
                  </div>
                  <div className="text-lg font-semibold text-gray-900 mb-1">
                    {benefit.label}
                  </div>
                  <p className="text-sm text-gray-600">
                    {benefit.description}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Features Grid */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                E-commerce Optimized Features
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Everything you need for professional product photography
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-8">
              {[
                {
                  icon: <Camera className="w-6 h-6" />,
                  title: 'Multiple Product Types',
                  description: 'Clothing, electronics, jewelry, furniture - handles all product categories',
                  features: ['Apparel on mannequins', 'Reflective surfaces', 'Complex shapes', 'Multi-angle shots']
                },
                {
                  icon: <Package className="w-6 h-6" />,
                  title: 'Bulk Processing',
                  description: 'Process entire product catalogs at once with consistent quality',
                  features: ['Batch upload', 'ZIP file support', 'Folder processing', 'API integration']
                },
                {
                  icon: <Globe className="w-6 h-6" />,
                  title: 'Multi-Marketplace',
                  description: 'Export optimized for different marketplace requirements',
                  features: ['Platform presets', 'Size variations', 'Format options', 'Naming conventions']
                },
                {
                  icon: <TrendingUp className="w-6 h-6" />,
                  title: 'Sales Optimization',
                  description: 'Features proven to increase conversion rates',
                  features: ['Shadow preservation', 'Color correction', 'Edge refinement', 'Consistent lighting']
                },
                {
                  icon: <DollarSign className="w-6 h-6" />,
                  title: 'Cost Effective',
                  description: 'Save on professional photography and editing costs',
                  features: ['No photographers needed', 'Instant results', 'Unlimited revisions', 'No subscriptions']
                },
                {
                  icon: <Download className="w-6 h-6" />,
                  title: 'Export Options',
                  description: 'Download in any format your platform requires',
                  features: ['PNG transparent', 'JPG white background', 'WebP optimized', 'Custom dimensions']
                }
              ].map((feature, index) => (
                <div
                  key={index}
                  className="bg-gradient-to-br from-gray-50 to-white rounded-xl p-6 border border-gray-200"
                >
                  <div className="inline-flex items-center justify-center w-12 h-12 bg-blue-100 text-blue-600 rounded-xl mb-4">
                    {feature.icon}
                  </div>
                  <h3 className="text-xl font-semibold text-gray-900 mb-2">
                    {feature.title}
                  </h3>
                  <p className="text-gray-600 mb-4">
                    {feature.description}
                  </p>
                  <ul className="space-y-2">
                    {feature.features.map((item, idx) => (
                      <li key={idx} className="flex items-start gap-2">
                        <Check className="w-4 h-4 text-green-600 flex-shrink-0 mt-0.5" />
                        <span className="text-sm text-gray-600">{item}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Use Cases */}
        <section className="py-20 bg-gradient-to-br from-gray-50 to-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Perfect for Every E-commerce Business
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                From solo entrepreneurs to enterprise retailers
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
              {[
                {
                  title: 'Online Retailers',
                  description: 'Create consistent product catalogs with professional white backgrounds',
                  imageBefore: '/images/object-before.webp',
                  imageAfter: '/images/object-after.webp'
                },
                {
                  title: 'Dropshippers',
                  description: 'Quickly edit supplier images to match your brand standards',
                  imageBefore: '/images/object-before.webp',
                  imageAfter: '/images/object-after.webp'
                },
                {
                  title: 'Manufacturers',
                  description: 'Prepare product photos for B2B catalogs and wholesale listings',
                  imageBefore: '/images/object-before.webp',
                  imageAfter: '/images/object-after.webp'
                },
                {
                  title: 'Fashion Brands',
                  description: 'Professional background removal for apparel and accessories',
                  imageBefore: '/images/object-before.webp',
                  imageAfter: '/images/object-after.webp'
                },
                {
                  title: 'Handmade Sellers',
                  description: 'Clean backgrounds for Etsy and craft marketplace listings',
                  imageBefore: '/images/object-before.webp',
                  imageAfter: '/images/object-after.webp'
                },
                {
                  title: 'Agencies',
                  description: 'Bulk process client product photos with consistent quality',
                  imageBefore: '/images/object-before.webp',
                  imageAfter: '/images/object-after.webp'
                }
              ].map((useCase, index) => (
                <div
                  key={index}
                  className="bg-white rounded-xl shadow-lg overflow-hidden hover:shadow-xl transition-shadow group"
                >
                  <div className="aspect-video relative bg-gradient-to-br from-blue-100 to-purple-100 overflow-hidden">
                    <Image
                      src={useCase.imageBefore}
                      alt={`${useCase.title} - Before`}
                      fill
                      className="object-cover transition-opacity duration-300 group-hover:opacity-0"
                    />
                    <Image
                      src={useCase.imageAfter}
                      alt={`${useCase.title} - After`}
                      fill
                      className="object-cover opacity-0 transition-opacity duration-300 group-hover:opacity-100"
                    />
                    <div className="absolute top-2 right-2 bg-black/70 text-white text-xs px-2 py-1 rounded">
                      Hover to see result
                    </div>
                  </div>
                  <div className="p-6">
                    <h3 className="text-xl font-semibold text-gray-900 mb-2">
                      {useCase.title}
                    </h3>
                    <p className="text-gray-600 mb-3">
                      {useCase.description}
                    </p>
                    <div className="flex items-center gap-2">
                      <span className="bg-green-100 text-green-700 text-xs px-2 py-1 rounded">
                        Background Removal
                      </span>
                      <span className="bg-blue-100 text-blue-700 text-xs px-2 py-1 rounded">
                        More features coming soon
                      </span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Bulk Processing Section */}
        <section id="bulk-processing" className="py-20 bg-gradient-to-r from-blue-600 to-purple-600">
          <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
            <Package className="w-16 h-16 text-white mx-auto mb-6" />
            <h2 className="text-3xl sm:text-4xl font-bold text-white mb-4">
              Bulk Product Photo Processing
            </h2>
            <p className="text-xl text-white/90 mb-8">
              Process hundreds of product images at once. Perfect for large catalogs, 
              seasonal updates, and inventory management.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Button
                asChild
                size="lg"
                variant="secondary"
                className="text-lg px-8"
              >
                <Link href="/batch-background-removal">
                  Learn About Bulk Processing
                  <ArrowRight className="ml-2 h-5 w-5" />
                </Link>
              </Button>
              <Button
                asChild
                size="lg"
                className="bg-white/10 text-white border-white/20 hover:bg-white/20 text-lg px-8"
              >
                <Link href="/pricing">
                  View Pricing
                </Link>
              </Button>
            </div>
          </div>
        </section>

        {/* CTA Section */}
        <section className="py-20 bg-white">
          <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
            <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
              Start Selling More with Better Product Photos
            </h2>
            <p className="text-xl text-gray-600 mb-8">
              Join thousands of successful e-commerce sellers using SmartyCrop
            </p>
            <Button
              asChild
              size="lg"
              className="text-lg px-8"
            >
              <Link href="/extract">
                Remove Background from Products
                <ArrowRight className="ml-2 h-5 w-5" />
              </Link>
            </Button>
          </div>
        </section>

        <Footer />
      </div>
    </>
  )
}