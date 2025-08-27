import { Metadata } from 'next'
import Link from 'next/link'
import Script from 'next/script'
import { Navigation } from '@/components/marketing/Navigation'
import { Footer } from '@/components/marketing/Footer'
import { Button } from '@/components/ui/button'
import { 
  Grid3X3,
  Package,
  Smartphone,
  Globe,
  Layers,
  Check,
  ArrowRight,
  Palette,
  FileImage
} from 'lucide-react'

export const metadata: Metadata = {
  title: 'Icon Background Removal - Remove Background from Icons & Logos | SmartyCrop',
  description: 'Remove backgrounds from icons, logos, and app icons instantly. Create transparent PNG icons with perfect edges. Professional icon background remover for favicons, app icons, logo extraction, and brand assets.',
  keywords: [
    'icon background removal', 'icon transparent background', 'remove icon background',
    'app icon transparent', 'app icon background removal', 'iOS icon transparent',
    'Android icon transparent', 'favicon transparent background', 'favicon background removal',
    'logo background removal', 'logo transparent PNG', 'remove logo background',
    'brand asset extraction', 'icon PNG transparent', 'icon cutout',
    'icon no background', 'app icon transparency', 'icon extraction',
    'sprite sheet extraction', 'icon grid extraction', 'bulk icon processing'
  ],
  openGraph: {
    title: 'Icon Background Removal - Professional Icon & Logo Tool',
    description: 'Remove backgrounds from icons and logos instantly. Create transparent PNGs for apps, websites, and brands.',
    url: 'https://smartycrop.com/icon-background-removal',
    siteName: 'SmartyCrop',
    type: 'website',
  },
  alternates: {
    canonical: 'https://smartycrop.com/icon-background-removal',
  },
}

const features = [
  {
    icon: Grid3X3,
    title: 'Grid Detection',
    description: 'Automatically detect and extract icons from sprite sheets and grids'
  },
  {
    icon: Layers,
    title: 'Perfect Transparency',
    description: 'Preserve alpha channels and create clean transparent backgrounds'
  },
  {
    icon: Package,
    title: 'Batch Processing',
    description: 'Process multiple icons at once with consistent quality'
  },
  {
    icon: FileImage,
    title: 'Multiple Formats',
    description: 'Export as PNG, SVG, or ICO with optimized file sizes'
  }
]

const iconTypes = [
  'App Store icons',
  'Google Play icons',
  'Website favicons',
  'Social media logos',
  'Brand logos',
  'UI icon sets',
  'Emoji & stickers',
  'Game sprites'
]

