import { Metadata } from 'next'
import { JsonLd } from '@/components/seo/JsonLd'
import { createBlogPostSchema } from '@/lib/seo-schemas'
import { 
  Calendar,
  Clock,
  ArrowRight,
  Tag,
  Sparkles,
  Image,
  Users,
  Zap,
  Shield,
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

const blogPosts = [
  {
    id: 1,
    title: 'Introducing SmartyCrop: Revolutionary AI-Powered Image Processing',
    excerpt: 'Discover how SmartyCrop is transforming the way creators and businesses process images with cutting-edge AI technology.',
    content: `SmartyCrop represents a breakthrough in AI-powered image processing, offering professional-grade tools that are accessible to everyone. Our platform combines state-of-the-art machine learning models with an intuitive interface to deliver exceptional results.`,
    category: 'Product Launch',
    author: 'SmartyCrop Team',
    date: '2025-12-01',
    readTime: '5 min read',
    image: '/blog/introducing-smartycrop.jpg',
    tags: ['Product', 'AI', 'Launch'],
    featured: true,
  },
  {
    id: 2,
    title: 'Master Background Removal: A Complete Guide',
    excerpt: 'Learn professional techniques for perfect background removal using SmartyCrop\'s AI-powered tools.',
    content: `Background removal is one of the most requested image editing tasks. With SmartyCrop, you can achieve professional results in seconds. Our AI understands complex edges, hair details, and transparent objects.`,
    category: 'Tutorial',
    author: 'Design Team',
    date: '2025-11-28',
    readTime: '8 min read',
    image: '/blog/background-removal-guide.jpg',
    tags: ['Tutorial', 'Background Removal', 'Tips'],
  },
  {
    id: 3,
    title: 'Icon Extraction Made Simple: From Apps to Assets',
    excerpt: 'Extract high-quality icons from any source with SmartyCrop\'s specialized icon extraction mode.',
    content: `Whether you're a UI designer, developer, or digital artist, extracting clean icons is crucial. SmartyCrop's icon extraction mode is specifically optimized for logos, app icons, and UI elements.`,
    category: 'Feature Spotlight',
    author: 'Product Team',
    date: '2025-11-25',
    readTime: '6 min read',
    image: '/blog/icon-extraction.jpg',
    tags: ['Icons', 'Design', 'Feature'],
  },
  {
    id: 5,
    title: 'AI Portrait Mode: Professional Headshots in Seconds',
    excerpt: 'Create stunning portrait photos with our AI-powered portrait background removal.',
    content: `SmartyCrop's portrait mode uses advanced AI to detect faces and bodies, preserving every detail while removing backgrounds. Perfect for professional headshots, social media profiles, and ID photos.`,
    category: 'Feature Spotlight',
    author: 'AI Team',
    date: '2025-11-15',
    readTime: '5 min read',
    image: '/blog/portrait-mode.jpg',
    tags: ['Portrait', 'AI', 'Photography'],
  },
  {
    id: 6,
    title: 'SmartyCrop vs Traditional Tools: Why AI Wins',
    excerpt: 'Compare SmartyCrop\'s AI approach with traditional image editing tools and see the difference.',
    content: `Traditional image editing requires manual selection, hours of work, and professional skills. SmartyCrop's AI understands image context, recognizes objects, and delivers results that often exceed manual editing.`,
    category: 'Comparison',
    author: 'Research Team',
    date: '2025-11-10',
    readTime: '10 min read',
    image: '/blog/ai-comparison.jpg',
    tags: ['AI', 'Comparison', 'Technology'],
  },
]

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
        <section className="py-12 px-4 sm:px-6 lg:px-8 bg-gray-50 dark:bg-gray-900">
          <div className="max-w-7xl mx-auto">
            <div className="text-center mb-12">
              <h2 className="text-3xl font-bold text-gray-900 dark:text-white mb-4">
                Our Product Suite
              </h2>
              <p className="text-lg text-gray-600 dark:text-gray-300">
                Powerful AI tools designed for every image processing need
              </p>
            </div>
            
            <div className="grid md:grid-cols-3 gap-6 mb-12">
              <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm hover:shadow-lg transition-shadow">
                <div className="bg-blue-100 dark:bg-blue-900 w-12 h-12 rounded-lg flex items-center justify-center mb-4">
                  <Sparkles className="w-6 h-6 text-blue-600 dark:text-blue-400" />
                </div>
                <h3 className="text-lg font-semibold mb-2 text-gray-900 dark:text-white">
                  Background Removal
                </h3>
                <p className="text-gray-600 dark:text-gray-300 text-sm">
                  Remove backgrounds from any image with AI precision. Perfect for product photos, portraits, and creative projects.
                </p>
              </div>

              <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm hover:shadow-lg transition-shadow">
                <div className="bg-purple-100 dark:bg-purple-900 w-12 h-12 rounded-lg flex items-center justify-center mb-4">
                  <Image className="w-6 h-6 text-purple-600 dark:text-purple-400" />
                </div>
                <h3 className="text-lg font-semibold mb-2 text-gray-900 dark:text-white">
                  Icon Extraction
                </h3>
                <p className="text-gray-600 dark:text-gray-300 text-sm">
                  Extract clean icons and logos from screenshots or images. Ideal for designers and developers.
                </p>
              </div>

              <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm hover:shadow-lg transition-shadow">
                <div className="bg-green-100 dark:bg-green-900 w-12 h-12 rounded-lg flex items-center justify-center mb-4">
                  <Users className="w-6 h-6 text-green-600 dark:text-green-400" />
                </div>
                <h3 className="text-lg font-semibold mb-2 text-gray-900 dark:text-white">
                  Portrait Mode
                </h3>
                <p className="text-gray-600 dark:text-gray-300 text-sm">
                  Professional portrait enhancement with intelligent background removal and subject detection.
                </p>
              </div>
            </div>

            <div className="text-center">
              <a
                href="/extract"
                className="inline-flex items-center justify-center px-6 py-3 border border-transparent text-base font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 transition-colors"
              >
                Try All Features Free
                <ArrowRight className="ml-2 w-5 h-5" />
              </a>
            </div>
          </div>
        </section>

        {/* Featured Post */}
        {featuredPost && (
          <section className="py-12 px-4 sm:px-6 lg:px-8">
            <div className="max-w-7xl mx-auto">
              <div className="bg-white dark:bg-gray-800 rounded-2xl shadow-xl overflow-hidden">
                <div className="md:grid md:grid-cols-2">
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
                  <div className="p-8 md:p-12">
                    <p className="text-gray-600 dark:text-gray-300 mb-6">
                      {featuredPost.content}
                    </p>
                    <div className="flex flex-wrap gap-2 mb-6">
                      {featuredPost.tags.map((tag) => (
                        <span
                          key={tag}
                          className="px-3 py-1 bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 rounded-full text-sm"
                        >
                          {tag}
                        </span>
                      ))}
                    </div>
                    <a
                      href={`/blog/${featuredPost.id}`}
                      className="inline-flex items-center text-blue-600 dark:text-blue-400 hover:text-blue-700 dark:hover:text-blue-300 font-medium"
                    >
                      Read Full Article
                      <ArrowRight className="ml-2 w-4 h-4" />
                    </a>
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
                  <div className="bg-gradient-to-br from-gray-100 to-gray-200 dark:from-gray-700 dark:to-gray-600 h-48 flex items-center justify-center">
                    <Globe className="w-16 h-16 text-gray-400 dark:text-gray-500" />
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
                      <a
                        href={`/blog/${post.id}`}
                        className="text-blue-600 dark:text-blue-400 hover:text-blue-700 dark:hover:text-blue-300"
                      >
                        <ArrowRight className="w-5 h-5" />
                      </a>
                    </div>
                  </div>
                </article>
              ))}
            </div>
          </div>
        </section>

        {/* Newsletter Section */}
        <section className="py-16 px-4 sm:px-6 lg:px-8 bg-gradient-to-r from-blue-600 to-purple-600">
          <div className="max-w-4xl mx-auto text-center">
            <Shield className="w-12 h-12 text-white mx-auto mb-4" />
            <h2 className="text-3xl font-bold text-white mb-4">
              Stay Updated
            </h2>
            <p className="text-xl text-blue-100 mb-8">
              Get the latest tips, tutorials, and product updates delivered to your inbox.
            </p>
            <form className="flex flex-col sm:flex-row gap-4 max-w-md mx-auto">
              <input
                type="email"
                placeholder="Enter your email"
                className="flex-1 px-4 py-3 rounded-lg text-gray-900 placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-white"
              />
              <button
                type="submit"
                className="px-6 py-3 bg-white text-blue-600 font-medium rounded-lg hover:bg-gray-100 transition-colors"
              >
                Subscribe
              </button>
            </form>
            <p className="text-sm text-blue-100 mt-4">
              We respect your privacy. Unsubscribe at any time.
            </p>
          </div>
        </section>
      </div>
    </>
  )
}