import { Metadata } from 'next'
import Link from 'next/link'
import Script from 'next/script'
import Image from 'next/image'
import { Navigation } from '@/components/marketing/Navigation'
import { Footer } from '@/components/marketing/Footer'
import { Breadcrumbs } from '@/components/seo/Breadcrumbs'
import { Button } from '@/components/ui/button'
import { 
  Home,
  Camera,
  Sparkles,
  Check,
  ArrowRight,
  Clock,
  DollarSign,
  TrendingUp,
  Eye,
  Building,
  Star
} from 'lucide-react'

export const metadata: Metadata = {
  title: 'Real Estate Agent Headshots | Realtor Profile Pictures | SmartyCrop',
  description: 'Professional headshots for real estate agents, realtors, and brokers. Create stunning agent profile pictures, brokerage headshots, and listing agent photos for MLS and marketing materials.',
  keywords: [
    // Real Estate Professional Keywords
    'real estate agent headshot', 'realtor headshot', 'real estate agent photo', 'realtor profile picture',
    'broker portrait', 'brokerage headshots', 'property agent portrait', 'real estate professional headshot',
    'listing agent photo', 'buyer agent headshot', 'real estate broker photo', 'realtor portrait',
    'MLS agent photo', 'real estate agent profile', 'agent marketing materials', 'real estate team photos',
    // Specific Agent Types
    'residential realtor headshot', 'commercial broker portrait', 'luxury real estate agent photo',
    'property management headshot', 'real estate investor portrait', 'mortgage broker headshot',
    // Professional Uses
    'real estate business card photo', 'agent website headshot', 'real estate LinkedIn profile',
    'MLS profile picture', 'real estate marketing photo', 'agent branding photography',
    'brokerage website photos', 'real estate team portraits', 'office wall portraits'
  ],
  openGraph: {
    title: 'Real Estate Agent Headshots - Professional Realtor Photos',
    description: 'Professional headshots for real estate agents and realtors. AI-powered portrait enhancement for your marketing needs.',
    url: 'https://smartycrop.com/real-estate-photo-editing',
    siteName: 'SmartyCrop',
    type: 'website',
  },
  alternates: {
    canonical: 'https://smartycrop.com/real-estate-photo-editing',
  },
}

const agentServices = [
  {
    title: 'Brokerage Headshots',
    description: 'Professional team photos for your entire brokerage',
    icon: Building,
    features: ['Consistent style', 'Team branding', 'Office portraits', 'Group photos']
  },
  {
    title: 'Property Agent Portraits',
    description: 'Individual agent photos for marketing materials',
    icon: Camera,
    features: ['Business cards', 'Website profiles', 'Social media', 'Email signatures']
  },
  {
    title: 'Listing Agent Photos',
    description: 'Professional photos for MLS and listing presentations',
    icon: Home,
    features: ['MLS compliance', 'High resolution', 'Multiple formats', 'Quick delivery']
  },
  {
    title: 'Buyer Agent Headshots',
    description: 'Approachable portraits that build trust with buyers',
    icon: Sparkles,
    features: ['Friendly style', 'Professional look', 'Trust building', 'Brand consistency']
  }
]

const benefits = [
  {
    title: 'Build Trust',
    description: 'Professional headshots establish credibility with clients',
    icon: Building,
    stat: '92%',
    label: 'Trust Factor'
  },
  {
    title: 'More Clients',
    description: 'Agents with professional photos get more inquiries',
    icon: TrendingUp,
    stat: '3x',
    label: 'More Leads'
  },
  {
    title: 'Brand Recognition',
    description: 'Stand out in a competitive real estate market',
    icon: Eye,
    stat: '78%',
    label: 'Recognition'
  },
  {
    title: 'Professional Image',
    description: 'Present a polished, successful agent profile',
    icon: Star,
    stat: '100%',
    label: 'Professional'
  }
]

