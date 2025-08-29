import { Metadata } from 'next'
import Link from 'next/link'
import Script from 'next/script'
import Image from 'next/image'
import { Navigation } from '@/components/marketing/Navigation'
import { Footer } from '@/components/marketing/Footer'
import { Breadcrumbs } from '@/components/seo/Breadcrumbs'
import { Button } from '@/components/ui/button'
import { 
  User,
  Camera,
  Briefcase,
  Award,
  Check,
  ArrowRight,
  Image as ImageIcon,
  Sparkles,
  Zap,
  Download,
  Shield,
  Users,
  Star
} from 'lucide-react'

export const metadata: Metadata = {
  title: 'Professional LinkedIn Headshot Generator | Headshot Background Removal | SmartyCrop',
  description: 'Generate professional LinkedIn headshots and remove backgrounds from portraits instantly. Transform any photo into a professional business portrait perfect for LinkedIn profiles, resumes, and corporate use. AI-powered precision for professional results.',
  keywords: [
    // LinkedIn & Professional Image Generation
    'LinkedIn headshot generator', 'professional LinkedIn photo maker', 'LinkedIn profile picture creator',
    'AI LinkedIn headshot', 'professional portrait generator', 'business headshot creator',
    'LinkedIn photo generator', 'professional image generator', 'corporate headshot maker',
    // Original keywords
    'headshot background removal', 'portrait background remover', 'professional headshot editor',
    'LinkedIn photo background', 'remove background from headshot', 'business portrait editor',
    'ID photo background removal', 'passport photo background', 'professional photo editor',
    'corporate headshot tool', 'executive portrait editor', 'resume photo background',
    'profile picture editor', 'team photo background removal', 'staff photo editor',
    'white background headshot', 'transparent background portrait', 'professional backdrop',
    'business photo editor', 'company headshot tool', 'AI portrait editor',
    // Professional/Business Keywords
    'LinkedIn headshot', 'corporate portrait', 'business profile photo', 'professional headshot',
    'executive portrait', 'company website photo', 'professional profile', 'business photography',
    'corporate photography', 'team photos', 'staff portraits',
    // Real Estate Specific
    'real estate agent photo', 'realtor headshot', 'agent profile picture', 'broker portrait',
    'realtor profile picture', 'MLS listing photo', 'agent marketing materials', 'brokerage headshots',
    'property agent portrait', 'real estate professional', 'listing agent photo', 'buyer agent headshot',
    'real estate marketing',
    // Industry Keywords
    'professional networking', 'business directory', 'company roster', 'about us page',
    'team page photos', 'consultant portrait', 'advisor headshot', 'entrepreneur portrait'
  ],
  openGraph: {
    title: 'Professional Headshot Background Removal - AI-Powered Tool',
    description: 'Transform any photo into a professional headshot with perfect background removal.',
    url: 'https://smartycrop.com/headshot-background-removal',
    siteName: 'SmartyCrop',
    type: 'website',
  },
  alternates: {
    canonical: 'https://smartycrop.com/headshot-background-removal',
  },
}

const headshotTypes = [
  {
    title: 'LinkedIn & Professional Networking',
    description: 'Create professional LinkedIn headshots and business profile photos that stand out',
    icon: Briefcase,
    features: ['LinkedIn headshot optimization', 'Professional networking photos', 'Business directory images', 'Corporate portrait standards']
  },
  {
    title: 'Corporate & Executive Portraits',
    description: 'Uniform team photos and executive portraits for company websites and materials',
    icon: Users,
    features: ['Company website photos', 'Team page photos', 'Staff portraits', 'Executive portrait editing', 'About us page images', 'Company roster photos']
  },
  {
    title: 'Real Estate Professionals',
    description: 'Professional headshots for realtors, agents, and brokers',
    icon: Shield,
    features: ['Realtor headshots', 'Agent profile pictures', 'Broker portraits', 'MLS listing photos', 'Real estate marketing materials']
  },
  {
    title: 'Business Professionals',
    description: 'Professional photos for consultants, advisors, and entrepreneurs',
    icon: Award,
    features: ['Consultant portraits', 'Advisor headshots', 'Entrepreneur portraits', 'Business photography', 'Professional profile images']
  }
]

