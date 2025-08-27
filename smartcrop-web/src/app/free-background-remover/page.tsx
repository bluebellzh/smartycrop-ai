import { Metadata } from 'next'
import Link from 'next/link'
import Script from 'next/script'
import { Navigation } from '@/components/marketing/Navigation'
import { Footer } from '@/components/marketing/Footer'
import { Button } from '@/components/ui/button'
import { 
  Gift,
  Zap,
  Infinity,
  Download,
  Shield,
  Check,
  ArrowRight,
  Star,
  Users
} from 'lucide-react'

export const metadata: Metadata = {
  title: 'Free Background Remover - Remove BG from Images Online Free | SmartyCrop',
  description: 'Free online background remover tool. Remove backgrounds from images instantly without registration. No credit card required. Free transparent PNG downloads with AI-powered background removal.',
  keywords: [
    'free background remover', 'free remove background', 'free bg remover',
    'free transparent background', 'free background eraser', 'free cutout tool',
    'remove background free', 'remove bg free', 'free online background remover',
    'no credit card background remover', 'no registration background removal',
    'free PNG maker', 'free transparent PNG', 'free image background remover',
    'free photo background remover', 'free picture background remover'
  ],
  openGraph: {
    title: 'Free Background Remover - No Credit Card Required',
    description: 'Remove backgrounds from images completely free. No registration, no credit card, instant results.',
    url: 'https://smartycrop.com/free-background-remover',
    siteName: 'SmartyCrop',
    type: 'website',
  },
  alternates: {
    canonical: 'https://smartycrop.com/free-background-remover',
  },
}

const freeFeatures = [
  {
    icon: Gift,
    title: 'Completely Free',
    description: 'No hidden costs, no credit card required, no surprises'
  },
  {
    icon: Zap,
    title: 'Instant Results',
    description: 'Remove backgrounds in seconds with one click'
  },
  {
    icon: Shield,
    title: 'No Registration',
    description: 'Start removing backgrounds immediately, no signup needed'
  },
  {
    icon: Download,
    title: 'Free Downloads',
    description: 'Download transparent PNGs instantly'
  }
]

const comparisonData = [
  { feature: 'Background Removal', free: true, premium: true },
  { feature: 'Transparent PNG Export', free: true, premium: true },
  { feature: 'No Watermarks', free: false, premium: true },
  { feature: 'Processing Speed', free: 'Standard', premium: 'Priority' },
  { feature: 'Batch Processing', free: false, premium: true },
  { feature: 'High Resolution', free: 'Up to 5MP', premium: 'Unlimited' },
  { feature: 'API Access', free: false, premium: true },
  { feature: 'Priority Support', free: false, premium: true }
]