const processSteps = [
  {
    step: '1',
    title: 'Upload Your Photo',
    description: 'Any casual photo or selfie works',
    time: '10 seconds'
  },
  {
    step: '2',
    title: 'AI Processing',
    description: 'Professional enhancement and background removal',
    time: '30 seconds'
  },
  {
    step: '3',
    title: 'Choose Style',
    description: 'Select professional background and style',
    time: '10 seconds'
  },
  {
    step: '4',
    title: 'Download',
    description: 'Get your professional headshot instantly',
    time: 'Immediate'
  }
]

const pricingPlans = [
  {
    name: 'Single Headshot',
    price: 'Free Trial',
    description: 'Perfect for individual agents',
    features: [
      'Professional headshot',
      'Background removal',
      'Basic retouching',
      'MLS-ready format'
    ]
  },
  {
    name: 'Agent Package',
    price: '$19',
    unit: 'per month',
    description: 'Complete agent branding',
    features: [
      'Unlimited headshots',
      'Multiple styles',
      'Team consistency',
      'All formats included',
      'Priority support'
    ],
    popular: true
  },
  {
    name: 'Brokerage Team',
    price: '$99',
    unit: 'per month',
    description: 'For entire brokerages',
    features: [
      'Unlimited team members',
      'Branded templates',
      'Bulk processing',
      'Custom backgrounds',
      'Dedicated support'
    ]
  }
]

const testimonials = [
  {
    name: 'Michael Anderson',
    role: 'Real Estate Agent',
    company: 'Premier Realty',
    content: 'SmartyCrop has transformed my listing presentations. Properties that sat for months sold within weeks after using their editing services.',
    stat: '45% faster sales'
  },
  {
    name: 'Jennifer Lee',
    role: 'Property Developer',
    company: 'Urban Living Co.',
    content: 'Virtual staging saved us thousands compared to physical staging. The results are incredibly realistic and buyers love them.',
    stat: '$50K saved annually'
  },
  {
    name: 'David Martinez',
    role: 'Real Estate Photographer',
    company: 'DM Photography',
    content: 'I use SmartyCrop for all my post-processing. What used to take hours now takes minutes, and clients are thrilled with the results.',
    stat: '10x productivity'
  }
]

