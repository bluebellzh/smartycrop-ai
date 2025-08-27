import { Metadata } from 'next'
import Link from 'next/link'
import Script from 'next/script'
import Image from 'next/image'
import { Navigation } from '@/components/marketing/Navigation'
import { Footer } from '@/components/marketing/Footer'
import { Button } from '@/components/ui/button'
import { 
  User,
  Sparkles,
  Heart,
  Home,
  Gift,
  ArrowRight,
  Check,
  Palette,
  Minimize
} from 'lucide-react'

export const metadata: Metadata = {
  title: 'Faceless Portrait Custom | Minimalist Couple Art | Silhouette Portrait | SmartyCrop',
  description: 'Create custom faceless portraits from photos. Minimalist couple art, family silhouettes, and abstract portraits. Perfect for modern home decor and personalized gifts.',
  keywords: [
    'faceless portrait', 'faceless portrait custom', 'minimalist portrait',
    'silhouette portrait', 'abstract portrait', 'faceless couple portrait',
    'faceless family portrait', 'line art portrait', 'minimalist couple art',
    'faceless drawing', 'faceless illustration', 'modern portrait art',
    'minimalist family portrait', 'outline portrait', 'contour portrait',
    'faceless art commission', 'custom faceless art', 'faceless portrait gift',
    'anniversary faceless portrait', 'wedding faceless portrait',
    'faceless portrait from photo', 'minimalist line drawing'
  ],
  openGraph: {
    title: 'Custom Faceless Portraits - Minimalist Art from Photos',
    description: 'Transform your photos into stunning faceless portraits. Perfect for modern decor and personalized gifts.',
    url: 'https://smartycrop.com/faceless-portrait-custom',
    siteName: 'SmartyCrop',
    type: 'website',
  },
  alternates: {
    canonical: 'https://smartycrop.com/faceless-portrait-custom',
  },
}

const useCases = [
  {
    icon: <Heart className="w-6 h-6" />,
    title: 'Couple Portraits',
    description: 'Romantic minimalist art for anniversaries and weddings'
  },
  {
    icon: <Home className="w-6 h-6" />,
    title: 'Home Decor',
    description: 'Modern wall art that complements any interior design'
  },
  {
    icon: <Gift className="w-6 h-6" />,
    title: 'Personalized Gifts',
    description: 'Unique presents for birthdays, holidays, and special occasions'
  }
]

const portfolioExamples = [
  {
    image: '/images/style-samples/one-line-sample.jpg',
    title: 'Couple Line Art',
    description: 'Minimalist couple portrait'
  },
  {
    image: '/images/portrait-after.webp',
    title: 'Family Silhouette',
    description: 'Abstract family portrait'
  },
  {
    image: '/images/before-after/one-line-after.jpg',
    title: 'Single Portrait',
    description: 'Individual faceless art'
  },
  {
    image: '/images/templates/one-line/minimal/preview.jpg',
    title: 'Wedding Portrait',
    description: 'Anniversary gift art'
  }
]