const processSteps = [
  {
    title: 'Upload Headshot',
    description: 'Any photo works - selfie, casual, or professional',
    icon: Camera
  },
  {
    title: 'AI Processing',
    description: 'Automatic face detection and background removal',
    icon: Sparkles
  },
  {
    title: 'Choose Background',
    description: 'White, transparent, or custom professional backdrop',
    icon: ImageIcon
  },
  {
    title: 'Download HD',
    description: 'Get your professional headshot instantly',
    icon: Download
  }
]

const benefits = [
  {
    title: 'Perfect Edge Detection',
    description: 'AI preserves every hair strand and facial detail with pixel-perfect accuracy',
    stat: '99.8%',
    label: 'Accuracy'
  },
  {
    title: 'Lightning Fast',
    description: 'Transform casual photos into professional headshots in under 3 seconds',
    stat: '3 sec',
    label: 'Processing'
  },
  {
    title: 'Professional Quality',
    description: 'Studio-grade results that meet corporate and official document standards',
    stat: 'HD',
    label: 'Quality'
  },
  {
    title: 'Batch Processing',
    description: 'Process entire team photos or multiple headshots simultaneously',
    stat: '100+',
    label: 'At once'
  }
]

const testimonials = [
  {
    name: 'Sarah Mitchell',
    role: 'HR Director',
    company: 'Tech Solutions Inc.',
    content: 'We use this for all our employee headshots. Saves us thousands on photography costs while maintaining professional standards.',
    rating: 5
  },
  {
    name: 'James Chen',
    role: 'Job Seeker',
    company: 'Marketing Professional',
    content: 'Transformed my casual photo into a LinkedIn headshot that helped me land interviews. The quality is incredible!',
    rating: 5
  },
  {
    name: 'Maria Rodriguez',
    role: 'Small Business Owner',
    company: 'MR Consulting',
    content: 'Perfect for creating consistent team photos for our website. The AI handles different lighting conditions flawlessly.',
    rating: 5
  }
]

const comparisonData = [
  {
    feature: 'Professional Photographer',
    cost: '$200-500',
    time: '2-3 days',
    convenience: 'Schedule required'
  },
  {
    feature: 'Photo Studio',
    cost: '$50-150',
    time: '1-2 hours',
    convenience: 'Travel required'
  },
  {
    feature: 'Manual Editing',
    cost: 'Time cost',
    time: '30-60 min',
    convenience: 'Skills required'
  },
  {
    feature: 'SmartyCrop AI',
    cost: 'Free',
    time: '3 seconds',
    convenience: 'Instant, anywhere'
  }
]