export default function FreeBackgroundRemoverPage() {
  return (
    <>
      <Script
        id="free-background-remover-schema"
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify({
            "@context": "https://schema.org",
            "@type": "SoftwareApplication",
            "name": "SmartyCrop Free Background Remover",
            "applicationCategory": "MultimediaApplication",
            "offers": {
              "@type": "Offer",
              "price": "0",
              "priceCurrency": "USD",
              "availability": "https://schema.org/InStock"
            },
            "featureList": [
              "Free background removal",
              "No registration required",
              "No credit card needed",
              "Instant processing",
              "Transparent PNG export"
            ]
          })
        }}
      />

      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100">
        <Navigation />
        
        {/* Hero Section */}
        <section className="relative overflow-hidden pt-20 pb-32">
          <div className="absolute inset-0 bg-gradient-to-br from-green-500/10 to-emerald-500/10" />
          <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-20">
            <div
              className="text-center"
            >
              <div className="inline-flex items-center gap-2 bg-green-100 text-green-700 px-4 py-2 rounded-full text-sm font-medium mb-6">
                <Gift className="w-4 h-4" />
                100% Free to Use
              </div>
              
              <h1 className="text-5xl sm:text-6xl font-bold text-gray-900 mb-6 leading-tight">
                Free Background Remover
                <span className="block text-transparent bg-clip-text bg-gradient-to-r from-green-600 to-emerald-600">
                  No Credit Card Required
                </span>
              </h1>
              
              <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
                Remove backgrounds from images completely free. No registration, no credit card, 
                no hidden costs. Get instant transparent PNGs with our free online background 
                remover powered by advanced AI technology. Free downloads include a watermark.
              </p>
              
              <div className="flex flex-col sm:flex-row gap-4 justify-center">
                <Button asChild size="lg" className="text-lg px-8">
                  <Link href="/extract">
                    Start Free Background Removal
                    <ArrowRight className="ml-2 h-5 w-5" />
                  </Link>
                </Button>
                <Button asChild size="lg" variant="outline" className="text-lg px-8">
                  <Link href="#features">
                    See What&apos;s Free
                  </Link>
                </Button>
              </div>

              <div className="mt-8 flex items-center justify-center gap-8 text-sm text-gray-600">
                <div className="flex items-center gap-2">
                  <Users className="w-4 h-4" />
                  <span>50,000+ users</span>
                </div>
                <div className="flex items-center gap-2">
                  <Star className="w-4 h-4" />
                  <span>4.8/5 rating</span>
                </div>
                <div className="flex items-center gap-2">
                  <Infinity className="w-4 h-4" />
                  <span>Unlimited free uses</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Features Grid */}
        <section id="features" className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div
              className="text-center mb-12"
            >
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Everything You Need, Completely Free
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                No tricks, no hidden fees. Our free background remover gives you 
                professional results without any cost.
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
              {freeFeatures.map((feature, index) => (
                <div
                  key={index}
                  className="text-center"
                >
                  <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br from-green-500 to-emerald-600 text-white rounded-2xl mb-4">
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

        {/* How to Use Section */}
        <section className="py-20 bg-gradient-to-br from-gray-50 to-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div
              className="text-center mb-12"
            >
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                How to Remove Backgrounds for Free
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Three simple steps to remove any background. No signup, no payment, just results.
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-8">
              {[
                {
                  step: '1',
                  title: 'Upload Image',
                  description: 'Click to upload or drag and drop your image. No registration required.',
                  color: 'from-green-500 to-emerald-500'
                },
                {
                  step: '2',
                  title: 'Automatic Removal',
                  description: 'Our AI instantly removes the background with professional precision.',
                  color: 'from-emerald-500 to-teal-500'
                },
                {
                  step: '3',
                  title: 'Free Download',
                  description: 'Download your transparent PNG immediately. No watermarks, no payment.',
                  color: 'from-teal-500 to-cyan-500'
                }
              ].map((item, index) => (
                <div
                  key={index}
                  className="relative"
                >
                  <div className="text-center">
                    <div className={`inline-flex items-center justify-center w-12 h-12 bg-gradient-to-br ${item.color} text-white rounded-full text-xl font-bold mb-4`}>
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

        {/* Comparison Table */}
        <section className="py-20 bg-white">
          <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
            <div
              className="text-center mb-12"
            >
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Free vs Premium Features
              </h2>
              <p className="text-xl text-gray-600">
                Our free tier includes everything you need for basic background removal
              </p>
            </div>

            <div
              className="bg-white rounded-2xl shadow-xl overflow-hidden"
            >
              <table className="w-full">
                <thead>
                  <tr className="bg-gray-50">
                    <th className="text-left p-4 font-semibold text-gray-900">Feature</th>
                    <th className="text-center p-4 font-semibold text-green-600">Free</th>
                    <th className="text-center p-4 font-semibold text-indigo-600">Premium</th>
                  </tr>
                </thead>
                <tbody>
                  {comparisonData.map((row, index) => (
                    <tr key={index} className="border-t border-gray-100">
                      <td className="p-4 text-gray-700">{row.feature}</td>
                      <td className="p-4 text-center">
                        {typeof row.free === 'boolean' ? (
                          row.free ? (
                            <Check className="w-5 h-5 text-green-600 mx-auto" />
                          ) : (
                            <span className="text-gray-400">—</span>
                          )
                        ) : (
                          <span className="text-gray-600">{row.free}</span>
                        )}
                      </td>
                      <td className="p-4 text-center">
                        {typeof row.premium === 'boolean' ? (
                          row.premium ? (
                            <Check className="w-5 h-5 text-indigo-600 mx-auto" />
                          ) : (
                            <span className="text-gray-400">—</span>
                          )
                        ) : (
                          <span className="text-gray-600">{row.premium}</span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </section>

        {/* FAQ Section */}
        <section className="py-20 bg-gradient-to-br from-gray-50 to-white">
          <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8">
            <div
              className="text-center mb-12"
            >
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Frequently Asked Questions
              </h2>
            </div>

            <div className="space-y-6">
              {[
                {
                  q: 'Is it really free?',
                  a: 'Yes! Basic background removal is completely free with no hidden costs.'
                },
                {
                  q: 'Do I need to create an account?',
                  a: 'No registration required. Start removing backgrounds immediately.'
                },
                {
                  q: 'Are there watermarks on free images?',
                  a: 'Yes, free images include a watermark. Upgrade to premium for watermark-free downloads.'
                },
                {
                  q: 'What file formats are supported?',
                  a: 'We support JPG, PNG, WebP, and most common image formats.'
                }
              ].map((item, index) => (
                <div
                  key={index}
                  className="bg-white rounded-xl p-6 shadow-md"
                >
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">{item.q}</h3>
                  <p className="text-gray-600">{item.a}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* CTA Section */}
        <section className="py-20 bg-gradient-to-r from-green-600 to-emerald-600">
          <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
            <div
            >
              <h2 className="text-3xl sm:text-4xl font-bold text-white mb-4">
                Start Removing Backgrounds for Free
              </h2>
              <p className="text-xl text-white/90 mb-8">
                No signup, no credit card required. Free background removal 
                with watermark. Upgrade anytime for watermark-free results.
              </p>
              <Button
                asChild
                size="lg"
                variant="secondary"
                className="text-lg px-8"
              >
                <Link href="/extract">
                  Try Free Background Remover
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