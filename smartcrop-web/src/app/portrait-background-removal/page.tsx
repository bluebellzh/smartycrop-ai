import { Metadata } from 'next'
import Link from 'next/link'
import Script from 'next/script'
import { Navigation } from '@/components/marketing/Navigation'
import { Footer } from '@/components/marketing/Footer'
import { Button } from '@/components/ui/button'
import { 
  User,
  Camera,
  Sparkles,
  Users,
  Award,
  Scissors,
  Check,
  ArrowRight,
  Heart,
  Briefcase
} from 'lucide-react'

export const metadata: Metadata = {
  title: 'Portrait Background Removal - Remove Background from Photos & Headshots | SmartyCrop',
  description: 'Remove backgrounds from portraits, headshots, and profile pictures with AI precision. Perfect hair cutout, edge refinement, and transparent PNG export for professional photos, LinkedIn profiles, and ID photos.',
  keywords: [
    'portrait background removal', 'portrait cutout', 'headshot background removal',
    'profile picture transparent', 'remove portrait background', 'person cutout',
    'face isolation', 'avatar background removal', 'LinkedIn photo background',
    'professional headshot transparent', 'ID photo background removal',
    'passport photo background', 'hair cutout', 'hair edge detection',
    'portrait transparent PNG', 'people background removal', 'selfie background removal',
    'team photo cutout', 'profile photo editor', 'human cutout'
  ],
  openGraph: {
    title: 'Portrait Background Removal - Professional Photo Tool',
    description: 'Remove backgrounds from portraits and headshots with perfect hair detection. Create professional transparent photos.',
    url: 'https://smartycrop.com/portrait-background-removal',
    siteName: 'SmartyCrop',
    type: 'website',
  },
  alternates: {
    canonical: 'https://smartycrop.com/portrait-background-removal',
  },
}

const features = [
  {
    icon: Scissors,
    title: 'Advanced Hair Detection',
    description: 'Precisely detect and preserve complex hair details and edges'
  },
  {
    icon: Sparkles,
    title: 'Smart Edge Refinement',
    description: 'AI-powered edge smoothing for natural-looking cutouts'
  },
  {
    icon: Camera,
    title: 'Professional Quality',
    description: 'Studio-quality results suitable for professional use'
  },
  {
    icon: Award,
    title: 'Instant Processing',
    description: 'Get perfect portraits with transparent backgrounds in seconds'
  }
]

const useCases = [
  'LinkedIn profile photos',
  'Resume headshots',
  'ID and passport photos',
  'Team member photos',
  'Dating profile pictures',
  'Social media avatars',
  'Business cards',
  'Company directories'
]

