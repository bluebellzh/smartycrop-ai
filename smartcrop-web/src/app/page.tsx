import Link from 'next/link'
import Script from 'next/script'
import { HeroMinimal } from "@/components/marketing/HeroMinimal"
import { Navigation } from "@/components/marketing/Navigation"
import { ModeShowcaseMinimal } from "@/components/marketing/ModeShowcaseMinimal"
import { IconGridDemoEnhanced } from "@/components/marketing/IconGridDemo-enhanced"
import { PortraitDemoSimple } from "@/components/marketing/PortraitDemoSimple"
import { ObjectDemo } from "@/components/marketing/ObjectDemo"
import { Footer } from "@/components/marketing/Footer"
import { organizationSchema, websiteSchema, softwareApplicationSchema } from "@/lib/seo-schemas"


export default function Home() {
  return (
    <>
      <Script
        id="structured-data"
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify([
            organizationSchema,
            websiteSchema,
            softwareApplicationSchema
          ])
        }}
      />
      <div className="min-h-screen bg-white">
      <Navigation />
      
      <HeroMinimal
        headline="AI-Powered Image Processing & Art Generation"
        subheadline="Remove backgrounds, extract icons, and transform portraits into stunning one-line art, watercolors, and oil paintings"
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
      
      {/* AI Art Styles Section */}
      <section className="py-24 bg-gradient-to-b from-gray-50 to-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-4xl sm:text-5xl font-bold text-gray-900 mb-6">
              Transform Portraits into Art
            </h2>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto">
              NEW: Convert your photos into stunning artistic styles with our AI-powered art generator
            </p>
          </div>
          
          <div className="grid md:grid-cols-3 gap-8">
            <Link href="/styles/one-line" className="group">
              <div className="bg-white rounded-2xl shadow-lg hover:shadow-xl transition-all duration-300 overflow-hidden">
                <div className="h-48 bg-gradient-to-br from-purple-600 to-pink-600 flex items-center justify-center">
                  <svg className="w-24 h-24 text-white" viewBox="0 0 100 100" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M30,70 Q50,20 70,70" />
                  </svg>
                </div>
                <div className="p-6">
                  <h3 className="text-xl font-bold text-gray-900 mb-2">One-Line Art</h3>
                  <p className="text-gray-600">Minimalist continuous line drawings perfect for modern decor and tattoo designs</p>
                </div>
              </div>
            </Link>
            
            <Link href="/styles/watercolor" className="group">
              <div className="bg-white rounded-2xl shadow-lg hover:shadow-xl transition-all duration-300 overflow-hidden">
                <div className="h-48 bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center">
                  <div className="w-24 h-24 rounded-full bg-white/30 backdrop-blur-sm"></div>
                </div>
                <div className="p-6">
                  <h3 className="text-xl font-bold text-gray-900 mb-2">Watercolor Painting</h3>
                  <p className="text-gray-600">Soft, dreamy watercolor effects ideal for gifts and memorial portraits</p>
                </div>
              </div>
            </Link>
            
            <Link href="/styles/oil-painting" className="group">
              <div className="bg-white rounded-2xl shadow-lg hover:shadow-xl transition-all duration-300 overflow-hidden">
                <div className="h-48 bg-gradient-to-br from-amber-500 to-orange-600 flex items-center justify-center">
                  <div className="w-24 h-24 bg-white/20 rounded-lg transform rotate-12"></div>
                </div>
                <div className="p-6">
                  <h3 className="text-xl font-bold text-gray-900 mb-2">Oil Painting</h3>
                  <p className="text-gray-600">Classical and impressionist oil painting styles for timeless portraits</p>
                </div>
              </div>
            </Link>
          </div>
          
          <div className="text-center mt-12">
            <Link
              href="/styles"
              className="inline-flex items-center px-8 py-4 text-lg font-semibold text-white bg-gradient-to-r from-purple-600 to-pink-600 rounded-2xl hover:from-purple-700 hover:to-pink-700 transform hover:-translate-y-0.5 transition-all duration-200 shadow-lg hover:shadow-xl"
            >
              Explore All Art Styles
              <svg className="ml-2 w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7l5 5m0 0l-5 5m5-5H6" />
              </svg>
            </Link>
          </div>
        </div>
      </section>
      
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
    </>
  )
}