import { Metadata } from 'next'
import Link from 'next/link'
import Script from 'next/script'
import Image from 'next/image'
import { Navigation } from '@/components/marketing/Navigation'
import { Footer } from '@/components/marketing/Footer'
import { Button } from '@/components/ui/button'
import { 
  Scissors,
  MousePointer,
  Zap,
  Sparkles,
  Check,
  ArrowRight,
  Image as ImageIcon,
  Wand2,
  Layers,
  Download,
  Edit
} from 'lucide-react'

export const metadata: Metadata = {
  title: 'Cut Out Image Online | Image Cutout Tool | Remove & Extract Objects | SmartyCrop',
  description: 'Cut out images online with AI precision. Extract people, objects, products from photos. Perfect cutout tool for removing backgrounds and isolating subjects. Free image cutter.',
  keywords: [
    'cut out image', 'image cutout', 'cut out photo', 'cutout tool', 'image cutter',
    'extract object from image', 'cut out person from photo', 'remove object from photo',
    'image extraction tool', 'photo cutout online', 'cut and paste image', 'image isolation',
    'object removal tool', 'subject extraction', 'cut out background', 'image cutting tool',
    'photo cutter online', 'extract subject', 'isolate object', 'cutout maker',
    'image cropping tool', 'smart cut tool', 'automatic cutout', 'AI image cutter',
    'precise image cutting', 'professional cutout', 'photo extraction', 'image separator'
  ],
  openGraph: {
    title: 'Cut Out Image - AI-Powered Image Cutout Tool',
    description: 'Instantly cut out any object, person, or product from images with perfect precision.',
    url: 'https://smartycrop.com/cut-out-image',
    siteName: 'SmartyCrop',
    type: 'website',
  },
  alternates: {
    canonical: 'https://smartycrop.com/cut-out-image',
  },
}

const cutoutTypes = [
  {
    title: 'People & Portraits',
    description: 'Cut out people from group photos, selfies, and portraits',
    icon: '👤',
    examples: ['Individual portraits', 'Group photos', 'Full body shots', 'Face cutouts']
  },
  {
    title: 'Products & Objects',
    description: 'Extract products for catalogs and e-commerce listings',
    icon: '📦',
    examples: ['Product photos', 'Furniture', 'Electronics', 'Accessories']
  },
  {
    title: 'Animals & Pets',
    description: 'Perfectly cut out pets with complex fur and features',
    icon: '🐾',
    examples: ['Dogs & cats', 'Birds', 'Exotic pets', 'Wildlife photos']
  },
  {
    title: 'Vehicles',
    description: 'Cut out cars, bikes, and vehicles for listings',
    icon: '🚗',
    examples: ['Cars', 'Motorcycles', 'Boats', 'Aircraft']
  },
  {
    title: 'Text & Logos',
    description: 'Extract text, logos, and graphics from images',
    icon: '✏️',
    examples: ['Company logos', 'Text overlays', 'Watermarks', 'Signatures']
  },
  {
    title: 'Complex Objects',
    description: 'Handle intricate details like hair, glass, and transparency',
    icon: '✨',
    examples: ['Hair strands', 'Glass objects', 'Smoke effects', 'Fine details']
  }
]

const comparisonData = [
  {
    feature: 'Cutting Speed',
    smartycrop: '2 seconds',
    manual: '10-30 minutes',
    photoshop: '5-15 minutes'
  },
  {
    feature: 'Edge Quality',
    smartycrop: 'AI-perfect edges',
    manual: 'Depends on skill',
    photoshop: 'Professional'
  },
  {
    feature: 'Hair/Fur Detail',
    smartycrop: 'Preserved perfectly',
    manual: 'Usually lost',
    photoshop: 'Requires expertise'
  },
  {
    feature: 'Learning Curve',
    smartycrop: 'None',
    manual: 'Moderate',
    photoshop: 'Steep'
  },
  {
    feature: 'Cost',
    smartycrop: 'Free',
    manual: 'Time cost',
    photoshop: '$20+/month'
  }
]

