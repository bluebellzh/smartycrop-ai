import Link from 'next/link'
import { HeroMinimal } from "@/components/marketing/HeroMinimal"
import { Navigation } from "@/components/marketing/Navigation"
import { ModeShowcaseMinimal } from "@/components/marketing/ModeShowcaseMinimal"
import { IconGridDemoEnhanced } from "@/components/marketing/IconGridDemo-enhanced"
import { PortraitDemoSimple } from "@/components/marketing/PortraitDemoSimple"
import { ObjectDemo } from "@/components/marketing/ObjectDemo"
import { Footer } from "@/components/marketing/Footer"

export const metadata = {
  title: 'SmartyCrop - Professional AI-Powered Image Processing',
  description: 'Remove backgrounds, extract icons, and segment objects with cutting-edge AI technology. Free online tool for designers and developers.',
  keywords: 'AI background remover, icon extractor, object segmentation, image processing',
  openGraph: {
    title: 'SmartyCrop',
    description: 'Professional AI-Powered Image Processing',
    type: 'website',
    url: 'https://smartcrop.ai',
    images: [
      {
        url: '/og-image.jpg',
        width: 1200,
        height: 630,
        alt: 'SmartyCrop - AI-Powered Image Processing',
      },
    ],
  },
  twitter: {
    card: 'summary_large_image',
    title: 'SmartyCrop - Professional AI-Powered Image Processing',
    description: 'Remove backgrounds, extract icons, and segment objects with cutting-edge AI technology',
    images: ['/og-image.jpg'],
  },
}

export default function Home() {
  return (
    <div className="min-h-screen bg-white">
      <Navigation />
      
      <HeroMinimal
        headline="Professional Image Processing Made Simple"
        subheadline="Remove backgrounds, extract icons, and segment objects with cutting-edge AI technology"
        primaryCTA={{ text: "Start Free", href: "/extract" }}
      />
      
      <ModeShowcaseMinimal />
      
      {/* Featured Demo - Icon Extraction */}
      <div id="demo" className="scroll-mt-20">
        <IconGridDemoEnhanced />
      </div>
      
      {/* Additional Demos */}
      <PortraitDemoSimple />
      
      <ObjectDemo />
      
      {/* CTA Section */}
      <section className="py-24 bg-gradient-to-b from-white to-gray-50">
        <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
          <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-6">
            Ready to Transform Your Images?
          </h2>
          <p className="text-xl text-gray-600 mb-8">
            Join thousands of designers and developers using SmartyCrop
          </p>
          <Link
            href="/extract"
            className="inline-flex items-center px-8 py-4 text-lg font-semibold text-white bg-gradient-to-r from-indigo-600 to-purple-600 rounded-2xl hover:from-indigo-700 hover:to-purple-700 transform hover:-translate-y-0.5 transition-all duration-200 shadow-lg hover:shadow-xl"
          >
            Get Started Free
            <svg className="ml-2 w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7l5 5m0 0l-5 5m5-5H6" />
            </svg>
          </Link>
        </div>
      </section>
      
      <Footer />
    </div>
  )
}