export default function IconBackgroundRemovalPage() {
  return (
    <>
      <Script
        id="icon-background-removal-schema"
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify({
            "@context": "https://schema.org",
            "@type": "SoftwareApplication",
            "name": "SmartyCrop Icon Background Remover",
            "applicationCategory": "GraphicsApplication",
            "offers": {
              "@type": "Offer",
              "price": "0",
              "priceCurrency": "USD"
            },
            "featureList": [
              "Icon background removal",
              "Logo transparency",
              "Favicon extraction",
              "App icon processing",
              "Grid detection",
              "Batch icon export"
            ]
          })
        }}
      />

      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100">
        <Navigation />
        
        {/* Hero Section */}
        <section className="relative overflow-hidden pt-20 pb-32">
          <div className="absolute inset-0 bg-gradient-to-br from-blue-500/10 to-indigo-500/10" />
          <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-20">
            <div
              className="text-center"
            >
              <div className="inline-flex items-center gap-2 bg-blue-100 text-blue-700 px-4 py-2 rounded-full text-sm font-medium mb-6">
                <Grid3X3 className="w-4 h-4" />
                Professional Icon Processing
              </div>
              
              <h1 className="text-5xl sm:text-6xl font-bold text-gray-900 mb-6 leading-tight">
                Icon Background Removal
                <span className="block text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-indigo-600">
                  Logos, Apps & Favicons
                </span>
              </h1>
              
              <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
                Remove backgrounds from icons, logos, and app icons with precision. 
                Create transparent PNG icons perfect for websites, apps, and brand materials. 
                Extract multiple icons from grids and sprite sheets automatically.
              </p>
              
              <div className="flex flex-col sm:flex-row gap-4 justify-center">
                <Button asChild size="lg" className="text-lg px-8">
                  <Link href="/extract?mode=icon">
                    Remove Icon Backgrounds
                    <ArrowRight className="ml-2 h-5 w-5" />
                  </Link>
                </Button>
                <Button asChild size="lg" variant="outline" className="text-lg px-8">
                  <Link href="#examples">
                    View Examples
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
                Specialized for Icons & Logos
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Our icon background remover is optimized for app icons, logos, favicons, 
                and UI elements with features designed specifically for icon processing.
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
              {features.map((feature, index) => (
                <div
                  key={index}
                  className="text-center"
                >
                  <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br from-blue-500 to-indigo-600 text-white rounded-2xl mb-4">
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

        {/* Icon Types */}
        <section className="py-20 bg-gradient-to-br from-gray-50 to-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="grid lg:grid-cols-2 gap-12 items-center">
              <div
              >
                <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-6">
                  Perfect for All Icon Types
                </h2>
                <p className="text-xl text-gray-600 mb-8">
                  Whether you&apos;re working with app icons, brand logos, or UI elements, 
                  our tool delivers transparent backgrounds with pixel-perfect precision.
                </p>
                <div className="grid sm:grid-cols-2 gap-4">
                  {iconTypes.map((type, index) => (
                    <div
                      key={index}
                      className="flex items-center gap-3"
                    >
                      <Check className="w-5 h-5 text-green-600 flex-shrink-0" />
                      <span className="text-gray-700">{type}</span>
                    </div>
                  ))}
                </div>
              </div>

              <div
                className="relative"
              >
                <div className="grid grid-cols-3 gap-4">
                  {[Smartphone, Globe, Package, Palette, FileImage, Grid3X3].map((Icon, index) => (
                    <div
                      key={index}
                      className="bg-white rounded-2xl shadow-lg p-6 flex items-center justify-center hover:scale-105 transition-transform"
                    >
                      <Icon className="w-12 h-12 text-indigo-600" />
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Use Cases */}
        <section id="examples" className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div
              className="text-center mb-12"
            >
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Common Icon Background Removal Use Cases
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                From app developers to designers, our tool helps professionals 
                create transparent icons for every platform and purpose.
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-8">
              {[
                {
                  title: 'App Development',
                  description: 'Create transparent app icons for iOS and Android app stores',
                  icon: Smartphone
                },
                {
                  title: 'Web Design',
                  description: 'Generate favicon and logo files with transparent backgrounds',
                  icon: Globe
                },
                {
                  title: 'Brand Assets',
                  description: 'Extract and prepare logo variations for marketing materials',
                  icon: Palette
                }
              ].map((item, index) => (
                <div
                  key={index}
                  className="bg-gray-50 rounded-2xl p-6 hover:bg-gray-100 transition-colors"
                >
                  <item.icon className="w-12 h-12 text-indigo-600 mb-4" />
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
        <section className="py-20 bg-gradient-to-r from-blue-600 to-indigo-600">
          <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
            <div
            >
              <h2 className="text-3xl sm:text-4xl font-bold text-white mb-4">
                Start Removing Icon Backgrounds Now
              </h2>
              <p className="text-xl text-white/90 mb-8">
                Perfect for developers, designers, and marketers who need 
                transparent icons and logos. Try it free today.
              </p>
              <Button
                asChild
                size="lg"
                variant="secondary"
                className="text-lg px-8"
              >
                <Link href="/extract?mode=icon">
                  Extract Icons Now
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