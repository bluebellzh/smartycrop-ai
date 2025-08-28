'use client'

import { motion } from "framer-motion"
import { Grid3X3, User, Package, Palette, Wand2, Brush, Briefcase, ArrowRight } from "lucide-react"
import { Button } from "@/components/ui/button"
import Link from "next/link"

const modes = [
  {
    id: 'icon',
    title: 'Icon Extraction',
    description: 'Extract individual icons from grids and sprite sheets with AI precision',
    icon: Grid3X3,
    color: 'from-blue-600 to-indigo-600',
    lightColor: 'from-blue-50 to-indigo-50',
    href: '/extract?mode=icon',
    features: ['Grid detection', 'Auto-cropping', 'Batch export']
  },
  {
    id: 'portrait',
    title: 'Portrait Processing',
    description: 'Remove backgrounds and transform portraits into stunning art styles',
    icon: User,
    color: 'from-purple-600 to-pink-600',
    lightColor: 'from-purple-50 to-pink-50',
    href: '/extract?mode=portrait',
    features: ['Background removal', 'Art transformation', 'HD quality']
  },
  {
    id: 'object',
    title: 'Object Segmentation',
    description: 'Extract any object from complex backgrounds with smart AI detection',
    icon: Package,
    color: 'from-green-600 to-emerald-600',
    lightColor: 'from-green-50 to-emerald-50',
    href: '/extract?mode=object',
    features: ['Smart detection', 'Clean edges', 'Multiple objects']
  },
  {
    id: 'one-line',
    title: 'One-Line Art',
    description: 'Transform photos into minimalist continuous line drawings',
    icon: Wand2,
    color: 'from-purple-600 to-pink-600',
    lightColor: 'from-purple-50 to-pink-50',
    href: '/styles/one-line/create',
    features: ['3 templates', 'Instant preview', 'Vector export'],
    isNew: true
  },
  {
    id: 'watercolor',
    title: 'Watercolor Style',
    description: 'Create soft, artistic watercolor paintings from your photos',
    icon: Brush,
    color: 'from-cyan-500 to-blue-600',
    lightColor: 'from-cyan-50 to-blue-50',
    href: '/styles/watercolor/create',
    features: ['2 styles', 'Soft effects', 'Print-ready'],
    isNew: true
  },
  {
    id: 'oil-painting',
    title: 'Oil Painting',
    description: 'Classical oil painting effects with rich textures and colors',
    icon: Palette,
    color: 'from-amber-500 to-orange-600',
    lightColor: 'from-amber-50 to-orange-50',
    href: '/styles/oil-painting/create',
    features: ['Impressionist', 'Classic style', 'Museum quality'],
    isNew: true
  },
  {
    id: 'professional',
    title: 'Professional Headshots',
    description: 'Transform photos into professional LinkedIn and business portraits',
    icon: Briefcase,
    color: 'from-gray-600 to-slate-700',
    lightColor: 'from-gray-50 to-slate-50',
    href: '/styles/professional/create',
    features: ['LinkedIn headshots', 'Real estate agents', 'MLS photos'],
    isNew: true
  }
]

export function ModeShowcaseWithStyles() {
  return (
    <section className="py-24 bg-gradient-to-b from-gray-50 to-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <h2 className="text-3xl sm:text-4xl lg:text-5xl font-bold text-gray-900 mb-4">
            Powerful Processing & Art Styles
          </h2>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Extract, remove backgrounds, or transform your images into stunning artistic styles
          </p>
        </motion.div>

        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {modes.map((mode, index) => (
            <motion.div
              key={mode.id}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: index * 0.1 }}
              viewport={{ once: true }}
              className="group relative"
            >
              <div className="h-full bg-white rounded-2xl p-6 shadow-sm border border-gray-100 hover:shadow-xl hover:border-gray-200 transition-all duration-300">
                {/* New badge */}
                {mode.isNew && (
                  <div className="absolute -top-2 -right-2 bg-gradient-to-r from-purple-600 to-pink-600 text-white text-xs font-bold px-3 py-1 rounded-full shadow-md">
                    NEW
                  </div>
                )}

                {/* Icon */}
                <div className={`inline-flex p-3 rounded-xl bg-gradient-to-r ${mode.lightColor} mb-4`}>
                  <mode.icon className="h-6 w-6 text-gray-700" />
                </div>

                {/* Content */}
                <h3 className="text-xl font-semibold text-gray-900 mb-2">
                  {mode.title}
                </h3>
                <p className="text-gray-600 text-sm mb-4">
                  {mode.description}
                </p>

                {/* Features */}
                <div className="space-y-2 mb-6">
                  {mode.features.map((feature, idx) => (
                    <div key={idx} className="flex items-center gap-2 text-sm text-gray-500">
                      <svg className="w-4 h-4 text-green-500 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                        <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                      </svg>
                      <span>{feature}</span>
                    </div>
                  ))}
                </div>

                {/* CTA */}
                <Button
                  asChild
                  variant="ghost"
                  className="w-full justify-center text-gray-700 hover:text-gray-900 font-medium group border border-gray-200 hover:border-gray-300"
                >
                  <a href={mode.href}>
                    Try Now
                    <ArrowRight className="ml-2 h-4 w-4 transition-transform group-hover:translate-x-1" />
                  </a>
                </Button>

                {/* Hover gradient effect */}
                <div className={`absolute inset-0 rounded-2xl bg-gradient-to-r ${mode.color} opacity-0 group-hover:opacity-5 transition-opacity duration-300 pointer-events-none`} />
              </div>
            </motion.div>
          ))}
        </div>

        {/* CTA Section */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.3 }}
          viewport={{ once: true }}
          className="text-center mt-12"
        >
          <p className="text-gray-600 mb-4">
            All features available with our flexible points system
          </p>
          <Button
            asChild
            size="lg"
            className="bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 text-white px-8 py-6 text-lg font-semibold rounded-2xl shadow-lg hover:shadow-xl transform hover:-translate-y-0.5 transition-all duration-200"
          >
            <Link href="/extract">
              Get Started Free
              <ArrowRight className="ml-2 h-5 w-5" />
            </Link>
          </Button>
        </motion.div>
      </div>
    </section>
  )
}