export default function FacelessPortraitCustomPage() {
  return (
    <>
      <Script
        id="faceless-portrait-schema"
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify({
            "@context": "https://schema.org",
            "@type": "Service",
            "name": "Custom Faceless Portrait Service",
            "description": "Create minimalist faceless portraits from photos",
            "provider": {
              "@type": "Organization",
              "name": "SmartyCrop"
            },
            "areaServed": "Worldwide",
            "serviceType": "Digital Art Commission"
          })
        }}
      />

      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100">
        <Navigation />
        
        {/* Hero Section */}
        <section className="relative overflow-hidden pt-20 pb-32">
          <div className="absolute inset-0 bg-gradient-to-br from-indigo-500/10 to-purple-500/10" />
          <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-20">
            <div className="text-center">
              <div className="inline-flex items-center gap-2 bg-indigo-100 text-indigo-700 px-4 py-2 rounded-full text-sm font-medium mb-6">
                <Minimize className="w-4 h-4" />
                Minimalist Portrait Art
              </div>
              
              <h1 className="text-5xl sm:text-6xl font-bold text-gray-900 mb-6 leading-tight">
                Custom Faceless Portraits
                <span className="block text-transparent bg-clip-text bg-gradient-to-r from-indigo-600 to-purple-600">
                  Minimalist Art from Photos
                </span>
              </h1>
              
              <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
                Transform your favorite photos into elegant faceless portraits. Perfect for modern home decor, 
                anniversary gifts, and creating timeless minimalist art that focuses on emotion over detail.
              </p>
              
              <div className="flex flex-col sm:flex-row gap-4 justify-center">
                <Button asChild size="lg" className="text-lg px-8">
                  <Link href="/templates">
                    Create Faceless Portrait
                    <ArrowRight className="ml-2 h-5 w-5" />
                  </Link>
                </Button>
                <Button asChild size="lg" variant="outline" className="text-lg px-8">
                  <Link href="#examples">
                    View Examples
                  </Link>
                </Button>
              </div>

              <div className="mt-8 flex items-center justify-center gap-6 text-sm text-gray-600">
                <div className="flex items-center gap-2">
                  <User className="w-4 h-4" />
                  <span>15,000+ portraits created</span>
                </div>
                <div className="flex items-center gap-2">
                  <Sparkles className="w-4 h-4" />
                  <span>Instant generation</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* What Are Faceless Portraits */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="grid lg:grid-cols-2 gap-12 items-center">
              <div>
                <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-6">
                  What Are Faceless Portraits?
                </h2>
                <div className="prose prose-lg text-gray-600">
                  <p className="mb-4">
                    Faceless portraits are a modern art style that captures the essence of a moment 
                    without showing facial features. This minimalist approach creates timeless, 
                    elegant artwork that focuses on body language, connection, and emotion.
                  </p>
                  <p className="mb-4">
                    Popular for couple portraits, family art, and modern home decor, faceless 
                    portraits offer a unique way to preserve memories while maintaining privacy 
                    and artistic sophistication.
                  </p>
                  <ul className="space-y-2 mt-6">
                    <li className="flex items-start gap-3">
                      <Check className="w-5 h-5 text-green-600 flex-shrink-0 mt-1" />
                      <span>Clean, minimalist aesthetic perfect for any decor</span>
                    </li>
                    <li className="flex items-start gap-3">
                      <Check className="w-5 h-5 text-green-600 flex-shrink-0 mt-1" />
                      <span>Focuses on posture, gesture, and connection</span>
                    </li>
                    <li className="flex items-start gap-3">
                      <Check className="w-5 h-5 text-green-600 flex-shrink-0 mt-1" />
                      <span>Timeless style that never goes out of fashion</span>
                    </li>
                    <li className="flex items-start gap-3">
                      <Check className="w-5 h-5 text-green-600 flex-shrink-0 mt-1" />
                      <span>Perfect for gifts and personal keepsakes</span>
                    </li>
                  </ul>
                </div>
              </div>
              <div className="relative">
                <div className="grid grid-cols-2 gap-4">
                  <div className="aspect-square rounded-xl overflow-hidden shadow-lg">
                    <Image
                      src="/images/style-samples/one-line-sample.jpg"
                      alt="Faceless couple portrait"
                      width={300}
                      height={300}
                      className="object-cover"
                    />
                  </div>
                  <div className="aspect-square rounded-xl overflow-hidden shadow-lg mt-8">
                    <Image
                      src="/images/before-after/one-line-after.jpg"
                      alt="Minimalist line art portrait"
                      width={300}
                      height={300}
                      className="object-cover"
                    />
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Portfolio Gallery */}
        <section id="examples" className="py-20 bg-gradient-to-br from-indigo-50 to-purple-50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Faceless Portrait Examples
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Browse our collection of custom faceless portraits created from real photos
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
              {portfolioExamples.map((example, index) => (
                <div
                  key={index}
                  className="group cursor-pointer"
                >
                  <div className="aspect-square rounded-xl overflow-hidden shadow-lg hover:shadow-xl transition-all">
                    <div className="relative w-full h-full">
                      <Image
                        src={example.image}
                        alt={example.title}
                        fill
                        className="object-cover group-hover:scale-105 transition-transform duration-300"
                      />
                      <div className="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent opacity-0 group-hover:opacity-100 transition-opacity">
                        <div className="absolute bottom-0 p-4 text-white">
                          <h3 className="font-semibold">{example.title}</h3>
                          <p className="text-sm opacity-90">{example.description}</p>
                        </div>
                      </div>
                    </div>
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
                Perfect For Every Occasion
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Faceless portraits make meaningful gifts and stunning decor pieces
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-8">
              {useCases.map((useCase, index) => (
                <div
                  key={index}
                  className="text-center"
                >
                  <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br from-indigo-500 to-purple-600 text-white rounded-2xl mb-4">
                    {useCase.icon}
                  </div>
                  <h3 className="text-xl font-semibold text-gray-900 mb-2">
                    {useCase.title}
                  </h3>
                  <p className="text-gray-600">
                    {useCase.description}
                  </p>
                </div>
              ))}
            </div>

            <div className="mt-16 bg-gradient-to-br from-indigo-50 to-purple-50 rounded-3xl p-8">
              <h3 className="text-2xl font-bold text-center mb-8 text-gray-900">
                Popular Occasions for Faceless Portraits
              </h3>
              <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4">
                {[
                  'Anniversary Gifts',
                  'Wedding Presents',
                  'Valentine&apos;s Day',
                  'Mother&apos;s Day',
                  'Father&apos;s Day',
                  'Birthday Gifts',
                  'Housewarming',
                  'Christmas Gifts'
                ].map((occasion, index) => (
                  <div key={index} className="flex items-center gap-2 bg-white rounded-lg px-4 py-3">
                    <Check className="w-4 h-4 text-green-600" />
                    <span className="text-gray-700">{occasion}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </section>

        {/* How It Works */}
        <section className="py-20 bg-gradient-to-br from-gray-50 to-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Create Your Faceless Portrait
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Transform any photo into minimalist art in three simple steps
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-8">
              {[
                {
                  step: '1',
                  title: 'Upload Your Photo',
                  description: 'Choose any photo with clear subjects. Works best with couple or family photos.',
                  color: 'from-indigo-500 to-blue-500'
                },
                {
                  step: '2',
                  title: 'Select Line Art Style',
                  description: 'Choose our one-line art style for authentic faceless portrait results.',
                  color: 'from-blue-500 to-purple-500'
                },
                {
                  step: '3',
                  title: 'Download Your Art',
                  description: 'Get your faceless portrait instantly. Perfect for printing or digital use.',
                  color: 'from-purple-500 to-pink-500'
                }
              ].map((item, index) => (
                <div key={index} className="text-center">
                  <div className={`inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br ${item.color} text-white rounded-2xl text-xl font-bold mb-4`}>
                    {item.step}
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

        {/* FAQ Section */}
        <section className="py-20 bg-white">
          <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8">
            <h2 className="text-3xl font-bold text-center mb-12 text-gray-900">
              Frequently Asked Questions
            </h2>
            <div className="space-y-6">
              {[
                {
                  q: 'What exactly is a faceless portrait?',
                  a: 'A faceless portrait is a minimalist art style that depicts people without showing facial features, focusing instead on body language, posture, and connection.'
                },
                {
                  q: 'Can you create faceless portraits for multiple people?',
                  a: 'Yes! We can create faceless portraits for couples, families, friends, or any group photo you provide.'
                },
                {
                  q: 'What photo works best for faceless portraits?',
                  a: 'Photos with clear body positions and interesting poses work best. Couple photos, family photos, or any photo where the subjects&apos; interaction is visible.'
                },
                {
                  q: 'How is this different from regular portrait art?',
                  a: 'Faceless portraits focus on the overall composition and emotion rather than facial details, creating a more abstract and modern artistic interpretation.'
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
        <section className="py-20 bg-gradient-to-r from-indigo-600 to-purple-600">
          <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
            <div>
              <Palette className="w-16 h-16 text-white mx-auto mb-6" />
              <h2 className="text-3xl sm:text-4xl font-bold text-white mb-4">
                Start Creating Your Faceless Portrait
              </h2>
              <p className="text-xl text-white/90 mb-8">
                Join thousands who have transformed their photos into stunning minimalist art
              </p>
              <Button
                asChild
                size="lg"
                variant="secondary"
                className="text-lg px-8"
              >
                <Link href="/templates">
                  Create Faceless Portrait Now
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