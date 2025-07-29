import { Hero } from "@/components/marketing/Hero"
import { Navigation } from "@/components/marketing/Navigation"
import { ModeShowcase } from "@/components/marketing/ModeShowcase"
import { IconGridDemoEnhanced } from "@/components/marketing/IconGridDemo-enhanced"
import { PortraitDemo } from "@/components/marketing/PortraitDemo"
import { HowItWorks } from "@/components/marketing/HowItWorks"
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
      
      <Hero
        headline="Professional Image Processing Made Simple"
        subheadline="Remove backgrounds, extract icons, and segment objects with cutting-edge AI technology"
        primaryCTA={{ text: "Start Free", href: "/extract" }}
        secondaryCTA={{ text: "View Demo", href: "#demo" }}
      />
      
      <ModeShowcase />
      
      <IconGridDemoEnhanced />
      
      <PortraitDemo />
      
      <HowItWorks />
      
      <Footer />
    </div>
  )
}