export default function CutOutImagePage() {
  return (
    <>
      <Script
        id="cutout-schema"
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify({
            "@context": "https://schema.org",
            "@type": "SoftwareApplication",
            "name": "SmartyCrop Image Cutout Tool",
            "applicationCategory": "PhotoEditingApplication",
            "description": "AI-powered tool to cut out images and extract objects",
            "offers": {
              "@type": "Offer",
              "price": "0",
              "priceCurrency": "USD"
            },
            "aggregateRating": {
              "@type": "AggregateRating",
              "ratingValue": "4.8",
              "ratingCount": "3421",
              "bestRating": "5"
            },
            "featureList": [
              "AI-powered cutting",
              "Preserves fine details",
              "Instant results",
              "Multiple export formats",
              "Batch processing"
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
            <div className="text-center">
              <div className="inline-flex items-center gap-2 bg-orange-100 text-orange-700 px-4 py-2 rounded-full text-sm font-medium mb-6">
                <Scissors className="w-4 h-4" />
                33,000+ Monthly Users
              </div>
              
              <h1 className="text-5xl sm:text-6xl font-bold text-gray-900 mb-6 leading-tight">
                Cut Out Images
                <span className="block text-transparent bg-clip-text bg-gradient-to-r from-orange-600 to-red-600">
                  With AI Precision
                </span>
              </h1>
              
              <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
                Instantly cut out any object, person, or product from your images. 
                Our AI-powered cutout tool delivers pixel-perfect extraction with 
                preserved edges, hair details, and transparency.
              </p>
              
              <div className="flex flex-col sm:flex-row gap-4 justify-center mb-8">
                <Button asChild size="lg" className="text-lg px-8">
                  <Link href="/extract">
                    Start Cutting Out Images
                    <ArrowRight className="ml-2 h-5 w-5" />
                  </Link>
                </Button>
                <Button asChild size="lg" variant="outline" className="text-lg px-8">
                  <Link href="#examples">
                    See Examples
                  </Link>
                </Button>
              </div>

              <div className="flex items-center justify-center gap-6 text-sm text-gray-600">
                <div className="flex items-center gap-2">
                  <Zap className="w-4 h-4 text-yellow-500" />
                  <span>2-second processing</span>
                </div>
                <div className="flex items-center gap-2">
                  <Sparkles className="w-4 h-4 text-purple-500" />
                  <span>AI precision</span>
                </div>
                <div className="flex items-center gap-2">
                  <Edit className="w-4 h-4 text-blue-500" />
                  <span>No skills needed</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Visual Demonstration */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Perfect Cutouts Every Time
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                No more rough edges, lost details, or hours of manual work
              </p>
            </div>

            <div className="grid lg:grid-cols-2 gap-12 items-center">
              <div className="space-y-6">
                <div className="flex items-start gap-4">
                  <div className="flex-shrink-0 w-12 h-12 bg-orange-100 text-orange-600 rounded-xl flex items-center justify-center">
                    <MousePointer className="w-6 h-6" />
                  </div>
                  <div>
                    <h3 className="text-xl font-semibold text-gray-900 mb-2">
                      One-Click Extraction
                    </h3>
                    <p className="text-gray-600">
                      Just upload your image and let AI do the cutting. No manual selection, 
                      no complex tools, no learning curve.
                    </p>
                  </div>
                </div>

                <div className="flex items-start gap-4">
                  <div className="flex-shrink-0 w-12 h-12 bg-purple-100 text-purple-600 rounded-xl flex items-center justify-center">
                    <Wand2 className="w-6 h-6" />
                  </div>
                  <div>
                    <h3 className="text-xl font-semibold text-gray-900 mb-2">
                      Smart Edge Detection
                    </h3>
                    <p className="text-gray-600">
                      AI accurately detects and preserves complex edges including hair, 
                      fur, transparent objects, and fine details.
                    </p>
                  </div>
                </div>

                <div className="flex items-start gap-4">
                  <div className="flex-shrink-0 w-12 h-12 bg-blue-100 text-blue-600 rounded-xl flex items-center justify-center">
                    <Layers className="w-6 h-6" />
                  </div>
                  <div>
                    <h3 className="text-xl font-semibold text-gray-900 mb-2">
                      Multiple Formats
                    </h3>
                    <p className="text-gray-600">
                      Export your cutouts as transparent PNG, place on new backgrounds, 
                      or download with white background for marketplaces.
                    </p>
                  </div>
                </div>
              </div>

              <div className="relative">
                <div className="grid grid-cols-2 gap-4">
                  <div className="relative aspect-square rounded-xl overflow-hidden shadow-lg">
                    <Image
                      src="/images/portrait-before.webp"
                      alt="Original image before cutting out"
                      fill
                      className="object-cover"
                    />
                    <div className="absolute inset-0 border-2 border-orange-500 border-dashed m-4 rounded-lg" />
                    <div className="absolute bottom-2 left-2 bg-black/70 text-white px-2 py-1 rounded text-sm">
                      Select Area
                    </div>
                  </div>
                  <div className="relative aspect-square rounded-xl overflow-hidden shadow-lg bg-gradient-to-br from-orange-100 to-red-100">
                    <Image
                      src="/images/portrait-after.webp"
                      alt="Cut out result"
                      fill
                      className="object-contain p-4"
                    />
                    <div className="absolute bottom-2 left-2 bg-black/70 text-white px-2 py-1 rounded text-sm">
                      Cut Out Result
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* What You Can Cut Out */}
        <section id="examples" className="py-20 bg-gradient-to-br from-orange-50 to-red-50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Cut Out Anything From Your Images
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                From simple objects to complex subjects with intricate details
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
              {cutoutTypes.map((type, index) => (
                <div
                  key={index}
                  className="bg-white rounded-xl p-6 shadow-md hover:shadow-lg transition-shadow"
                >
                  <div className="text-3xl mb-3">{type.icon}</div>
                  <h3 className="text-xl font-semibold text-gray-900 mb-2">
                    {type.title}
                  </h3>
                  <p className="text-gray-600 mb-4">
                    {type.description}
                  </p>
                  <div className="space-y-1">
                    {type.examples.map((example, idx) => (
                      <div key={idx} className="flex items-center gap-2">
                        <Check className="w-4 h-4 text-green-600 flex-shrink-0" />
                        <span className="text-sm text-gray-600">{example}</span>
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Comparison Table */}
        <section className="py-20 bg-white">
          <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Why Choose SmartyCrop for Cutting Out Images?
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Compare with traditional methods
              </p>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full border-collapse">
                <thead>
                  <tr className="border-b-2 border-gray-200">
                    <th className="text-left py-4 px-4 font-semibold text-gray-900">Feature</th>
                    <th className="py-4 px-4 font-semibold text-orange-600">SmartyCrop AI</th>
                    <th className="py-4 px-4 font-semibold text-gray-600">Manual Tools</th>
                    <th className="py-4 px-4 font-semibold text-gray-600">Photoshop</th>
                  </tr>
                </thead>
                <tbody>
                  {comparisonData.map((row, index) => (
                    <tr key={index} className="border-b border-gray-100">
                      <td className="py-4 px-4 font-medium text-gray-900">{row.feature}</td>
                      <td className="py-4 px-4 text-center text-green-600 font-medium">{row.smartycrop}</td>
                      <td className="py-4 px-4 text-center text-gray-600">{row.manual}</td>
                      <td className="py-4 px-4 text-center text-gray-600">{row.photoshop}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </section>

        {/* Use Cases */}
        <section className="py-20 bg-gradient-to-br from-gray-50 to-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Professional Results for Every Industry
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Trusted by photographers, designers, marketers, and businesses
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
              {[
                {
                  title: 'E-commerce',
                  description: 'Product cutouts for online stores',
                  icon: <ShoppingCart className="w-6 h-6" />
                },
                {
                  title: 'Photography',
                  description: 'Portrait extraction and compositing',
                  icon: <Camera className="w-6 h-6" />
                },
                {
                  title: 'Marketing',
                  description: 'Ad creatives and social media',
                  icon: <TrendingUp className="w-6 h-6" />
                },
                {
                  title: 'Real Estate',
                  description: 'Property and interior cutouts',
                  icon: <Home className="w-6 h-6" />
                },
                {
                  title: 'Education',
                  description: 'Educational materials and presentations',
                  icon: <GraduationCap className="w-6 h-6" />
                },
                {
                  title: 'Graphic Design',
                  description: 'Collages and compositions',
                  icon: <Palette className="w-6 h-6" />
                },
                {
                  title: 'Fashion',
                  description: 'Model and clothing cutouts',
                  icon: <Shirt className="w-6 h-6" />
                },
                {
                  title: 'Print Media',
                  description: 'Magazine and brochure layouts',
                  icon: <Newspaper className="w-6 h-6" />
                }
              ].map((useCase, index) => (
                <div
                  key={index}
                  className="bg-white rounded-xl p-6 border border-gray-200 hover:shadow-md transition-shadow"
                >
                  <div className="inline-flex items-center justify-center w-10 h-10 bg-orange-100 text-orange-600 rounded-lg mb-4">
                    {useCase.icon}
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-1">
                    {useCase.title}
                  </h3>
                  <p className="text-sm text-gray-600">
                    {useCase.description}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Process Section */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Cut Out Images in Seconds
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Simple process, professional results
              </p>
            </div>

            <div className="grid md:grid-cols-4 gap-8">
              {[
                {
                  step: '1',
                  title: 'Upload',
                  description: 'Drop your image or click to browse',
                  icon: <ImageIcon className="w-6 h-6" />
                },
                {
                  step: '2',
                  title: 'AI Processing',
                  description: 'Automatic subject detection and extraction',
                  icon: <Sparkles className="w-6 h-6" />
                },
                {
                  step: '3',
                  title: 'Preview',
                  description: 'Check the cutout quality instantly',
                  icon: <Eye className="w-6 h-6" />
                },
                {
                  step: '4',
                  title: 'Download',
                  description: 'Get PNG with transparent background',
                  icon: <Download className="w-6 h-6" />
                }
              ].map((item, index) => (
                <div key={index} className="text-center">
                  <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br from-orange-500 to-red-500 text-white rounded-2xl mb-4">
                    {item.icon}
                  </div>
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
            <Scissors className="w-16 h-16 text-white mx-auto mb-6" />
            <h2 className="text-3xl sm:text-4xl font-bold text-white mb-4">
              Start Cutting Out Images Now
            </h2>
            <p className="text-xl text-white/90 mb-8">
              No sign-up required. Free to use. Professional results in seconds.
            </p>
            <Button
              asChild
              size="lg"
              variant="secondary"
              className="text-lg px-8"
            >
              <Link href="/extract">
                Cut Out Your First Image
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

// Add missing imports
import { 
  ShoppingCart,
  Camera,
  TrendingUp,
  Home,
  GraduationCap,
  Palette,
  Shirt,
  Newspaper,
  Eye
} from 'lucide-react'