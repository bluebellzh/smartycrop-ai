import { Metadata } from 'next'
import Link from 'next/link'
import Script from 'next/script'
import Image from 'next/image'
import { Navigation } from '@/components/marketing/Navigation'
import { Footer } from '@/components/marketing/Footer'
import { Button } from '@/components/ui/button'
import { 
  Camera,
  Palette,
  Sparkles,
  Check,
  ArrowRight,
  Image as ImageIcon,
  RefreshCw,
  Layers,
  Download,
  Zap,
} from 'lucide-react'

export const metadata: Metadata = {
  title: 'Photo Background Changer | Change Image Background Online | AI Background Replacement',
  description: 'Change photo backgrounds instantly with AI. Replace, blur, or customize backgrounds for portraits, products, and any image. Professional background changer tool - free and easy to use.',
  keywords: [
    'photo background changer', 'change background', 'background replacement', 'replace background',
    'change photo background', 'background editor', 'image background changer', 'background remover and changer',
    'AI background changer', 'automatic background replacement', 'portrait background changer', 'product background changer',
    'blur background', 'custom background', 'white background maker', 'transparent to solid background',
    'background swap', 'change scenery', 'virtual backgrounds', 'studio background', 'gradient background',
    'background effects', 'professional backgrounds', 'instant background change', 'backdrop replacement'
  ],
  openGraph: {
    title: 'Photo Background Changer - AI-Powered Background Replacement',
    description: 'Instantly change any photo background with AI precision. Perfect for portraits, products, and professional images.',
    url: 'https://smartycrop.com/photo-background-changer',
    siteName: 'SmartyCrop',
    type: 'website',
  },
  alternates: {
    canonical: 'https://smartycrop.com/photo-background-changer',
  },
}

const backgroundOptions = [
  {
    title: 'Solid Colors',
    description: 'Clean white, black, or any custom color',
    icon: '🎨',
    examples: ['Pure white', 'Classic black', 'Brand colors', 'Pastels']
  },
  {
    title: 'Gradients',
    description: 'Professional gradient backgrounds',
    icon: '🌈',
    examples: ['Sunset gradients', 'Corporate blues', 'Vibrant colors', 'Subtle fades']
  },
  {
    title: 'Nature Scenes',
    description: 'Beaches, mountains, forests, and more',
    icon: '🏞️',
    examples: ['Beach sunset', 'Mountain vista', 'Forest path', 'City skyline']
  },
  {
    title: 'Studio Backdrops',
    description: 'Professional photography backgrounds',
    icon: '📸',
    examples: ['Paper rolls', 'Fabric textures', 'Bokeh effects', 'Light patterns']
  },
  {
    title: 'Abstract & Artistic',
    description: 'Creative and unique backgrounds',
    icon: '🎭',
    examples: ['Geometric patterns', 'Watercolors', 'Digital art', 'Textures']
  },
  {
    title: 'Blur Original',
    description: 'Blur the existing background',
    icon: '🔍',
    examples: ['Light blur', 'Heavy bokeh', 'Motion blur', 'Tilt-shift']
  }
]

const useCases = [
  {
    title: 'Professional Headshots',
    description: 'Transform casual photos into professional headshots with studio backgrounds',
    features: ['Office backgrounds', 'Neutral tones', 'Corporate settings', 'LinkedIn ready']
  },
  {
    title: 'E-commerce Products',
    description: 'Create consistent product photos with white or branded backgrounds',
    features: ['Pure white', 'Amazon compliant', 'Brand colors', 'Shadow effects']
  },
  {
    title: 'Social Media Content',
    description: 'Eye-catching backgrounds for Instagram, TikTok, and Facebook posts',
    features: ['Trending styles', 'Seasonal themes', 'Brand consistency', 'Story formats']
  },
  {
    title: 'Real Estate Photos',
    description: 'Enhance property photos with better sky and surroundings',
    features: ['Blue skies', 'Virtual staging', 'Lawn enhancement', 'Twilight effects']
  },
  {
    title: 'Event Photography',
    description: 'Change backgrounds for weddings, parties, and special occasions',
    features: ['Romantic scenes', 'Party themes', 'Custom venues', 'Special effects']
  },
  {
    title: 'ID & Passport Photos',
    description: 'Official document photos with regulation backgrounds',
    features: ['White background', 'Blue background', 'Country specific', 'Size compliance']
  }
]

const features = [
  {
    title: 'AI-Powered Precision',
    description: 'Smart edge detection preserves hair, fur, and fine details perfectly',
    icon: Sparkles
  },
  {
    title: 'Instant Processing',
    description: 'Change backgrounds in seconds, not hours of manual editing',
    icon: Zap
  },
  {
    title: 'Professional Quality',
    description: 'Studio-grade results that look naturally integrated',
    icon: Camera
  },
  {
    title: 'Unlimited Options',
    description: 'Choose from presets or upload your own custom backgrounds',
    icon: Palette
  },
  {
    title: 'Batch Processing',
    description: 'Change backgrounds for multiple photos at once',
    icon: Layers
  },
  {
    title: 'HD Export',
    description: 'Download high-resolution images ready for any use',
    icon: Download
  }
]

