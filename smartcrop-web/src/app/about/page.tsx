import { Metadata } from 'next'
import Link from 'next/link'
import { JsonLd } from '@/components/seo/JsonLd'
import { organizationSchema } from '@/lib/seo-schemas'
import { 
  Target, 
  Zap, 
  Shield,
  Globe,
  Award,
  TrendingUp,
  Heart
} from 'lucide-react'

export const metadata: Metadata = {
  title: 'About SmartyCrop - AI-Powered Image Processing Platform',
  description: 'SmartyCrop revolutionizes image editing with cutting-edge AI technology. Remove backgrounds, extract icons, and process images with unmatched precision and speed.',
  keywords: 'SmartyCrop, AI image processing, background removal company, image editing platform, photo editing software',
  openGraph: {
    title: 'About SmartyCrop - Leading AI Image Processing Platform',
    description: 'Discover how SmartyCrop is transforming image editing with AI-powered tools for background removal, icon extraction, and more.',
    type: 'website',
    url: 'https://smartycrop.com/about',
  },
}

export default function AboutPage() {
  return (
    <>
      <JsonLd data={organizationSchema} />
      
      <div className="min-h-screen bg-gradient-to-b from-gray-50 to-white dark:from-gray-900 dark:to-black">
        {/* Hero Section */}
        <section className="relative py-20 px-4 sm:px-6 lg:px-8">
          <div className="max-w-7xl mx-auto">
            <div className="text-center">
              <h1 className="text-4xl md:text-5xl font-bold text-gray-900 dark:text-white mb-6">
                Empowering Creativity with AI
              </h1>
              <p className="text-xl text-gray-600 dark:text-gray-300 max-w-3xl mx-auto">
                SmartyCrop is on a mission to democratize professional image editing, making advanced AI tools accessible to everyone from individual creators to enterprise teams.
              </p>
            </div>
          </div>
        </section>

        {/* Our Story Section */}
        <section className="py-16 px-4 sm:px-6 lg:px-8">
          <div className="max-w-7xl mx-auto">
            <div className="grid md:grid-cols-2 gap-12 items-center">
              <div>
                <h2 className="text-3xl font-bold text-gray-900 dark:text-white mb-6">
                  Our Story
                </h2>
                <div className="space-y-4 text-gray-600 dark:text-gray-300">
                  <p>
                    Founded in 2025, SmartyCrop emerged from a simple observation: professional image editing tools were either too complex for casual users or too basic for professional needs.
                  </p>
                  <p>
                    We believed there was a better way. By harnessing the power of cutting-edge AI models and combining them with an intuitive interface, we created a platform that delivers professional results without the steep learning curve.
                  </p>
                  <p>
                    Today, SmartyCrop serves thousands of users worldwide, from e-commerce businesses needing bulk background removal to designers extracting icons for their next project.
                  </p>
                </div>
              </div>
              <div className="bg-gradient-to-br from-blue-100 to-purple-100 dark:from-blue-900 dark:to-purple-900 rounded-2xl p-8">
                <div className="grid grid-cols-2 gap-6 text-center">
                  <div>
                    <div className="text-3xl font-bold text-blue-600 dark:text-blue-400">50K+</div>
                    <div className="text-sm text-gray-600 dark:text-gray-300">Images Processed</div>
                  </div>
                  <div>
                    <div className="text-3xl font-bold text-purple-600 dark:text-purple-400">10K+</div>
                    <div className="text-sm text-gray-600 dark:text-gray-300">Happy Users</div>
                  </div>
                  <div>
                    <div className="text-3xl font-bold text-blue-600 dark:text-blue-400">99.9%</div>
                    <div className="text-sm text-gray-600 dark:text-gray-300">Uptime</div>
                  </div>
                  <div>
                    <div className="text-3xl font-bold text-purple-600 dark:text-purple-400">4.8/5</div>
                    <div className="text-sm text-gray-600 dark:text-gray-300">User Rating</div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Our Values Section */}
        <section className="py-16 px-4 sm:px-6 lg:px-8 bg-gray-50 dark:bg-gray-900">
          <div className="max-w-7xl mx-auto">
            <h2 className="text-3xl font-bold text-center text-gray-900 dark:text-white mb-12">
              Our Values
            </h2>
            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
              <div className="text-center">
                <div className="bg-blue-100 dark:bg-blue-900 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                  <Zap className="w-8 h-8 text-blue-600 dark:text-blue-400" />
                </div>
                <h3 className="text-xl font-semibold mb-2 text-gray-900 dark:text-white">Innovation</h3>
                <p className="text-gray-600 dark:text-gray-300">
                  Continuously pushing the boundaries of what&apos;s possible with AI image processing
                </p>
              </div>
              <div className="text-center">
                <div className="bg-green-100 dark:bg-green-900 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                  <Target className="w-8 h-8 text-green-600 dark:text-green-400" />
                </div>
                <h3 className="text-xl font-semibold mb-2 text-gray-900 dark:text-white">Precision</h3>
                <p className="text-gray-600 dark:text-gray-300">
                  Delivering pixel-perfect results that meet professional standards
                </p>
              </div>
              <div className="text-center">
                <div className="bg-purple-100 dark:bg-purple-900 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                  <Shield className="w-8 h-8 text-purple-600 dark:text-purple-400" />
                </div>
                <h3 className="text-xl font-semibold mb-2 text-gray-900 dark:text-white">Privacy</h3>
                <p className="text-gray-600 dark:text-gray-300">
                  Your images are your own - we never store or share your data
                </p>
              </div>
              <div className="text-center">
                <div className="bg-orange-100 dark:bg-orange-900 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                  <Globe className="w-8 h-8 text-orange-600 dark:text-orange-400" />
                </div>
                <h3 className="text-xl font-semibold mb-2 text-gray-900 dark:text-white">Accessibility</h3>
                <p className="text-gray-600 dark:text-gray-300">
                  Making professional tools available to everyone, everywhere
                </p>
              </div>
            </div>
          </div>
        </section>

        {/* Why Choose SmartyCrop Section */}
        <section className="py-16 px-4 sm:px-6 lg:px-8">
          <div className="max-w-7xl mx-auto">
            <h2 className="text-3xl font-bold text-center text-gray-900 dark:text-white mb-12">
              Why Choose SmartyCrop?
            </h2>
            <div className="grid md:grid-cols-3 gap-8">
              <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-lg">
                <Award className="w-12 h-12 text-blue-600 dark:text-blue-400 mb-4" />
                <h3 className="text-xl font-semibold mb-3 text-gray-900 dark:text-white">
                  Industry-Leading AI
                </h3>
                <p className="text-gray-600 dark:text-gray-300">
                  Powered by state-of-the-art AI models trained on millions of images for unparalleled accuracy and speed.
                </p>
              </div>
              <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-lg">
                <TrendingUp className="w-12 h-12 text-green-600 dark:text-green-400 mb-4" />
                <h3 className="text-xl font-semibold mb-3 text-gray-900 dark:text-white">
                  Scalable Solutions
                </h3>
                <p className="text-gray-600 dark:text-gray-300">
                  From individual creators to enterprise teams, our platform scales to meet your needs with flexible pricing.
                </p>
              </div>
              <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-lg">
                <Heart className="w-12 h-12 text-red-600 dark:text-red-400 mb-4" />
                <h3 className="text-xl font-semibold mb-3 text-gray-900 dark:text-white">
                  Customer-First Approach
                </h3>
                <p className="text-gray-600 dark:text-gray-300">
                  We listen to our users and continuously improve our platform based on real feedback and needs.
                </p>
              </div>
            </div>
          </div>
        </section>

        {/* CTA Section */}
        <section className="py-16 px-4 sm:px-6 lg:px-8 bg-gradient-to-r from-blue-600 to-purple-600">
          <div className="max-w-4xl mx-auto text-center">
            <h2 className="text-3xl font-bold text-white mb-6">
              Ready to Transform Your Images?
            </h2>
            <p className="text-xl text-blue-100 mb-8">
              Join thousands of users who trust SmartyCrop for their image processing needs.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link
                href="/extract"
                className="inline-flex items-center justify-center px-6 py-3 border border-transparent text-base font-medium rounded-md text-blue-600 bg-white hover:bg-gray-50 transition-colors"
              >
                Try It Free
              </Link>
              <a
                href="/pricing"
                className="inline-flex items-center justify-center px-6 py-3 border border-white text-base font-medium rounded-md text-white hover:bg-white hover:text-blue-600 transition-colors"
              >
                View Pricing
              </a>
            </div>
          </div>
        </section>
      </div>
    </>
  )
}