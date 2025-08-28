import { Metadata } from 'next'
import Link from 'next/link'
import Script from 'next/script'
import Image from 'next/image'
import { Navigation } from '@/components/marketing/Navigation'
import { Footer } from '@/components/marketing/Footer'
import { Button } from '@/components/ui/button'
import { 
  Heart,
  Star,
  Rainbow,
  Palette,
  ArrowRight,
  Check,
  Gift,
  Clock
} from 'lucide-react'

export const metadata: Metadata = {
  title: 'Pet Memorial Portrait | Rainbow Bridge Art | Pet Loss Gift | SmartyCrop',
  description: 'Create beautiful pet memorial portraits from photos. Rainbow bridge art for pet loss. Custom dog and cat memorial portraits. Sympathy gifts for pet owners. Instant digital delivery.',
  keywords: [
    'pet memorial portrait', 'rainbow bridge portrait', 'pet memorial art',
    'pet loss gift', 'pet sympathy gift', 'dog memorial portrait',
    'cat memorial portrait', 'pet remembrance gift', 'rainbow bridge art',
    'deceased pet portrait', 'pet tribute art', 'pet memory portrait',
    'custom pet memorial', 'pet angel portrait', 'pet heaven art',
    'pet loss memorial', 'pet grief gift', 'pet bereavement gift',
    'dog rainbow bridge', 'cat rainbow bridge', 'pet memorial painting',
    'watercolor pet memorial', 'digital pet memorial', 'pet memorial commission'
  ],
  openGraph: {
    title: 'Pet Memorial Portrait - Rainbow Bridge Art for Pet Loss',
    description: 'Honor your beloved pet with a beautiful memorial portrait. Rainbow bridge art and sympathy gifts.',
    url: 'https://smartycrop.com/pet-memorial-portrait',
    siteName: 'SmartyCrop',
    type: 'website',
  },
  alternates: {
    canonical: 'https://smartycrop.com/pet-memorial-portrait',
  },
}

const testimonials = [
  {
    text: "The rainbow bridge portrait of our beloved Max brought tears of joy. It&apos;s a beautiful way to remember him.",
    author: "Sarah M.",
    pet: "Golden Retriever"
  },
  {
    text: "Such a meaningful gift for my friend who lost her cat. The watercolor style was perfect.",
    author: "Emily R.",
    pet: "Tabby Cat"
  },
  {
    text: "Beautiful memorial portrait. It helps keep our dog&apos;s memory alive in our home.",
    author: "Mike D.",
    pet: "German Shepherd"
  }
]

