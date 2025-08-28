import { Metadata } from 'next'
import Link from 'next/link'
import Script from 'next/script'
import Image from 'next/image'
import { Navigation } from '@/components/marketing/Navigation'
import { Footer } from '@/components/marketing/Footer'
import { Button } from '@/components/ui/button'
import { 
  Heart,
  Sparkles,
  Star,
  Gift,
  Calendar,
  ArrowRight,
  Check,
  Users
} from 'lucide-react'

export const metadata: Metadata = {
  title: 'Couple Portrait from Photo | Anniversary Gift | Wedding Portrait | SmartyCrop',
  description: 'Create custom couple portraits from photos. Perfect anniversary gifts, wedding portraits, and engagement art. Transform your photos into romantic artwork instantly.',
  keywords: [
    'couple portrait custom', 'couple portrait from photo', 'anniversary portrait gift',
    'wedding portrait', 'engagement portrait', 'couple illustration',
    'romantic portrait', 'valentine portrait', 'couple art custom',
    'personalized couple gift', 'custom couple drawing', 'couple painting from photo',
    'anniversary gift portrait', 'wedding gift portrait', 'couple portrait commission',
    'digital couple portrait', 'couple portrait art', 'relationship portrait',
    'love portrait', 'couple memorial portrait', 'couple watercolor portrait',
    'couple line art', 'faceless couple portrait', 'minimalist couple portrait'
  ],
  openGraph: {
    title: 'Custom Couple Portraits - Anniversary & Wedding Gifts',
    description: 'Transform your couple photos into beautiful custom portraits. Perfect for anniversaries, weddings, and romantic gifts.',
    url: 'https://smartycrop.com/couple-portrait-from-photo',
    siteName: 'SmartyCrop',
    type: 'website',
  },
  alternates: {
    canonical: 'https://smartycrop.com/couple-portrait-from-photo',
  },
}

const occasions = [
  {
    icon: <Heart className="w-6 h-6" />,
    title: 'Anniversary Gifts',
    description: 'Celebrate your years together with a custom portrait'
  },
  {
    icon: <Gift className="w-6 h-6" />,
    title: 'Wedding Presents',
    description: 'Unique wedding gift for the happy couple'
  },
  {
    icon: <Calendar className="w-6 h-6" />,
    title: 'Special Occasions',
    description: 'Valentine&apos;s Day, birthdays, and milestone celebrations'
  }
]

const styleOptions = [
  {
    title: 'Romantic Watercolor',
    description: 'Soft, dreamy watercolor style perfect for anniversaries',
    image: '/images/templates/one-line/love-couple/result 4.webp',
    gradient: 'from-pink-500 to-rose-500'
  },
  {
    title: 'Detailed Line Art',
    description: 'Modern clean vector art style perfect for home decorations',
    image: '/images/templates/one-line/love-couple/result 1.webp',
    gradient: 'from-amber-500 to-orange-500'
  },
  {
    title: 'Minimalist Line Art',
    description: 'Modern faceless portraits for contemporary couples',
    image: '/images/templates/one-line/love-couple/result 2.webp',
    gradient: 'from-purple-500 to-indigo-500'
  },
  {
    title: 'Custom Style',
    description: 'Choose from various artistic interpretations',
    image: '/images/templates/one-line/love-couple/result 3.webp',
    gradient: 'from-green-500 to-teal-500'
  }
]

const testimonials = [
  {
    text: "The anniversary portrait exceeded our expectations! It captured our love perfectly.",
    author: "Emma & David",
    occasion: "10th Anniversary"
  },
  {
    text: "We gave this as a wedding gift and the couple absolutely loved it. So unique!",
    author: "Rachel S.",
    occasion: "Wedding Gift"
  },
  {
    text: "Our faceless couple portrait is the centerpiece of our bedroom. Simply beautiful.",
    author: "Mark & Lisa",
    occasion: "Valentine&apos;s Gift"
  }
]

