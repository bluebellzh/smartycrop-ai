import { Metadata } from 'next'
import Link from 'next/link'
import Image from 'next/image'
import { JsonLd } from '@/components/seo/JsonLd'
import { createBlogPostSchema } from '@/lib/seo-schemas'
import { blogPosts } from '@/lib/blog-posts'
import { NewsletterForm } from '@/components/blog/NewsletterForm'
import { 
  Calendar,
  Clock,
  ArrowRight,
  Tag,
  Sparkles,
  Image as ImageIcon,
  Users,
  Globe
} from 'lucide-react'

export const metadata: Metadata = {
  title: 'Blog - SmartyCrop AI Image Processing Insights',
  description: 'Discover the latest updates, tutorials, and insights about AI-powered image processing, background removal techniques, and SmartyCrop features.',
  keywords: 'AI image processing blog, background removal tutorials, image editing tips, SmartyCrop updates',
  openGraph: {
    title: 'SmartyCrop Blog - AI Image Processing Insights',
    description: 'Stay updated with the latest tutorials and insights from SmartyCrop.',
    type: 'website',
    url: 'https://smartycrop.com/blog',
  },
}

export default function BlogPage() {
  const featuredPost = blogPosts.find(post => post.featured)
  const regularPosts = blogPosts.filter(post => !post.featured)

  return (
    <>
      <JsonLd data={{
        "@context": "https://schema.org",
        "@type": "Blog",
        "name": "SmartyCrop Blog",
        "description": "AI image processing insights and tutorials",
        "url": "https://smartycrop.com/blog",
        "blogPost": blogPosts.map(post => createBlogPostSchema({
          title: post.title,
          description: post.excerpt,
          author: post.author,
          datePublished: post.date,
          dateModified: post.date,
          image: `https://smartycrop.com${post.image}`,
          url: `https://smartycrop.com/blog/${post.id}`,
        }))
      }} />
      
      <div className="min-h-screen bg-gradient-to-b from-gray-50 to-white dark:from-gray-900 dark:to-black">
        {/* Hero Section */}
        <section className="relative py-16 px-4 sm:px-6 lg:px-8">
          <div className="max-w-7xl mx-auto text-center">
            <h1 className="text-4xl md:text-5xl font-bold text-gray-900 dark:text-white mb-6">
              SmartyCrop Blog
            </h1>
            <p className="text-xl text-gray-600 dark:text-gray-300 max-w-3xl mx-auto">
              Discover the latest updates, tutorials, and insights about AI-powered image processing
            </p>
          </div>
        </section>

        {/* Product Introduction Section */}
        <section className="py-12 px-4 sm:px-6 lg:px-8 bg-gradient-to-br from-purple-50 via-pink-50 to-blue-50 dark:from-gray-900 dark:via-purple-900/20 dark:to-gray-900">
          <div className="max-w-7xl mx-auto">
            <div className="text-center mb-12">
              <div className="inline-flex items-center gap-2 bg-gradient-to-r from-purple-100 to-pink-100 dark:from-purple-900 dark:to-pink-900 px-4 py-2 rounded-full mb-4">
                <Sparkles className="w-4 h-4 text-purple-600 dark:text-purple-400" />
                <span className="text-sm font-semibold text-purple-700 dark:text-purple-300">NEW: AI Art Styles</span>
              </div>
              <h2 className="text-3xl font-bold text-gray-900 dark:text-white mb-4">
                Our AI-Powered Creative Suite
              </h2>
              <p className="text-lg text-gray-600 dark:text-gray-300">
                Transform your images with cutting-edge AI technology
              </p>
            </div>
            
            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
              <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm hover:shadow-lg transition-all hover:-translate-y-1 border border-purple-100 dark:border-purple-900">
                <div className="bg-gradient-to-br from-purple-100 to-pink-100 dark:from-purple-900 dark:to-pink-900 w-12 h-12 rounded-lg flex items-center justify-center mb-4">
                  <Sparkles className="w-6 h-6 text-purple-600 dark:text-purple-400" />
                </div>
                <h3 className="text-lg font-semibold mb-2 text-gray-900 dark:text-white">
                  AI Art Styles
                </h3>
                <p className="text-gray-600 dark:text-gray-300 text-sm">
                  Transform portraits into one-line art, watercolors, and oil paintings with AI.
                </p>
              </div>

              <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm hover:shadow-lg transition-all hover:-translate-y-1">
                <div className="bg-blue-100 dark:bg-blue-900 w-12 h-12 rounded-lg flex items-center justify-center mb-4">
                  <Sparkles className="w-6 h-6 text-blue-600 dark:text-blue-400" />
                </div>
                <h3 className="text-lg font-semibold mb-2 text-gray-900 dark:text-white">
                  Background Removal
                </h3>
                <p className="text-gray-600 dark:text-gray-300 text-sm">
                  Remove backgrounds instantly with 99% accuracy using advanced AI.
                </p>
              </div>

              <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm hover:shadow-lg transition-all hover:-translate-y-1">
                <div className="bg-purple-100 dark:bg-purple-900 w-12 h-12 rounded-lg flex items-center justify-center mb-4">
                  <ImageIcon className="w-6 h-6 text-purple-600 dark:text-purple-400" />
                </div>
                <h3 className="text-lg font-semibold mb-2 text-gray-900 dark:text-white">
                  Icon Extraction
                </h3>
                <p className="text-gray-600 dark:text-gray-300 text-sm">
                  Extract clean icons and logos from any source with precision.
                </p>
              </div>

              <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm hover:shadow-lg transition-all hover:-translate-y-1">
                <div className="bg-green-100 dark:bg-green-900 w-12 h-12 rounded-lg flex items-center justify-center mb-4">
                  <Users className="w-6 h-6 text-green-600 dark:text-green-400" />
                </div>
                <h3 className="text-lg font-semibold mb-2 text-gray-900 dark:text-white">
                  Portrait Mode
                </h3>
                <p className="text-gray-600 dark:text-gray-300 text-sm">
                  Professional portrait enhancement with intelligent edge detection.
                </p>
              </div>
            </div>

            <div className="text-center">
              <Link
                href="/templates"
                className="inline-flex items-center justify-center px-8 py-3 border border-transparent text-base font-medium rounded-xl text-white bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 transition-all shadow-lg hover:shadow-xl transform hover:-translate-y-0.5 mr-4"
              >
                Explore Art Styles
                <ArrowRight className="ml-2 w-5 h-5" />
              </Link>
              <Link
                href="/extract"
                className="inline-flex items-center justify-center px-8 py-3 border-2 border-gray-200 dark:border-gray-700 text-base font-medium rounded-xl text-gray-700 dark:text-gray-300 bg-white dark:bg-gray-800 hover:bg-gray-50 dark:hover:bg-gray-700 transition-all"
              >
                Try Background Removal
              </Link>
            </div>
          </div>
        </section>

        {/* Featured Post */}
        {featuredPost && (
          <section className="py-12 px-4 sm:px-6 lg:px-8">
            <div className="max-w-7xl mx-auto">
              <div className="bg-white dark:bg-gray-800 rounded-2xl shadow-xl overflow-hidden">
                <div className="md:grid md:grid-cols-2">
                  <div className="relative h-64 md:h-auto">
                    <Image 
                      src={featuredPost.image} 
                      alt={featuredPost.title}
                      fill
                      className="object-cover"
                    />
                  </div>
                  <div className="bg-gradient-to-br from-blue-500 to-purple-600 p-8 md:p-12 flex items-center">
                    <div className="w-full">
                      <div className="flex items-center text-white/80 text-sm mb-4">
                        <Tag className="w-4 h-4 mr-2" />
                        <span>{featuredPost.category}</span>
                        <span className="mx-2">•</span>
                        <span>Featured</span>
                      </div>
                      <h2 className="text-3xl md:text-4xl font-bold text-white mb-4">
                        {featuredPost.title}
                      </h2>
                      <p className="text-white/90 mb-6">
                        {featuredPost.excerpt}
                      </p>
                      <div className="flex items-center text-white/80 text-sm">
                        <Calendar className="w-4 h-4 mr-2" />
                        <span>{featuredPost.date}</span>
                        <span className="mx-3">•</span>
                        <Clock className="w-4 h-4 mr-2" />
                        <span>{featuredPost.readTime}</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </section>
        )}

        {/* Regular Posts Grid */}
        <section className="py-12 px-4 sm:px-6 lg:px-8">
          <div className="max-w-7xl mx-auto">
            <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-8">
              Latest Articles
            </h2>
            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
              {regularPosts.map((post) => (
                <article
                  key={post.id}
                  className="bg-white dark:bg-gray-800 rounded-xl shadow-sm hover:shadow-lg transition-shadow overflow-hidden"
                >
                  <div className="relative h-48 bg-gradient-to-br from-gray-100 to-gray-200 dark:from-gray-700 dark:to-gray-600">
                    <Image 
                      src={post.image} 
                      alt={post.title}
                      fill
                      className="object-cover"
                    />
                  </div>
                  <div className="p-6">
                    <div className="flex items-center text-sm text-gray-500 dark:text-gray-400 mb-3">
                      <Tag className="w-4 h-4 mr-2" />
                      <span>{post.category}</span>
                      <span className="mx-2">•</span>
                      <span>{post.readTime}</span>
                    </div>
                    <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-3">
                      {post.title}
                    </h3>
                    <p className="text-gray-600 dark:text-gray-300 mb-4 line-clamp-3">
                      {post.excerpt}
                    </p>
                    <div className="flex items-center justify-between">
                      <div className="text-sm text-gray-500 dark:text-gray-400">
                        <span>{post.author}</span>
                        <span className="mx-2">•</span>
                        <span>{post.date}</span>
                      </div>
                      <Link
                        href={`/blog/${post.id}`}
                        className="text-blue-600 dark:text-blue-400 hover:text-blue-700 dark:hover:text-blue-300"
                      >
                        <ArrowRight className="w-5 h-5" />
                      </Link>
                    </div>
                  </div>
                </article>
              ))}
            </div>
          </div>
        </section>

        {/* Newsletter Section */}
        <NewsletterForm />
      </div>
    </>
  )
}