export default function PetMemorialPortraitPage() {
  return (
    <>
      <Script
        id="pet-memorial-portrait-schema"
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify({
            "@context": "https://schema.org",
            "@type": "Service",
            "name": "Pet Memorial Portrait Service",
            "description": "Custom pet memorial portraits and rainbow bridge art",
            "provider": {
              "@type": "Organization",
              "name": "SmartyCrop"
            },
            "areaServed": "Worldwide",
            "serviceType": "Pet Memorial Art"
          })
        }}
      />

      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100">
        <Navigation />
        
        {/* Hero Section */}
        <section className="relative overflow-hidden pt-20 pb-32">
          <div className="absolute inset-0 bg-gradient-to-br from-purple-500/10 to-pink-500/10" />
          <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-20">
            <div className="text-center">
              <div className="inline-flex items-center gap-2 bg-purple-100 text-purple-700 px-4 py-2 rounded-full text-sm font-medium mb-6">
                <Rainbow className="w-4 h-4" />
                Rainbow Bridge Memorial Art
              </div>
              
              <h1 className="text-5xl sm:text-6xl font-bold text-gray-900 mb-6 leading-tight">
                Pet Memorial Portraits
                <span className="block text-transparent bg-clip-text bg-gradient-to-r from-purple-600 to-pink-600">
                  Honor Their Memory
                </span>
              </h1>
              
              <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
                Create a beautiful memorial portrait of your beloved pet. Transform cherished photos 
                into rainbow bridge art that celebrates their life and keeps their memory alive forever.
              </p>
              
              <div className="flex flex-col sm:flex-row gap-4 justify-center">
                <Button asChild size="lg" className="text-lg px-8">
                  <Link href="/templates">
                    Create Memorial Portrait
                    <ArrowRight className="ml-2 h-5 w-5" />
                  </Link>
                </Button>
                <Button asChild size="lg" variant="outline" className="text-lg px-8">
                  <Link href="#styles">
                    View Memorial Styles
                  </Link>
                </Button>
              </div>

              <div className="mt-8 flex items-center justify-center gap-6 text-sm text-gray-600">
                <div className="flex items-center gap-2">
                  <Heart className="w-4 h-4 text-red-500" />
                  <span>10,000+ memorials created</span>
                </div>
                <div className="flex items-center gap-2">
                  <Star className="w-4 h-4 text-yellow-500" />
                  <span>4.9/5 rating</span>
                </div>
                <div className="flex items-center gap-2">
                  <Clock className="w-4 h-4 text-blue-500" />
                  <span>Instant delivery</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Rainbow Bridge Section */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="grid lg:grid-cols-2 gap-12 items-center">
              <div>
                <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-6">
                  The Rainbow Bridge Poem
                </h2>
                <div className="prose prose-lg text-gray-600">
                  <p className="mb-4">
                    &quot;Just this side of heaven is a place called Rainbow Bridge. When a pet dies 
                    that has been especially close to someone here, your pet goes to Rainbow Bridge.&quot;
                  </p>
                  <p className="mb-4">
                    Our memorial portraits capture the essence of your pet&apos;s spirit, creating a 
                    lasting tribute that brings comfort during difficult times.
                  </p>
                  <ul className="space-y-2 mt-6">
                    <li className="flex items-start gap-3">
                      <Check className="w-5 h-5 text-green-600 flex-shrink-0 mt-1" />
                      <span>Personalized with your pet&apos;s name and dates</span>
                    </li>
                    <li className="flex items-start gap-3">
                      <Check className="w-5 h-5 text-green-600 flex-shrink-0 mt-1" />
                      <span>Available in multiple artistic styles</span>
                    </li>
                    <li className="flex items-start gap-3">
                      <Check className="w-5 h-5 text-green-600 flex-shrink-0 mt-1" />
                      <span>High-resolution digital file for printing</span>
                    </li>
                    <li className="flex items-start gap-3">
                      <Check className="w-5 h-5 text-green-600 flex-shrink-0 mt-1" />
                      <span>Optional rainbow bridge background</span>
                    </li>
                  </ul>
                </div>
              </div>
              <div className="relative">
                <div className="aspect-square rounded-2xl overflow-hidden shadow-2xl">
                  <Image
                    src="/images/style-samples/watercolor-sample.webp"
                    alt="Pet memorial portrait example"
                    width={600}
                    height={600}
                    className="object-cover"
                  />
                  <div className="absolute inset-0 bg-gradient-to-t from-black/30 to-transparent" />
                  <div className="absolute bottom-4 left-4 text-white">
                    <p className="text-sm font-medium">Rainbow Bridge Memorial</p>
                    <p className="text-xs opacity-90">Watercolor Style</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Memorial Styles */}
        <section id="styles" className="py-20 bg-gradient-to-br from-purple-50 to-pink-50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Memorial Art Styles
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Choose from various artistic styles to create the perfect memorial for your beloved pet
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-8">
              {[
                {
                  icon: <Palette className="w-6 h-6" />,
                  title: 'Watercolor Memorial',
                  description: 'Soft, ethereal watercolor style perfect for rainbow bridge portraits',
                  image: '/images/templates/watercolor/soft/preview.webp'
                },
                {
                  icon: <Heart className="w-6 h-6" />,
                  title: 'Classic Oil Painting',
                  description: 'Timeless oil painting style for a lasting tribute',
                  image: '/images/style-samples/oil-painting-sample.webp'
                },
                {
                  icon: <Star className="w-6 h-6" />,
                  title: 'Minimalist Line Art',
                  description: 'Simple, elegant line art for modern memorial displays',
                  image: '/images/templates/one-line/detailed/preview-pet.webp'
                }
              ].map((style, index) => (
                <div
                  key={index}
                  className="bg-white rounded-2xl overflow-hidden shadow-lg hover:shadow-xl transition-shadow"
                >
                  <div className="aspect-square relative">
                    <Image
                      src={style.image}
                      alt={style.title}
                      fill
                      className="object-cover"
                    />
                    <div className="absolute inset-0 bg-gradient-to-t from-black/50 to-transparent" />
                    <div className="absolute top-4 left-4 inline-flex items-center justify-center w-12 h-12 bg-white/90 backdrop-blur-sm text-purple-600 rounded-xl">
                      {style.icon}
                    </div>
                  </div>
                  <div className="p-6">
                    <h3 className="text-xl font-semibold text-gray-900 mb-2">
                      {style.title}
                    </h3>
                    <p className="text-gray-600">
                      {style.description}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* How It Works */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                How to Create Your Pet Memorial
              </h2>
              <p className="text-xl text-gray-600 max-w-3xl mx-auto">
                Three simple steps to create a lasting tribute to your beloved companion
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-8">
              {[
                {
                  step: '1',
                  title: 'Upload Photo',
                  description: 'Choose your favorite photo of your pet. Any clear photo works beautifully.',
                  color: 'from-purple-500 to-pink-500'
                },
                {
                  step: '2',
                  title: 'Select Style',
                  description: 'Choose from watercolor, oil painting, or minimalist styles for your memorial.',
                  color: 'from-pink-500 to-red-500'
                },
                {
                  step: '3',
                  title: 'Receive Memorial',
                  description: 'Get your memorial portrait instantly. Download and print in any size.',
                  color: 'from-red-500 to-orange-500'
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
        <section className="py-20 bg-gradient-to-br from-gray-50 to-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
                Memories That Last Forever
              </h2>
              <p className="text-xl text-gray-600">
                Join thousands who have honored their pets with memorial portraits
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-8">
              {testimonials.map((testimonial, index) => (
                <div
                  key={index}
                  className="bg-white rounded-xl p-6 shadow-md"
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
                    <p className="text-gray-500">{testimonial.pet} Owner</p>
                  </div>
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
                  q: 'Can you add angel wings or a halo to my pet&apos;s portrait?',
                  a: 'Yes! We can add rainbow bridge elements, angel wings, halos, or any memorial touches you&apos;d like.'
                },
                {
                  q: 'What if I only have old or low-quality photos?',
                  a: 'Our AI technology works well with most photos. As long as your pet&apos;s face is visible, we can create a beautiful memorial.'
                },
                {
                  q: 'Can you include multiple pets in one memorial?',
                  a: 'Absolutely! We can create memorial portraits with multiple pets together, perfect for pets who were companions.'
                },
                {
                  q: 'How soon will I receive my memorial portrait?',
                  a: 'Your memorial portrait is generated instantly and available for immediate download. No waiting during difficult times.'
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
        <section className="py-20 bg-gradient-to-r from-purple-600 to-pink-600">
          <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
            <div>
              <Gift className="w-16 h-16 text-white mx-auto mb-6" />
              <h2 className="text-3xl sm:text-4xl font-bold text-white mb-4">
                Create Your Pet&apos;s Memorial Portrait Today
              </h2>
              <p className="text-xl text-white/90 mb-8">
                Honor their memory with a beautiful portrait that celebrates the joy they brought to your life
              </p>
              <Button
                asChild
                size="lg"
                variant="secondary"
                className="text-lg px-8"
              >
                <Link href="/templates">
                  Start Creating Memorial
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