export default function CouplePortraitFromPhotoPage() {
  return (
    <>
      <Script
        id="couple-portrait-schema"
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify({
            "@context": "https://schema.org",
            "@type": "Service",
            "name": "Custom Couple Portrait Service",
            "description": "Create romantic couple portraits from photos for anniversaries and special occasions",
            "provider": {
              "@type": "Organization",
              "name": "SmartyCrop"
            },
            "areaServed": "Worldwide",
            "serviceType": "Portrait Art Commission"
          })
        }}
      />

      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100">
        <Navigation />
        
        {/* Hero Section */}
        <section className="relative overflow-hidden pt-20 pb-32">
          <div className="absolute inset-0 bg-gradient-to-br from-rose-500/10 to-pink-500/10" />
          <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-20">
            <div className="text-center">
              <div className="inline-flex items-center gap-2 bg-rose-100 text-rose-700 px-4 py-2 rounded-full text-sm font-medium mb-6">
                <Heart className="w-4 h-4" />
                Romantic Portrait Art
              </div>
              
              <h1 className="text-5xl sm:text-6xl font-bold text-gray-900 mb-6 leading-tight">
                Custom Couple Portraits
                <span className="block text-transparent bg-clip-text bg-gradient-to-r from-rose-600 to-pink-600">
                  From Your Photos
                </span>
              </h1>
              
              <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
                Transform your favorite couple photos into stunning custom portraits. Perfect for 
                anniversaries, weddings, engagements, and romantic gifts that celebrate your love story.
              </p>
              
              <div className="flex flex-col sm:flex-row gap-4 justify-center">
                <Button asChild size="lg" className="text-lg px-8">
                  <Link href="/templates">
                    Create Couple Portrait
                    <ArrowRight className="ml-2 h-5 w-5" />
                  </Link>
                </Button>
                <Button asChild size="lg" variant="outline" className="text-lg px-8">
                  <Link href="#styles">
                    View Portrait Styles
                  </Link>
                </Button>
              </div>

              <div className="mt-8 flex items-center justify-center gap-6 text-sm text-gray-600">
                <div className="flex items-center gap-2">
                  <Users className="w-4 h-4" />
                  <span>20,000+ couples served</span>
                </div>
                <div className="flex items-center gap-2">
                  <Star className="w-4 h-4" />
                  <span>5-star reviews</span>
                </div>
                <div className="flex items-center gap-2">
                  <Sparkles className="w-4 h-4" />
                  <span>Instant creation</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Why Couple Portraits */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="grid lg:grid-cols-2 gap-12 items-center">
              <div className="relative">
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-4">
                    <div className="aspect-square rounded-xl overflow-hidden shadow-lg">
                      <Image
                        src="/images/templates/one-line/love-couple/result 1.webp"
                        alt="Watercolor couple portrait"
                        width={300}
                        height={300}
                        className="object-cover"
                      />
                    </div>
                    <div className="aspect-square rounded-xl overflow-hidden shadow-lg">
                      <Image
                        src="/images/templates/one-line/love-couple/result 2.webp"
                        alt="Oil painting couple portrait"
                        width={300}
                        height={300}
                        className="object-cover"
                      />
                    </div>
                  </div>
                  <div className="space-y-4 mt-8">
                    <div className="aspect-square rounded-xl overflow-hidden shadow-lg">
                      <Image
                        src="/images/templates/one-line/love-couple/result 3.webp"
                        alt="Minimalist couple portrait"
                        width={300}
                        height={300}
                        className="object-cover"
                      />
                    </div>
                    <div className="aspect-square rounded-xl overflow-hidden shadow-lg">
                      <Image
                        src="/images/templates/one-line/love-couple/result 4.webp"
                        alt="Custom couple portrait"
                        width={300}
                        height={300}
                        className="object-cover"
                      />
                    </div>
                  </div>
                </div>
              </div>
              <div>
                <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-6">
                  Celebrate Your Love Story
                </h2>
                <div className="prose prose-lg text-gray-600">
                  <p className="mb-4">
                    Every couple has a unique story worth celebrating. Our custom couple portraits 
                    capture the essence of your relationship, transforming precious moments into 
                    timeless artwork that you&apos;ll treasure forever.
                  </p>
                  <p className="mb-4">
                    Whether it&apos;s for an anniversary, wedding gift, or just because, a custom 
                    couple portrait is a meaningful way to honor your journey together.
                  </p>
                  <ul className="space-y-2 mt-6">
                    <li className="flex items-start gap-3">
                      <Check className="w-5 h-5 text-green-600 flex-shrink-0 mt-1" />
                      <span>Multiple artistic styles to match your taste</span>
                    </li>
                    <li className="flex items-start gap-3">
                      <Check className="w-5 h-5 text-green-600 flex-shrink-0 mt-1" />
                      <span>Perfect for any anniversary milestone</span>
                    </li>
                    <li className="flex items-start gap-3">
                      <Check className="w-5 h-5 text-green-600 flex-shrink-0 mt-1" />
                      <span>High-resolution files for printing</span>
                    </li>
                    <li className="flex items-start gap-3">
                      <Check className="w-5 h-5 text-green-600 flex-shrink-0 mt-1" />
                      <span>Instant delivery - no waiting weeks</span>
                    </li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Portrait Styles */}
        <section id="styles" className="py-20 bg-gradient-to-br from-rose-50 to-pink-50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Choose Your Portrait Style
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                From romantic watercolors to modern minimalist art, find the perfect style for your couple portrait
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
              {styleOptions.map((style, index) => (
                <div
                  key={index}
                  className="bg-white rounded-2xl overflow-hidden shadow-lg hover:shadow-xl transition-all group"
                >
                  <div className="aspect-square relative overflow-hidden">
                    <Image
                      src={style.image}
                      alt={style.title}
                      fill
                      className="object-cover group-hover:scale-105 transition-transform duration-300"
                    />
                    <div className={`absolute inset-0 bg-gradient-to-t ${style.gradient} opacity-20`} />
                  </div>
                  <div className="p-6">
                    <h3 className="text-xl font-semibold text-gray-900 mb-2">
                      {style.title}
                    </h3>
                    <p className="text-gray-600 text-sm">
                      {style.description}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Perfect For Section */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Perfect For Every Romantic Occasion
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Create meaningful gifts that celebrate your relationship milestones
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-8 mb-12">
              {occasions.map((occasion, index) => (
                <div
                  key={index}
                  className="text-center"
                >
                  <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br from-rose-500 to-pink-600 text-white rounded-2xl mb-4">
                    {occasion.icon}
                  </div>
                  <h3 className="text-xl font-semibold text-gray-900 mb-2">
                    {occasion.title}
                  </h3>
                  <p className="text-gray-600">
                    {occasion.description}
                  </p>
                </div>
              ))}
            </div>

            <div className="bg-gradient-to-br from-rose-50 to-pink-50 rounded-3xl p-8">
              <h3 className="text-2xl font-bold text-center mb-8 text-gray-900">
                Anniversary Milestones We Celebrate
              </h3>
              <div className="grid md:grid-cols-3 lg:grid-cols-4 gap-4">
                {[
                  '1st - Paper Anniversary',
                  '5th - Wood Anniversary',
                  '10th - Tin Anniversary',
                  '15th - Crystal Anniversary',
                  '20th - China Anniversary',
                  '25th - Silver Anniversary',
                  '40th - Ruby Anniversary',
                  '50th - Golden Anniversary'
                ].map((milestone, index) => (
                  <div key={index} className="flex items-center gap-2 bg-white rounded-lg px-4 py-3">
                    <Heart className="w-4 h-4 text-rose-600" />
                    <span className="text-gray-700 text-sm">{milestone}</span>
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
                Create Your Couple Portrait
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Transform your favorite photo into romantic art in minutes
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-8">
              {[
                {
                  step: '1',
                  title: 'Choose Your Photo',
                  description: 'Upload your favorite couple photo. Wedding photos, casual shots, or professional photos all work great.',
                  color: 'from-rose-500 to-pink-500'
                },
                {
                  step: '2',
                  title: 'Select Art Style',
                  description: 'Choose from watercolor, oil painting, line art, or other romantic styles.',
                  color: 'from-pink-500 to-purple-500'
                },
                {
                  step: '3',
                  title: 'Instant Download',
                  description: 'Receive your custom couple portrait instantly. Ready to print or share.',
                  color: 'from-purple-500 to-indigo-500'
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

        {/* Testimonials */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Love Stories in Art
              </h2>
              <p className="text-xl text-gray-600">
                See what couples are saying about their custom portraits
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-8">
              {testimonials.map((testimonial, index) => (
                <div
                  key={index}
                  className="bg-gradient-to-br from-rose-50 to-pink-50 rounded-xl p-6"
                >
                  <div className="flex mb-4">
                    {[...Array(5)].map((_, i) => (
                      <Star key={i} className="w-5 h-5 text-yellow-400 fill-current" />
                    ))}
                  </div>
                  <p className="text-gray-600 mb-4 italic">
                    &quot;{testimonial.text}&quot;
                  </p>
                  <div className="text-sm">
                    <p className="font-semibold text-gray-900">{testimonial.author}</p>
                    <p className="text-gray-500">{testimonial.occasion}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* FAQ Section */}
        <section className="py-20 bg-gradient-to-br from-gray-50 to-white">
          <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8">
            <h2 className="text-3xl font-bold text-center mb-12 text-gray-900">
              Frequently Asked Questions
            </h2>
            <div className="space-y-6">
              {[
                {
                  q: 'What makes a good couple photo for portraits?',
                  a: 'Any photo where both people are clearly visible works well. Wedding photos, engagement shots, casual photos, or professional portraits all make great source images.'
                },
                {
                  q: 'Can you create portraits for same-sex couples?',
                  a: 'Absolutely! We celebrate love in all its forms and create beautiful portraits for all couples.'
                },
                {
                  q: 'What is the best style for anniversary gifts?',
                  a: 'Watercolor and oil painting styles are popular for anniversaries, while minimalist line art is perfect for modern couples. Choose based on your personal taste!'
                },
                {
                  q: 'Can you add text or dates to the portrait?',
                  a: 'Yes! We can add names, anniversary dates, or special messages to personalize your couple portrait even more.'
                }
              ].map((item, index) => (
                <div key={index} className="bg-white rounded-xl p-6 shadow-md">
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">{item.q}</h3>
                  <p className="text-gray-600">{item.a}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* CTA Section */}
        <section className="py-20 bg-gradient-to-r from-rose-600 to-pink-600">
          <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
            <div>
              <Heart className="w-16 h-16 text-white mx-auto mb-6" />
              <h2 className="text-3xl sm:text-4xl font-bold text-white mb-4">
                Create Your Love Story in Art
              </h2>
              <p className="text-xl text-white/90 mb-8">
                Transform your favorite couple photo into a beautiful portrait today
              </p>
              <Button
                asChild
                size="lg"
                variant="secondary"
                className="text-lg px-8"
              >
                <Link href="/templates">
                  Start Creating Your Portrait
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