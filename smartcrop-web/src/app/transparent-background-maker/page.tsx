import { Metadata } from 'next'
import Link from 'next/link'
import Script from 'next/script'
import Image from 'next/image'
import { Navigation } from '@/components/marketing/Navigation'
import { Footer } from '@/components/marketing/Footer'
import { Button } from '@/components/ui/button'
import { 
  Layers,
  Download,
  Sparkles,
  Zap,
  Shield,
  Check,
  ArrowRight,
  Image as ImageIcon,
  FileImage,
  MousePointer
} from 'lucide-react'

export const metadata: Metadata = {
  title: 'Transparent Background Maker | Make Image Background Transparent | SmartyCrop',
  description: 'Make any image background transparent online. Create PNG with transparent background for logos, products, portraits. Free transparent background maker with instant results.',
  keywords: [
    'transparent background maker', 'make background transparent', 'transparent background',
    'png transparent background', 'remove background transparent', 'transparent png maker',
    'make image transparent', 'transparent background online', 'transparent background generator',
    'create transparent background', 'convert to transparent background', 'transparent background tool',
    'make png transparent', 'transparent background editor', 'transparent background app',
    'image transparency tool', 'background transparency', 'make logo transparent',
    'transparent background converter', 'transparent image maker', 'alpha channel editor',
    'png transparency', 'transparent background software', 'clear background maker',
    'transparent background free', 'instant transparent background', 'automatic transparent background'
  ],
  openGraph: {
    title: 'Transparent Background Maker - Create PNG with Transparent Background',
    description: 'Instantly make any image background transparent. Perfect for logos, products, and designs.',
    url: 'https://smartycrop.com/transparent-background-maker',
    siteName: 'SmartyCrop',
    type: 'website',
  },
  alternates: {
    canonical: 'https://smartycrop.com/transparent-background-maker',
  },
}

const useCases = [
  {
    icon: '🛍️',
    title: 'E-commerce Products',
    description: 'Create transparent PNGs for product listings and catalogs'
  },
  {
    icon: '🎨',
    title: 'Logo Design',
    description: 'Make logos with transparent backgrounds for any use'
  },
  {
    icon: '👤',
    title: 'Profile Pictures',
    description: 'Remove backgrounds from headshots and portraits'
  },
  {
    icon: '🖼️',
    title: 'Graphic Design',
    description: 'Prepare images for compositions and collages'
  },
  {
    icon: '🌐',
    title: 'Web Design',
    description: 'Create website assets with transparent backgrounds'
  },
  {
    icon: '📱',
    title: 'App Development',
    description: 'Generate transparent icons and UI elements'
  }
]

const features = [
  {
    title: 'Instant Processing',
    description: 'Get transparent backgrounds in seconds, not minutes',
    icon: <Zap className="w-5 h-5" />
  },
  {
    title: 'Perfect Edges',
    description: 'AI preserves hair, fur, and complex edges perfectly',
    icon: <Sparkles className="w-5 h-5" />
  },
  {
    title: 'High Resolution',
    description: 'Maintain original image quality up to 4K resolution',
    icon: <ImageIcon className="w-5 h-5" />
  },
  {
    title: 'True Transparency',
    description: 'Real alpha channel transparency, not white backgrounds',
    icon: <Layers className="w-5 h-5" />
  },
  {
    title: 'Batch Processing',
    description: 'Make multiple images transparent at once',
    icon: <FileImage className="w-5 h-5" />
  },
  {
    title: 'No Watermarks',
    description: 'Download clean transparent PNGs without branding',
    icon: <Shield className="w-5 h-5" />
  }
]

