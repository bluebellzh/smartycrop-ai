import Link from 'next/link'
import Script from 'next/script'
import { HeroWithStyles } from "@/components/marketing/HeroWithStyles"
import { Navigation } from "@/components/marketing/Navigation"
import { ModeShowcaseWithStyles } from "@/components/marketing/ModeShowcaseWithStyles"
import { IconGridDemoEnhanced } from "@/components/marketing/IconGridDemo-enhanced"
import { PortraitDemoSimple } from "@/components/marketing/PortraitDemoSimple"
import { ObjectDemo } from "@/components/marketing/ObjectDemo"
import { StyleComparisonDemo } from "@/components/marketing/StyleComparisonDemo"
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
      
      <HeroWithStyles />
      
      <ModeShowcaseWithStyles />
      
      {/* Style Comparison Demo */}
      <StyleComparisonDemo />
      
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
    </>
  )
}