import { Navigation } from "@/components/marketing/Navigation"
import { Footer } from "@/components/marketing/Footer"
import { PricingSection } from "@/components/pricing/PricingSection"

export default function PricingPage() {
  return (
    <div className="min-h-screen bg-gradient-to-b from-purple-50 via-white to-purple-50">
      <Navigation />
      <main className="pt-20">
        <PricingSection />
      </main>
      <Footer />
    </div>
  )
}