export default function RealEstatePhotoEditingPage() {
  return (
    <>
      <Script
        id="realestate-schema"
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify({
            "@context": "https://schema.org",
            "@type": "Service",
            "name": "SmartyCrop Real Estate Agent Headshots",
            "description": "Professional headshot photography for real estate agents, realtors, and brokers",
            "provider": {
              "@type": "Organization",
              "name": "SmartyCrop"
            },
            "areaServed": "Worldwide",
            "hasOfferCatalog": {
              "@type": "OfferCatalog",
              "name": "Real Estate Agent Portrait Services",
              "itemListElement": [
                {
                  "@type": "Offer",
                  "itemOffered": {
                    "@type": "Service",
                    "name": "Brokerage Headshots"
                  }
                },
                {
                  "@type": "Offer",
                  "itemOffered": {
                    "@type": "Service",
                    "name": "Property Agent Portraits"
                  }
                },
                {
                  "@type": "Offer",
                  "itemOffered": {
                    "@type": "Service",
                    "name": "Listing Agent Photos"
                  }
                },
                {
                  "@type": "Offer",
                  "itemOffered": {
                    "@type": "Service",
                    "name": "Buyer Agent Headshots"
                  }
                }
              ]
            },
            "aggregateRating": {
              "@type": "AggregateRating",
              "ratingValue": "4.9",
              "ratingCount": "3421",
              "bestRating": "5"
            }
          })
        }}
      />

      <div className="min-h-screen bg-gradient-to-br from-emerald-50 to-teal-50">
        <Navigation />
        
        {/* Breadcrumbs */}
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-4">
          <Breadcrumbs
            items={[
              { name: 'Professional Headshots', url: '/headshot-background-removal' },
              { name: 'Real Estate Photos' }
            ]}
          />
        </div>
        
        {/* Hero Section */}
        <section className="relative overflow-hidden pt-10 pb-32">
          <div className="absolute inset-0 bg-gradient-to-br from-emerald-600/10 to-teal-600/10" />
          <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-20">
            <div className="text-center">
              <div className="inline-flex items-center gap-2 bg-emerald-100 text-emerald-700 px-4 py-2 rounded-full text-sm font-medium mb-6">
                <Home className="w-4 h-4" />
                3,000+ Real Estate Professionals
              </div>
              
              <h1 className="text-5xl sm:text-6xl font-bold text-gray-900 mb-6 leading-tight">
                Professional Real Estate
                <span className="block text-transparent bg-clip-text bg-gradient-to-r from-emerald-600 to-teal-600">
                  Agent Headshots
                </span>
              </h1>
              
              <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
                Create stunning professional headshots for real estate agents, realtors, and brokers. 
                Perfect for brokerage headshots, property agent portraits, listing agent photos, 
                and buyer agent headshots. Stand out in MLS listings and marketing materials 
                with polished, professional portraits.
              </p>
              
              <div className="flex flex-col sm:flex-row gap-4 justify-center mb-8">
                <Button asChild size="lg" className="text-lg px-8 bg-emerald-600 hover:bg-emerald-700">
                  <Link href="/styles/professional/create">
                    Create Your Agent Headshot
                    <ArrowRight className="ml-2 h-5 w-5" />
                  </Link>
                </Button>
                <Button asChild size="lg" variant="outline" className="text-lg px-8">
                  <Link href="#pricing">
                    View Pricing
                  </Link>
                </Button>
              </div>

              <div className="flex items-center justify-center gap-6 text-sm text-gray-600">
                <div className="flex items-center gap-2">
                  <Clock className="w-4 h-4 text-emerald-500" />
                  <span>Instant delivery</span>
                </div>
                <div className="flex items-center gap-2">
                  <DollarSign className="w-4 h-4 text-green-500" />
                  <span>Affordable pricing</span>
                </div>
                <div className="flex items-center gap-2">
                  <TrendingUp className="w-4 h-4 text-blue-500" />
                  <span>Professional quality</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Visual Examples */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Professional Agent Headshot Examples
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                From casual photos to professional real estate agent portraits
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-8">
              {[
                { type: 'Listing Agent', before: '/images/templates/professional/male/before.webp', after: '/images/templates/professional/male/preview.webp' },
                { type: 'Buyer Agent', before: '/images/templates/professional/female/before.webp', after: '/images/templates/professional/female/preview.webp' },
                { type: 'Broker Portrait', before: '/images/templates/professional/male/before.webp', after: '/images/templates/professional/male/preview.webp' }
              ].map((item, index) => (
                <div key={index} className="relative group">
                  <div className="grid grid-cols-2 gap-2">
                    <div className="relative aspect-square rounded-lg overflow-hidden bg-gray-100">
                      <Image
                        src={item.before}
                        alt={`${item.type} before`}
                        fill
                        className="object-cover"
                      />
                      <div className="absolute bottom-2 left-2 bg-black/70 text-white px-2 py-1 rounded text-xs">
                        Before
                      </div>
                    </div>
                    <div className="relative aspect-square rounded-lg overflow-hidden bg-gradient-to-br from-emerald-50 to-teal-50">
                      <Image
                        src={item.after}
                        alt={`${item.type} after`}
                        fill
                        className="object-cover"
                      />
                      <div className="absolute bottom-2 right-2 bg-emerald-600 text-white px-2 py-1 rounded text-xs">
                        After
                      </div>
                    </div>
                  </div>
                  <h3 className="mt-3 text-center font-semibold text-gray-900">{item.type} Headshot</h3>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Services */}
        <section className="py-20 bg-gradient-to-br from-emerald-50 to-teal-50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Professional Headshot Services for Real Estate
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Specialized portrait services for every real estate professional
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
              {agentServices.map((service, index) => (
                <div key={index} className="bg-white rounded-xl p-6 shadow-md hover:shadow-lg transition-all">
                  <div className="inline-flex items-center justify-center w-12 h-12 bg-emerald-100 text-emerald-600 rounded-xl mb-4">
                    <service.icon className="w-6 h-6" />
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">
                    {service.title}
                  </h3>
                  <p className="text-sm text-gray-600 mb-4">
                    {service.description}
                  </p>
                  <ul className="space-y-1">
                    {service.features.map((feature, idx) => (
                      <li key={idx} className="flex items-center gap-2">
                        <Check className="w-3 h-3 text-emerald-600 flex-shrink-0" />
                        <span className="text-xs text-gray-600">{feature}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Benefits */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Why Professional Headshots Matter
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Stand out in the competitive real estate market
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
              {benefits.map((benefit, index) => (
                <div key={index} className="text-center">
                  <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br from-emerald-500 to-teal-500 text-white rounded-2xl mb-4">
                    <benefit.icon className="w-8 h-8" />
                  </div>
                  <div className="text-3xl font-bold text-gray-900 mb-1">{benefit.stat}</div>
                  <div className="text-sm text-emerald-600 font-medium mb-2">{benefit.label}</div>
                  <p className="text-sm text-gray-600">
                    {benefit.description}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Process */}
        <section className="py-20 bg-gradient-to-br from-teal-50 to-emerald-50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Fast & Simple Process
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Get professional results in minutes, not days
              </p>
            </div>

            <div className="grid md:grid-cols-4 gap-6">
              {processSteps.map((step, index) => (
                <div key={index} className="relative">
                  {index < processSteps.length - 1 && (
                    <div className="hidden md:block absolute top-12 left-full w-full h-0.5 bg-gradient-to-r from-emerald-300 to-teal-300" />
                  )}
                  <div className="bg-white rounded-xl p-6 text-center">
                    <div className="inline-flex items-center justify-center w-12 h-12 bg-emerald-100 text-emerald-600 rounded-full mb-4 font-bold text-lg">
                      {step.step}
                    </div>
                    <h3 className="font-semibold text-gray-900 mb-2">
                      {step.title}
                    </h3>
                    <p className="text-sm text-gray-600 mb-2">
                      {step.description}
                    </p>
                    <p className="text-xs text-emerald-600 font-medium">
                      {step.time}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Testimonials */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Trusted by Top Real Estate Professionals
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                See how we help agents sell properties faster
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-8">
              {testimonials.map((testimonial, index) => (
                <div key={index} className="bg-gradient-to-br from-emerald-50 to-teal-50 rounded-xl p-6">
                  <p className="text-gray-700 mb-4 italic">&ldquo;{testimonial.content}&rdquo;</p>
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="font-semibold text-gray-900">{testimonial.name}</p>
                      <p className="text-sm text-gray-600">{testimonial.role}</p>
                      <p className="text-xs text-gray-500">{testimonial.company}</p>
                    </div>
                    <div className="text-right">
                      <p className="text-2xl font-bold text-emerald-600">{testimonial.stat}</p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Real Estate Agent Section */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="grid lg:grid-cols-2 gap-12 items-center">
              <div>
                <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-6">
                  Professional Headshots for Every Real Estate Role
                </h2>
                <p className="text-lg text-gray-600 mb-6">
                  Whether you&apos;re a listing agent, buyer&apos;s agent, broker, or property manager, we create 
                  professional headshots that enhance your credibility and help you connect with clients. 
                  Perfect for MLS profiles, business cards, and all your marketing materials.
                </p>
                
                <div className="space-y-4">
                  <div className="flex items-start gap-3">
                    <Check className="w-5 h-5 text-emerald-500 flex-shrink-0 mt-1" />
                    <div>
                      <h3 className="font-semibold text-gray-900">Realtor Profile Pictures & Headshots</h3>
                      <p className="text-gray-600">Professional real estate agent photos for business cards, MLS profiles, and marketing materials</p>
                    </div>
                  </div>
                  
                  <div className="flex items-start gap-3">
                    <Check className="w-5 h-5 text-emerald-500 flex-shrink-0 mt-1" />
                    <div>
                      <h3 className="font-semibold text-gray-900">Agent Marketing Materials</h3>
                      <p className="text-gray-600">Complete branding solutions for listing agents and buyer agents</p>
                    </div>
                  </div>
                  
                  <div className="flex items-start gap-3">
                    <Check className="w-5 h-5 text-emerald-500 flex-shrink-0 mt-1" />
                    <div>
                      <h3 className="font-semibold text-gray-900">Brokerage Team Photos</h3>
                      <p className="text-gray-600">Consistent broker portraits and brokerage headshots for your entire team</p>
                    </div>
                  </div>
                  
                  <div className="flex items-start gap-3">
                    <Check className="w-5 h-5 text-emerald-500 flex-shrink-0 mt-1" />
                    <div>
                      <h3 className="font-semibold text-gray-900">MLS Listing Photos</h3>
                      <p className="text-gray-600">Property photos and agent profile pictures optimized for MLS requirements</p>
                    </div>
                  </div>
                </div>
                
                <div className="mt-8">
                  <Button asChild size="lg" className="bg-emerald-600 hover:bg-emerald-700">
                    <Link href="/headshot-background-removal">
                      Create Your Agent Headshot
                      <ArrowRight className="ml-2 h-5 w-5" />
                    </Link>
                  </Button>
                </div>
              </div>
              
              <div className="relative">
                <div className="bg-gradient-to-br from-emerald-100 to-teal-100 rounded-2xl p-8">
                  <h3 className="text-2xl font-bold text-gray-900 mb-4">
                    Why Real Estate Professionals Choose Us
                  </h3>
                  <ul className="space-y-3">
                    <li className="flex items-center gap-2">
                      <Star className="w-5 h-5 text-yellow-500 fill-yellow-500" />
                      <span className="text-gray-700">Trusted by 3,000+ realtors and brokers</span>
                    </li>
                    <li className="flex items-center gap-2">
                      <Star className="w-5 h-5 text-yellow-500 fill-yellow-500" />
                      <span className="text-gray-700">Perfect for real estate marketing needs</span>
                    </li>
                    <li className="flex items-center gap-2">
                      <Star className="w-5 h-5 text-yellow-500 fill-yellow-500" />
                      <span className="text-gray-700">MLS-compliant photo standards</span>
                    </li>
                    <li className="flex items-center gap-2">
                      <Star className="w-5 h-5 text-yellow-500 fill-yellow-500" />
                      <span className="text-gray-700">Professional results in minutes</span>
                    </li>
                    <li className="flex items-center gap-2">
                      <Star className="w-5 h-5 text-yellow-500 fill-yellow-500" />
                      <span className="text-gray-700">Complete agent branding solutions</span>
                    </li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        </section>
       

        {/* CTA Section */}
        <section className="py-20 bg-gradient-to-r from-emerald-600 to-teal-600">
          <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
            <Home className="w-16 h-16 text-white mx-auto mb-6" />
            <h2 className="text-3xl sm:text-4xl font-bold text-white mb-4">
              Get Your Professional Agent Headshot Today
            </h2>
            <p className="text-xl text-white/90 mb-8">
              Join thousands of real estate professionals using SmartyCrop
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Button
                asChild
                size="lg"
                variant="secondary"
                className="text-lg px-8"
              >
                <Link href="/styles/professional/create">
                  Create Your Agent Headshot
                  <ArrowRight className="ml-2 h-5 w-5" />
                </Link>
              </Button>
              <Button
                asChild
                size="lg"
                variant="outline"
                className="text-lg px-8 bg-white/10 text-white border-white/30 hover:bg-white/20"
              >
                <Link href="/contact">
                  Talk to Sales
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