export default function PortraitBackgroundRemovalPage() {
  return (
    <>
      <Script
        id="portrait-background-removal-schema"
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify({
            "@context": "https://schema.org",
            "@type": "SoftwareApplication",
            "name": "SmartyCrop Portrait Background Remover",
            "applicationCategory": "PhotoEditingApplication",
            "offers": {
              "@type": "Offer",
              "price": "0",
              "priceCurrency": "USD"
            },
            "featureList": [
              "Portrait background removal",
              "Hair edge detection",
              "Professional headshot editing",
              "ID photo processing",
              "Avatar creation",
              "Batch portrait processing"
            ]
          })
        }}
      />

      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100">
        <Navigation />
        
        {/* Hero Section */}
        <section className="relative overflow-hidden pt-20 pb-32">
          <div className="absolute inset-0 bg-gradient-to-br from-purple-500/10 to-pink-500/10" />
          <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-20">
            <div
              className="text-center"
            >
              <div className="inline-flex items-center gap-2 bg-purple-100 text-purple-700 px-4 py-2 rounded-full text-sm font-medium mb-6">
                <User className="w-4 h-4" />
                Professional Portrait Processing
              </div>
              
              <h1 className="text-5xl sm:text-6xl font-bold text-gray-900 mb-6 leading-tight">
                Portrait Background Removal
                <span className="block text-transparent bg-clip-text bg-gradient-to-r from-purple-600 to-pink-600">
                  Perfect Hair Detection
                </span>
              </h1>
              
              <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
                Remove backgrounds from portraits, headshots, and profile pictures with 
                professional precision. Our AI perfectly handles hair, preserves fine details, 
                and creates transparent PNGs ideal for LinkedIn, resumes, and ID photos.
              </p>
              
              <div className="flex flex-col sm:flex-row gap-4 justify-center">
                <Button asChild size="lg" className="text-lg px-8">
                  <Link href="/extract?mode=portrait">
                    Remove Portrait Background
                    <ArrowRight className="ml-2 h-5 w-5" />
                  </Link>
                </Button>
                <Button asChild size="lg" variant="outline" className="text-lg px-8">
                  <Link href="#hair-detection">
                    See Hair Detection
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
                Advanced Portrait Processing Technology
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Our portrait background remover uses specialized AI trained on millions of 
                portraits to deliver perfect results with complex hair and fine details.
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
              {features.map((feature, index) => (
                <div
                  key={index}
                  className="text-center"
                >
                  <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br from-purple-500 to-pink-600 text-white rounded-2xl mb-4">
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

        {/* Hair Detection Section */}
        <section id="hair-detection" className="py-20 bg-gradient-to-br from-gray-50 to-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="grid lg:grid-cols-2 gap-12 items-center">
              <div
              >
                <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-6">
                  Perfect Hair & Edge Detection
                </h2>
                <p className="text-xl text-gray-600 mb-8">
                  Our advanced AI algorithms excel at detecting and preserving complex hair 
                  details, ensuring natural-looking cutouts even with challenging hairstyles.
                </p>
                <ul className="space-y-4">
                  {[
                    'Curly and wavy hair preservation',
                    'Fine hair strand detection',
                    'Flyaway hair handling',
                    'Beard and facial hair support',
                    'Complex hairstyle processing'
                  ].map((item, index) => (
                    <li
                      key={index}
                      className="flex items-center gap-3"
                    >
                      <Check className="w-5 h-5 text-green-600 flex-shrink-0" />
                      <span className="text-gray-700">{item}</span>
                    </li>
                  ))}
                </ul>
              </div>

              <div
                className="relative"
              >
                <div className="bg-gradient-to-br from-purple-100 to-pink-100 rounded-2xl p-8">
                  <div className="grid grid-cols-2 gap-4">
                    {[User, Users, Heart, Briefcase].map((Icon, index) => (
                      <div
                        key={index}
                        className="bg-white rounded-xl p-6 flex items-center justify-center shadow-md hover:scale-105 transition-transform"
                      >
                        <Icon className="w-12 h-12 text-purple-600" />
                      </div>
                    ))}
                  </div>
                </div>
              </div>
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
                Perfect for Every Portrait Need
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                From professional headshots to social media profiles, our portrait 
                background remover delivers perfect results for any use case.
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
              {useCases.map((useCase, index) => (
                <div
                  key={index}
                  className="flex items-center gap-3 bg-purple-50 rounded-lg p-4 hover:bg-purple-100 transition-colors"
                >
                  <Check className="w-5 h-5 text-purple-600 flex-shrink-0" />
                  <span className="text-gray-700">{useCase}</span>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Professional Use Section */}
        <section className="py-20 bg-gradient-to-br from-gray-50 to-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div
              className="text-center mb-12"
            >
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Professional Quality for Business Use
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Trusted by professionals worldwide for creating high-quality 
                transparent portraits for business and personal use.
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-8">
              {[
                {
                  title: 'Corporate Teams',
                  description: 'Create consistent team photos with clean backgrounds for websites and directories',
                  icon: Users
                },
                {
                  title: 'Job Seekers',
                  description: 'Professional headshots for LinkedIn profiles and resume applications',
                  icon: Briefcase
                },
                {
                  title: 'Content Creators',
                  description: 'Perfect profile pictures for social media and personal branding',
                  icon: Camera
                }
              ].map((item, index) => (
                <div
                  key={index}
                  className="bg-white rounded-2xl p-6 shadow-lg hover:shadow-xl transition-shadow"
                >
                  <item.icon className="w-12 h-12 text-purple-600 mb-4" />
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
        <section className="py-20 bg-gradient-to-r from-purple-600 to-pink-600">
          <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
            <div
            >
              <h2 className="text-3xl sm:text-4xl font-bold text-white mb-4">
                Create Perfect Portrait Cutouts Now
              </h2>
              <p className="text-xl text-white/90 mb-8">
                Professional portrait background removal with perfect hair detection. 
                Start creating transparent portraits today.
              </p>
              <Button
                asChild
                size="lg"
                variant="secondary"
                className="text-lg px-8"
              >
                <Link href="/extract?mode=portrait">
                  Remove Portrait Background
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