export default function TransparentBackgroundMakerPage() {
  return (
    <>
      <Script
        id="transparent-background-schema"
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify({
            "@context": "https://schema.org",
            "@type": "SoftwareApplication",
            "name": "SmartyCrop Transparent Background Maker",
            "applicationCategory": "PhotoEditingApplication",
            "description": "Online tool to make image backgrounds transparent",
            "offers": {
              "@type": "Offer",
              "price": "0",
              "priceCurrency": "USD"
            },
            "aggregateRating": {
              "@type": "AggregateRating",
              "ratingValue": "4.9",
              "ratingCount": "5234",
              "bestRating": "5"
            },
            "featureList": [
              "Instant transparent background creation",
              "PNG with alpha channel",
              "Batch processing",
              "HD quality preservation",
              "No watermarks"
            ]
          })
        }}
      />

      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100">
        <Navigation />
        
        {/* Hero Section */}
        <section className="relative overflow-hidden pt-20 pb-32">
          <div className="absolute inset-0">
            <div className="absolute inset-0 bg-gradient-to-br from-purple-500/10 via-transparent to-blue-500/10" />
            <div className="absolute top-20 -right-20 w-96 h-96 bg-purple-200/20 rounded-full blur-3xl" />
            <div className="absolute -bottom-20 -left-20 w-96 h-96 bg-blue-200/20 rounded-full blur-3xl" />
          </div>
          
          <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-20">
            <div className="text-center">
              <div className="inline-flex items-center gap-2 bg-purple-100 text-purple-700 px-4 py-2 rounded-full text-sm font-medium mb-6">
                <Layers className="w-4 h-4" />
                60,000+ Monthly Users
              </div>
              
              <h1 className="text-5xl sm:text-6xl font-bold text-gray-900 mb-6 leading-tight">
                Transparent Background
                <span className="block text-transparent bg-clip-text bg-gradient-to-r from-purple-600 to-blue-600">
                  Maker Online
                </span>
              </h1>
              
              <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
                Instantly make any image background transparent. Create perfect PNG files 
                with transparent backgrounds for logos, products, portraits, and designs. 
                No software needed - works in your browser.
              </p>
              
              <div className="flex flex-col sm:flex-row gap-4 justify-center mb-8">
                <Button asChild size="lg" className="text-lg px-8">
                  <Link href="/extract">
                    Make Background Transparent
                    <ArrowRight className="ml-2 h-5 w-5" />
                  </Link>
                </Button>
                <Button asChild size="lg" variant="outline" className="text-lg px-8">
                  <Link href="#how-it-works">
                    How It Works
                  </Link>
                </Button>
              </div>

              <div className="flex items-center justify-center gap-6 text-sm text-gray-600">
                <div className="flex items-center gap-2">
                  <Zap className="w-4 h-4 text-yellow-500" />
                  <span>Instant results</span>
                </div>
                <div className="flex items-center gap-2">
                  <Shield className="w-4 h-4 text-green-500" />
                  <span>100% automatic</span>
                </div>
                <div className="flex items-center gap-2">
                  <Download className="w-4 h-4 text-blue-500" />
                  <span>PNG download</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Visual Demo Section */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="grid lg:grid-cols-2 gap-12 items-center">
              <div>
                <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-6">
                  True Transparency, Not White Backgrounds
                </h2>
                <p className="text-lg text-gray-600 mb-6">
                  Our AI creates real transparent PNGs with alpha channels. Perfect for:
                </p>
                <ul className="space-y-3 mb-8">
                  <li className="flex items-start gap-3">
                    <Check className="w-5 h-5 text-green-600 flex-shrink-0 mt-0.5" />
                    <span className="text-gray-700">Overlaying images on any background color or pattern</span>
                  </li>
                  <li className="flex items-start gap-3">
                    <Check className="w-5 h-5 text-green-600 flex-shrink-0 mt-0.5" />
                    <span className="text-gray-700">Creating professional presentations and documents</span>
                  </li>
                  <li className="flex items-start gap-3">
                    <Check className="w-5 h-5 text-green-600 flex-shrink-0 mt-0.5" />
                    <span className="text-gray-700">Designing websites with layered graphics</span>
                  </li>
                  <li className="flex items-start gap-3">
                    <Check className="w-5 h-5 text-green-600 flex-shrink-0 mt-0.5" />
                    <span className="text-gray-700">Making stickers, decals, and print materials</span>
                  </li>
                </ul>
                <Button asChild size="lg">
                  <Link href="/extract">
                    Try It Free
                    <ArrowRight className="ml-2 h-5 w-5" />
                  </Link>
                </Button>
              </div>
              
              <div className="relative">
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-4">
                    <div className="relative aspect-square rounded-xl overflow-hidden shadow-lg">
                      <Image
                        src="/images/portrait-before.webp"
                        alt="Original image with background"
                        fill
                        className="object-cover"
                      />
                      <div className="absolute bottom-2 left-2 bg-black/70 text-white px-2 py-1 rounded text-sm">
                        Original
                      </div>
                    </div>
                    <div className="relative aspect-square rounded-xl overflow-hidden shadow-lg bg-gradient-to-br from-purple-100 to-blue-100">
                      <Image
                        src="/images/portrait-after.webp"
                        alt="Transparent background result"
                        fill
                        className="object-contain p-4"
                      />
                      <div className="absolute bottom-2 left-2 bg-black/70 text-white px-2 py-1 rounded text-sm">
                        Transparent PNG
                      </div>
                    </div>
                  </div>
                  <div className="space-y-4 mt-8">
                    <div className="relative aspect-square rounded-xl overflow-hidden shadow-lg bg-gradient-to-br from-green-100 to-yellow-100">
                      <Image
                        src="/images/portrait-after.webp"
                        alt="Transparent on colored background"
                        fill
                        className="object-contain p-4"
                      />
                      <div className="absolute bottom-2 left-2 bg-black/70 text-white px-2 py-1 rounded text-sm">
                        Any Background
                      </div>
                    </div>
                    <div className="relative aspect-square rounded-xl overflow-hidden shadow-lg bg-gradient-to-br from-pink-100 to-purple-100">
                      <Image
                        src="/images/portrait-after.webp"
                        alt="Transparent on pattern"
                        fill
                        className="object-contain p-4"
                      />
                      <div className="absolute bottom-2 left-2 bg-black/70 text-white px-2 py-1 rounded text-sm">
                        Pattern Overlay
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Features Grid */}
        <section className="py-20 bg-gradient-to-br from-purple-50 to-blue-50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Professional Transparent Backgrounds Made Easy
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Advanced AI technology that delivers perfect results every time
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
              {features.map((feature, index) => (
                <div
                  key={index}
                  className="bg-white rounded-xl p-6 shadow-md hover:shadow-lg transition-shadow"
                >
                  <div className="inline-flex items-center justify-center w-10 h-10 bg-purple-100 text-purple-600 rounded-lg mb-4">
                    {feature.icon}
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

        {/* Use Cases */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Perfect for Every Project
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                From professional design to personal projects
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
              {useCases.map((useCase, index) => (
                <div
                  key={index}
                  className="bg-gradient-to-br from-gray-50 to-white rounded-xl p-6 border border-gray-200 hover:shadow-md transition-shadow"
                >
                  <div className="text-3xl mb-3">{useCase.icon}</div>
                  <h3 className="text-xl font-semibold text-gray-900 mb-2">
                    {useCase.title}
                  </h3>
                  <p className="text-gray-600">
                    {useCase.description}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* How It Works */}
        <section id="how-it-works" className="py-20 bg-gradient-to-br from-gray-50 to-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Make Backgrounds Transparent in 3 Steps
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                No skills needed - our AI does all the work
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-8">
              {[
                {
                  step: '1',
                  title: 'Upload Image',
                  description: 'Drop your image or click to upload. Supports JPG, PNG, WebP.',
                  icon: <MousePointer className="w-6 h-6" />,
                  color: 'from-purple-500 to-blue-500'
                },
                {
                  step: '2',
                  title: 'AI Processing',
                  description: 'Our AI instantly detects and removes the background.',
                  icon: <Sparkles className="w-6 h-6" />,
                  color: 'from-blue-500 to-green-500'
                },
                {
                  step: '3',
                  title: 'Download PNG',
                  description: 'Get your transparent PNG file ready to use anywhere.',
                  icon: <Download className="w-6 h-6" />,
                  color: 'from-green-500 to-purple-500'
                }
              ].map((item, index) => (
                <div key={index} className="text-center">
                  <div className={`inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br ${item.color} text-white rounded-2xl mb-4`}>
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

            <div className="text-center mt-12">
              <Button asChild size="lg" className="text-lg px-8">
                <Link href="/extract">
                  Start Making Transparent PNGs
                  <ArrowRight className="ml-2 h-5 w-5" />
                </Link>
              </Button>
            </div>
          </div>
        </section>

        {/* FAQ Section */}
        <section className="py-20 bg-white">
          <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8">
            <h2 className="text-3xl font-bold text-center mb-12 text-gray-900">
              Frequently Asked Questions
            </h2>
            <div className="space-y-6">
              {[
                {
                  q: 'What file formats support transparent backgrounds?',
                  a: 'PNG is the most common format for transparent backgrounds. WebP also supports transparency. JPG/JPEG files cannot have transparent backgrounds.'
                },
                {
                  q: 'How is this different from a white background?',
                  a: 'A transparent background (alpha channel) allows the image to be placed over any background. A white background is a solid color that will show as white.'
                },
                {
                  q: 'Can I make logos transparent?',
                  a: 'Yes! Our tool is perfect for making logo backgrounds transparent. It preserves fine details and works with any logo design.'
                },
                {
                  q: 'Does it work with complex backgrounds?',
                  a: 'Our AI handles complex backgrounds including gradients, patterns, and busy scenes. It accurately detects subjects even in challenging images.'
                },
                {
                  q: 'What&apos;s the maximum image size?',
                  a: 'We support images up to 25MB and 4K resolution. The output maintains the original image quality.'
                }
              ].map((item, index) => (
                <div key={index} className="bg-gray-50 rounded-xl p-6">
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">{item.q}</h3>
                  <p className="text-gray-600">{item.a}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* CTA Section */}
        <section className="py-20 bg-gradient-to-r from-purple-600 to-blue-600">
          <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
            <Layers className="w-16 h-16 text-white mx-auto mb-6" />
            <h2 className="text-3xl sm:text-4xl font-bold text-white mb-4">
              Ready to Make Your Images Transparent?
            </h2>
            <p className="text-xl text-white/90 mb-8">
              Join millions creating transparent PNGs with SmartyCrop
            </p>
            <Button
              asChild
              size="lg"
              variant="secondary"
              className="text-lg px-8"
            >
              <Link href="/extract">
                Make Background Transparent Now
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