export default function PhotoBackgroundChangerPage() {
  return (
    <>
      <Script
        id="background-changer-schema"
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify({
            "@context": "https://schema.org",
            "@type": "SoftwareApplication",
            "name": "SmartyCrop Photo Background Changer",
            "applicationCategory": "PhotoEditingApplication",
            "description": "AI-powered tool to change and replace photo backgrounds instantly",
            "offers": {
              "@type": "Offer",
              "price": "0",
              "priceCurrency": "USD"
            },
            "aggregateRating": {
              "@type": "AggregateRating",
              "ratingValue": "4.9",
              "ratingCount": "2156",
              "bestRating": "5"
            },
            "featureList": [
              "AI background replacement",
              "Custom backgrounds",
              "Blur effects",
              "Batch processing",
              "HD export"
            ]
          })
        }}
      />

      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-purple-50">
        <Navigation />
        
        {/* Hero Section */}
        <section className="relative overflow-hidden pt-20 pb-32">
          <div className="absolute inset-0 bg-gradient-to-br from-blue-500/10 to-purple-500/10" />
          <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-20">
            <div className="text-center">
              <div className="inline-flex items-center gap-2 bg-blue-100 text-blue-700 px-4 py-2 rounded-full text-sm font-medium mb-6">
                <RefreshCw className="w-4 h-4" />
                15,000+ Monthly Users
              </div>
              
              <h1 className="text-5xl sm:text-6xl font-bold text-gray-900 mb-6 leading-tight">
                Change Photo Backgrounds
                <span className="block text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-purple-600">
                  Instantly With AI
                </span>
              </h1>
              
              <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
                Transform any photo with new backgrounds in seconds. From professional headshots 
                to product photos, our AI background changer delivers perfect results every time.
              </p>
              
              <div className="flex flex-col sm:flex-row gap-4 justify-center mb-8">
                <Button asChild size="lg" className="text-lg px-8">
                  <Link href="/extract">
                    Start Changing Backgrounds
                    <ArrowRight className="ml-2 h-5 w-5" />
                  </Link>
                </Button>
                <Button asChild size="lg" variant="outline" className="text-lg px-8">
                  <Link href="#examples">
                    View Examples
                  </Link>
                </Button>
              </div>

              <div className="flex items-center justify-center gap-6 text-sm text-gray-600">
                <div className="flex items-center gap-2">
                  <Zap className="w-4 h-4 text-yellow-500" />
                  <span>Instant results</span>
                </div>
                <div className="flex items-center gap-2">
                  <Sparkles className="w-4 h-4 text-purple-500" />
                  <span>AI precision</span>
                </div>
                <div className="flex items-center gap-2">
                  <Camera className="w-4 h-4 text-blue-500" />
                  <span>Pro quality</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Visual Demo Section */}
        <section id="examples" className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                One Photo, Endless Possibilities
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                See how the same photo transforms with different backgrounds
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
              {[
                { 
                  bg: 'Original', 
                  desc: 'Busy, distracting background',
                  image: '/images/extracted/portrait/portrait-before.webp'
                },
                { 
                  bg: 'Solid Color', 
                  desc: 'Clean, professional look',
                  image: '/images/extracted/portrait/portrait_final_with_background (2).webp'
                },
                { 
                  bg: 'Gradient', 
                  desc: 'Modern, vibrant style',
                  image: '/images/extracted/portrait/portrait_final_with_background (1).webp'
                },
                { 
                  bg: 'Custom Background', 
                  desc: 'Artistic scene replacement',
                  image: '/images/extracted/portrait/portrait_final_with_background (3).webp'
                }
              ].map((item, index) => (
                <div key={index} className="flex flex-col">
                  <div className="relative aspect-[4/5] rounded-xl overflow-hidden shadow-lg bg-gradient-to-br from-blue-100 to-purple-100 group">
                    <Image
                      src={item.image}
                      alt={`${item.bg} background example`}
                      fill
                      className="object-cover"
                    />
                    {index === 0 && (
                      <div className="absolute top-2 left-2 bg-red-500 text-white text-xs px-2 py-1 rounded-full font-medium">
                        Before
                      </div>
                    )}
                    {index > 0 && (
                      <div className="absolute top-2 left-2 bg-green-500 text-white text-xs px-2 py-1 rounded-full font-medium">
                        After
                      </div>
                    )}
                  </div>
                  <div className="mt-4 text-center space-y-1">
                    <h3 className="font-semibold text-gray-900 text-lg">{item.bg}</h3>
                    <p className="text-sm text-gray-600">{item.desc}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Background Options */}
        <section className="py-20 bg-gradient-to-br from-blue-50 to-purple-50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Choose Your Perfect Background
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Thousands of options or upload your own
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
              {backgroundOptions.map((option, index) => (
                <div
                  key={index}
                  className="bg-white rounded-xl p-6 shadow-md hover:shadow-lg transition-shadow"
                >
                  <div className="text-3xl mb-3">{option.icon}</div>
                  <h3 className="text-xl font-semibold text-gray-900 mb-2">
                    {option.title}
                  </h3>
                  <p className="text-gray-600 mb-4">
                    {option.description}
                  </p>
                  <div className="space-y-1">
                    {option.examples.map((example, idx) => (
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

        {/* Use Cases */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Perfect for Every Need
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Professional results for personal and business use
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
              {useCases.map((useCase, index) => (
                <div key={index} className="bg-gradient-to-br from-gray-50 to-white rounded-xl p-6 border border-gray-200">
                  <h3 className="text-xl font-semibold text-gray-900 mb-3">
                    {useCase.title}
                  </h3>
                  <p className="text-gray-600 mb-4">
                    {useCase.description}
                  </p>
                  <ul className="space-y-2">
                    {useCase.features.map((feature, idx) => (
                      <li key={idx} className="flex items-start gap-2">
                        <Check className="w-4 h-4 text-blue-600 flex-shrink-0 mt-0.5" />
                        <span className="text-sm text-gray-600">{feature}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Features Grid */}
        <section className="py-20 bg-gradient-to-br from-purple-50 to-blue-50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Professional Features, Simple Interface
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Everything you need to create stunning images
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
              {features.map((feature, index) => (
                <div key={index} className="bg-white rounded-xl p-6 shadow-md">
                  <div className="inline-flex items-center justify-center w-12 h-12 bg-blue-100 text-blue-600 rounded-xl mb-4">
                    <feature.icon className="w-6 h-6" />
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">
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

        {/* Process Steps */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Change Backgrounds in 3 Simple Steps
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                No technical skills required
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-8">
              {[
                {
                  step: '1',
                  title: 'Upload Photo',
                  description: 'Drop your image or click to browse',
                  icon: ImageIcon
                },
                {
                  step: '2',
                  title: 'Choose Background',
                  description: 'Select from presets or upload custom',
                  icon: Palette
                },
                {
                  step: '3',
                  title: 'Download Result',
                  description: 'Get your transformed photo instantly',
                  icon: Download
                }
              ].map((item, index) => (
                <div key={index} className="text-center">
                  <div className="inline-flex items-center justify-center w-20 h-20 bg-gradient-to-br from-blue-500 to-purple-500 text-white rounded-2xl mb-4">
                    <item.icon className="w-10 h-10" />
                  </div>
                  <h3 className="text-xl font-semibold text-gray-900 mb-2">
                    Step {item.step}: {item.title}
                  </h3>
                  <p className="text-gray-600">
                    {item.description}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Comparison Section */}
        <section className="py-20 bg-gradient-to-br from-gray-50 to-white">
          <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Why Choose SmartyCrop?
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Compare with traditional editing methods
              </p>
            </div>

            <div className="bg-white rounded-2xl shadow-xl overflow-hidden">
              <table className="w-full">
                <thead className="bg-gradient-to-r from-blue-500 to-purple-500 text-white">
                  <tr>
                    <th className="px-6 py-4 text-left">Feature</th>
                    <th className="px-6 py-4 text-center">SmartyCrop</th>
                    <th className="px-6 py-4 text-center">Photoshop</th>
                    <th className="px-6 py-4 text-center">Other Apps</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200">
                  {[
                    ['Processing Time', '3 seconds', '10-30 minutes', '1-5 minutes'],
                    ['Edge Quality', 'AI-perfect', 'Manual precision', 'Basic'],
                    ['Learning Curve', 'None', 'Steep', 'Moderate'],
                    ['Cost', 'Free', '$20+/month', 'Varies'],
                    ['Batch Processing', '✓', 'Complex', 'Limited']
                  ].map((row, index) => (
                    <tr key={index} className="hover:bg-gray-50">
                      <td className="px-6 py-4 font-medium text-gray-900">{row[0]}</td>
                      <td className="px-6 py-4 text-center text-green-600 font-semibold">{row[1]}</td>
                      <td className="px-6 py-4 text-center text-gray-600">{row[2]}</td>
                      <td className="px-6 py-4 text-center text-gray-600">{row[3]}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </section>

        {/* CTA Section */}
        <section className="py-20 bg-gradient-to-r from-blue-600 to-purple-600">
          <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
            <RefreshCw className="w-16 h-16 text-white mx-auto mb-6" />
            <h2 className="text-3xl sm:text-4xl font-bold text-white mb-4">
              Transform Your Photos Today
            </h2>
            <p className="text-xl text-white/90 mb-8">
              Join thousands using our AI background changer for professional results
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Button
                asChild
                size="lg"
                variant="secondary"
                className="text-lg px-8"
              >
                <Link href="/extract">
                  Change Background Now
                  <ArrowRight className="ml-2 h-5 w-5" />
                </Link>
              </Button>
              <Button
                asChild
                size="lg"
                variant="outline"
                className="text-lg px-8 bg-white/10 text-white border-white/30 hover:bg-white/20"
              >
                <Link href="/pricing">
                  View Pricing Plans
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