export default function HeadshotBackgroundRemovalPage() {
  return (
    <>
      <Script
        id="headshot-schema"
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify({
            "@context": "https://schema.org",
            "@type": "SoftwareApplication",
            "name": "SmartyCrop Headshot Background Removal",
            "applicationCategory": "PhotoEditingApplication",
            "description": "Professional headshot background removal tool for LinkedIn, resumes, and corporate photos",
            "offers": {
              "@type": "Offer",
              "price": "0",
              "priceCurrency": "USD"
            },
            "aggregateRating": {
              "@type": "AggregateRating",
              "ratingValue": "4.9",
              "ratingCount": "1847",
              "bestRating": "5"
            }
          })
        }}
      />

      <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50">
        <Navigation />
        
        {/* Breadcrumbs */}
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-4">
          <Breadcrumbs
            items={[
              { name: 'Background Removal', url: '/ai-background-removal' },
              { name: 'Headshot Background Removal' }
            ]}
          />
        </div>
        
        {/* Hero Section */}
        <section className="relative overflow-hidden pt-10 pb-32">
          <div className="absolute inset-0 bg-gradient-to-br from-blue-600/10 to-slate-600/10" />
          <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-20">
            <div className="text-center">
              <div className="inline-flex items-center gap-2 bg-blue-100 text-blue-700 px-4 py-2 rounded-full text-sm font-medium mb-6">
                <User className="w-4 h-4" />
                4,000+ Monthly Professionals
              </div>
              
              <h1 className="text-5xl sm:text-6xl font-bold text-gray-900 mb-6 leading-tight">
                Professional LinkedIn
                <span className="block text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-slate-600">
                  Headshot Generator
                </span>
              </h1>
              
              <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
                Generate professional LinkedIn headshots and business portraits instantly. Transform any photo 
                into a polished professional image with AI-powered background removal and enhancement. 
                Perfect for LinkedIn profiles, corporate directories, and professional networking.
              </p>
              
              <div className="flex flex-col sm:flex-row gap-4 justify-center mb-8">
                <Button asChild size="lg" className="text-lg px-8">
                  <Link href="/extract">
                    Remove Background Now
                    <ArrowRight className="ml-2 h-5 w-5" />
                  </Link>
                </Button>
                <Button asChild size="lg" variant="outline" className="text-lg px-8">
                  <Link href="#examples">
                    See Before & After
                  </Link>
                </Button>
              </div>

              <div className="flex items-center justify-center gap-6 text-sm text-gray-600">
                <div className="flex items-center gap-2">
                  <Zap className="w-4 h-4 text-yellow-500" />
                  <span>3-second processing</span>
                </div>
                <div className="flex items-center gap-2">
                  <Shield className="w-4 h-4 text-green-500" />
                  <span>Privacy guaranteed</span>
                </div>
                <div className="flex items-center gap-2">
                  <Award className="w-4 h-4 text-purple-500" />
                  <span>Professional quality</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Professional LinkedIn Image Generation Section */}
        <section className="py-20 bg-gradient-to-br from-blue-50 to-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <div className="inline-flex items-center gap-2 bg-blue-100 text-blue-700 px-4 py-2 rounded-full text-sm font-medium mb-4">
                <Sparkles className="w-4 h-4" />
                NEW: Professional LinkedIn Templates
              </div>
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Generate Professional LinkedIn Headshots
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Choose from our professional templates to create the perfect LinkedIn profile picture. 
                Our AI transforms your photo into a polished, professional headshot.
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-8 mb-12">
              <div className="bg-white rounded-xl shadow-lg overflow-hidden">
                <div className="relative aspect-[4/5]">
                  <Image
                    src="/images/templates/professional/male/preview.webp"
                    alt="Professional Male LinkedIn Headshot Template"
                    fill
                    className="object-cover"
                  />
                  <div className="absolute inset-0 bg-gradient-to-t from-black/50 to-transparent" />
                  <div className="absolute bottom-4 left-4 right-4">
                    <h3 className="text-white font-semibold text-lg mb-1">Executive Style</h3>
                    <p className="text-white/90 text-sm">Professional business portrait for executives and leaders</p>
                  </div>
                </div>
                <div className="p-4">
                  <Button asChild className="w-full">
                    <Link href="/styles/professional/create?template=male">
                      Use This Template
                      <ArrowRight className="ml-2 h-4 w-4" />
                    </Link>
                  </Button>
                </div>
              </div>

              <div className="bg-white rounded-xl shadow-lg overflow-hidden">
                <div className="relative aspect-[4/5]">
                  <Image
                    src="/images/templates/professional/female/preview.webp"
                    alt="Professional Female LinkedIn Headshot Template"
                    fill
                    className="object-cover"
                  />
                  <div className="absolute inset-0 bg-gradient-to-t from-black/50 to-transparent" />
                  <div className="absolute bottom-4 left-4 right-4">
                    <h3 className="text-white font-semibold text-lg mb-1">Corporate Professional</h3>
                    <p className="text-white/90 text-sm">Modern professional look for corporate environments</p>
                  </div>
                </div>
                <div className="p-4">
                  <Button asChild className="w-full">
                    <Link href="/styles/professional/create?template=female">
                      Use This Template
                      <ArrowRight className="ml-2 h-4 w-4" />
                    </Link>
                  </Button>
                </div>
              </div>

              <div className="bg-white rounded-xl shadow-lg overflow-hidden">
                <div className="relative aspect-[4/5]">
                  <Image
                    src="/images/templates/professional/outdoor/after.webp"
                    alt="Professional Outdoor LinkedIn Headshot"
                    fill
                    className="object-cover"
                  />
                  <div className="absolute inset-0 bg-gradient-to-t from-black/50 to-transparent" />
                  <div className="absolute bottom-4 left-4 right-4">
                    <h3 className="text-white font-semibold text-lg mb-1">Creative Professional</h3>
                    <p className="text-white/90 text-sm">Approachable style for consultants and creatives</p>
                  </div>
                </div>
                <div className="p-4">
                  <Button asChild className="w-full">
                    <Link href="/styles/professional/create?template=male">
                      Use This Template
                      <ArrowRight className="ml-2 h-4 w-4" />
                    </Link>
                  </Button>
                </div>
              </div>
            </div>

            <div className="bg-blue-50 rounded-xl p-8">
              <h3 className="text-2xl font-semibold text-gray-900 mb-4 text-center">
                How LinkedIn Headshot Generation Works
              </h3>
              <div className="grid md:grid-cols-4 gap-6">
                <div className="text-center">
                  <div className="bg-white w-12 h-12 rounded-full flex items-center justify-center mx-auto mb-3">
                    <span className="text-blue-600 font-bold text-lg">1</span>
                  </div>
                  <h4 className="font-semibold text-gray-900 mb-1">Upload Photo</h4>
                  <p className="text-sm text-gray-600">Any casual photo or selfie</p>
                </div>
                <div className="text-center">
                  <div className="bg-white w-12 h-12 rounded-full flex items-center justify-center mx-auto mb-3">
                    <span className="text-blue-600 font-bold text-lg">2</span>
                  </div>
                  <h4 className="font-semibold text-gray-900 mb-1">AI Enhancement</h4>
                  <p className="text-sm text-gray-600">Automatic professional polish</p>
                </div>
                <div className="text-center">
                  <div className="bg-white w-12 h-12 rounded-full flex items-center justify-center mx-auto mb-3">
                    <span className="text-blue-600 font-bold text-lg">3</span>
                  </div>
                  <h4 className="font-semibold text-gray-900 mb-1">Background Options</h4>
                  <p className="text-sm text-gray-600">Professional backgrounds</p>
                </div>
                <div className="text-center">
                  <div className="bg-white w-12 h-12 rounded-full flex items-center justify-center mx-auto mb-3">
                    <span className="text-blue-600 font-bold text-lg">4</span>
                  </div>
                  <h4 className="font-semibold text-gray-900 mb-1">Download HD</h4>
                  <p className="text-sm text-gray-600">LinkedIn-optimized format</p>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Visual Examples */}
        <section id="examples" className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                From Casual to Professional Business Portrait in Seconds
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                See the transformation - any photo becomes a professional headshot perfect for LinkedIn, 
                company websites, real estate marketing, and business directories
              </p>
            </div>

            <div className="grid lg:grid-cols-3 gap-8 mb-12">
              {[
                { type: 'Professional Male', before: '/images/templates/professional/male/before.webp', after: '/images/templates/professional/male/preview.webp' },
                { type: 'Professional Female', before: '/images/templates/professional/female/before.webp', after: '/images/templates/professional/female/preview.webp' },
                { type: 'Professional Male', before: '/images/templates/professional/outdoor/before.webp', after: '/images/templates/professional/outdoor/after.webp' }
              ].map((item, index) => (
                <div key={index} className="relative">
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
                    <div className="relative aspect-square rounded-lg overflow-hidden bg-gradient-to-br from-blue-50 to-slate-50">
                      <Image
                        src={item.after}
                        alt={`${item.type} after`}
                        fill
                        className="object-cover"
                      />
                      <div className="absolute bottom-2 left-2 bg-black/70 text-white px-2 py-1 rounded text-xs">
                        After
                      </div>
                    </div>
                  </div>
                  <p className="text-center mt-3 text-sm font-medium text-gray-700">{item.type}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Use Cases */}
        <section className="py-20 bg-gradient-to-br from-slate-50 to-blue-50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Perfect for Every Professional and Business Need
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                From LinkedIn profiles and corporate photography to real estate professionals, 
                consultants, and entrepreneur portraits
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
              {headshotTypes.map((type, index) => (
                <div key={index} className="bg-white rounded-xl p-6 shadow-md hover:shadow-lg transition-all">
                  <div className="inline-flex items-center justify-center w-12 h-12 bg-blue-100 text-blue-600 rounded-xl mb-4">
                    <type.icon className="w-6 h-6" />
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">
                    {type.title}
                  </h3>
                  <p className="text-sm text-gray-600 mb-4">
                    {type.description}
                  </p>
                  <ul className="space-y-1">
                    {type.features.map((feature, idx) => (
                      <li key={idx} className="flex items-center gap-2">
                        <Check className="w-3 h-3 text-green-600 flex-shrink-0" />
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
                Why Professionals Choose SmartyCrop
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Studio-quality headshots without the studio
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
              {benefits.map((benefit, index) => (
                <div key={index} className="text-center">
                  <div className="inline-flex items-center justify-center w-20 h-20 bg-gradient-to-br from-blue-500 to-slate-500 text-white rounded-2xl mb-4">
                    <div>
                      <div className="text-2xl font-bold">{benefit.stat}</div>
                      <div className="text-xs opacity-90">{benefit.label}</div>
                    </div>
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">
                    {benefit.title}
                  </h3>
                  <p className="text-sm text-gray-600">
                    {benefit.description}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Process */}
        <section className="py-20 bg-gradient-to-br from-blue-50 to-slate-50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Professional Headshots in 4 Simple Steps
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                No photographer or editing skills needed
              </p>
            </div>

            <div className="grid md:grid-cols-4 gap-6">
              {processSteps.map((step, index) => (
                <div key={index} className="relative">
                  {index < processSteps.length - 1 && (
                    <div className="hidden md:block absolute top-10 left-full w-full h-0.5 bg-gradient-to-r from-blue-300 to-slate-300" />
                  )}
                  <div className="text-center">
                    <div className="inline-flex items-center justify-center w-16 h-16 bg-white text-blue-600 rounded-2xl shadow-md mb-4">
                      <step.icon className="w-8 h-8" />
                    </div>
                    <h3 className="text-lg font-semibold text-gray-900 mb-2">
                      {step.title}
                    </h3>
                    <p className="text-sm text-gray-600">
                      {step.description}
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
                Trusted by Professionals Worldwide
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                See what our users say
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-8">
              {testimonials.map((testimonial, index) => (
                <div key={index} className="bg-gradient-to-br from-slate-50 to-blue-50 rounded-xl p-6">
                  <div className="flex mb-4">
                    {[...Array(testimonial.rating)].map((_, i) => (
                      <Star key={i} className="w-5 h-5 fill-yellow-400 text-yellow-400" />
                    ))}
                  </div>
                  <p className="text-gray-700 mb-4 italic">&ldquo;{testimonial.content}&rdquo;</p>
                  <div>
                    <p className="font-semibold text-gray-900">{testimonial.name}</p>
                    <p className="text-sm text-gray-600">{testimonial.role}</p>
                    <p className="text-xs text-gray-500">{testimonial.company}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Comparison */}
        <section className="py-20 bg-gradient-to-br from-slate-50 to-white">
          <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Save Time and Money
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Compare traditional methods with SmartyCrop AI
              </p>
            </div>

            <div className="bg-white rounded-2xl shadow-xl overflow-hidden">
              <div className="grid md:grid-cols-4">
                {comparisonData.map((item, index) => (
                  <div key={index} className={`p-6 ${index === 3 ? 'bg-gradient-to-br from-blue-500 to-slate-500 text-white' : 'border-r border-gray-200'}`}>
                    <h3 className={`text-lg font-semibold mb-4 ${index === 3 ? 'text-white' : 'text-gray-900'}`}>
                      {item.feature}
                    </h3>
                    <div className="space-y-3">
                      <div>
                        <p className={`text-xs ${index === 3 ? 'text-blue-100' : 'text-gray-500'}`}>Cost</p>
                        <p className={`text-xl font-bold ${index === 3 ? 'text-white' : 'text-gray-900'}`}>{item.cost}</p>
                      </div>
                      <div>
                        <p className={`text-xs ${index === 3 ? 'text-blue-100' : 'text-gray-500'}`}>Time</p>
                        <p className={`font-semibold ${index === 3 ? 'text-white' : 'text-gray-700'}`}>{item.time}</p>
                      </div>
                      <div>
                        <p className={`text-xs ${index === 3 ? 'text-blue-100' : 'text-gray-500'}`}>Convenience</p>
                        <p className={`text-sm ${index === 3 ? 'text-white' : 'text-gray-600'}`}>{item.convenience}</p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </section>

        {/* SEO Content Section */}
        <section className="py-20 bg-white">
          <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="prose prose-lg max-w-none">
              <h2 className="text-3xl font-bold text-gray-900 mb-6">
                Professional LinkedIn Headshot Generator & Background Removal
              </h2>
              
              <h3 className="text-2xl font-semibold text-gray-800 mt-8 mb-4">
                Generate Professional LinkedIn Headshots with AI
              </h3>
              <p className="text-gray-600">
                Transform any casual photo into a professional LinkedIn headshot with our AI-powered generator. 
                Our LinkedIn headshot generator creates polished, professional portraits that make you stand out 
                in the professional world. Choose from executive, corporate, or creative professional templates 
                to match your industry and personal brand. The AI LinkedIn headshot maker automatically enhances 
                your photo, removes distracting backgrounds, and applies professional polish - delivering 
                studio-quality LinkedIn profile pictures in seconds.
              </p>

              <h3 className="text-2xl font-semibold text-gray-800 mt-8 mb-4">
                LinkedIn Profile Photo Standards & Best Practices
              </h3>
              <p className="text-gray-600">
                Our professional LinkedIn photo maker ensures your headshot meets all LinkedIn requirements: 
                optimal 400x400 pixel dimensions, proper facial framing, and professional background options. 
                The LinkedIn profile picture creator generates images that follow best practices - clear facial 
                visibility, appropriate professional attire appearance, and confident expression. Whether you 
                need a LinkedIn headshot for job searching, networking, or business development, our generator 
                produces photos that increase profile views and connection requests.
              </p>

              <h3 className="text-2xl font-semibold text-gray-800 mt-8 mb-4">
                Corporate Portraits and Executive Photography
              </h3>
              <p className="text-gray-600">
                Corporate photography doesn&apos;t have to be expensive or time-consuming. Create consistent 
                executive portraits for your company website photo gallery, team page photos, and about us 
                page. Perfect for corporate portraits, business photography needs, staff portraits, and 
                company roster updates. Our tool ensures every team member has a professional portrait 
                that matches your brand standards.
              </p>

              <h3 className="text-2xl font-semibold text-gray-800 mt-8 mb-4">
                Real Estate Agent Photos and Realtor Headshots
              </h3>
              <p className="text-gray-600">
                Real estate professionals need high-quality headshots for multiple marketing channels. 
                Create the perfect realtor headshot for MLS listing photos, agent profile pictures, and 
                broker portraits. Our tool is ideal for real estate marketing materials, property agent 
                portraits, and brokerage headshots. Whether you&apos;re a listing agent, buyer&apos;s agent, or 
                broker, get professional real estate agent photos that build trust with clients.
              </p>

              <h3 className="text-2xl font-semibold text-gray-800 mt-8 mb-4">
                Business Directory and Professional Profiles
              </h3>
              <p className="text-gray-600">
                Consultant portraits, advisor headshots, and entrepreneur portraits require a professional 
                touch. Our tool creates perfect images for business directories, professional networking 
                platforms, and company rosters. Ideal for business profile photos, professional profiles, 
                and any business photography needs. Get the professional headshot you need for your 
                business directory listing or professional networking profile.
              </p>

              <h3 className="text-2xl font-semibold text-gray-800 mt-8 mb-4">
                Why Choose AI for Corporate Photography?
              </h3>
              <p className="text-gray-600">
                Traditional business photography and corporate portraits can cost thousands. Our AI solution 
                provides the same professional quality for team photos, staff portraits, and executive 
                portraits at a fraction of the cost. Perfect for updating company website photos, creating 
                consistent team page photos, and maintaining professional standards across all your business 
                photography needs.
              </p>
            </div>
          </div>
        </section>

        {/* CTA Section */}
        <section className="py-20 bg-gradient-to-r from-blue-600 to-slate-600">
          <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
            <User className="w-16 h-16 text-white mx-auto mb-6" />
            <h2 className="text-3xl sm:text-4xl font-bold text-white mb-4">
              Generate Your Professional LinkedIn Headshot Now
            </h2>
            <p className="text-xl text-white/90 mb-8">
              Create the perfect LinkedIn profile picture with AI-powered generation and background removal
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Button
                asChild
                size="lg"
                variant="secondary"
                className="text-lg px-8"
              >
                <Link href="/extract">
                  Remove Background Now
                  <ArrowRight className="ml-2 h-5 w-5" />
                </Link>
              </Button>
              <Button
                asChild
                size="lg"
                variant="outline"
                className="text-lg px-8 bg-white/10 text-white border-white/30 hover:bg-white/20"
              >
                <Link href="/pricing">
                  View Pricing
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