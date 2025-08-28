'use client'

import Link from 'next/link'
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { motion } from "framer-motion"
import { ArrowRight, Grid3X3, User, Package } from "lucide-react"

interface Mode {
  id: 'icon' | 'portrait' | 'object'
  title: string
  description: string
  features: string[]
  beforeImage: string
  afterImage: string | string[]
  cta: { text: string; href: string }
  icon: React.ComponentType<{ className?: string }>
}

const modes: Mode[] = [
  {
    id: 'icon',
    title: 'Icon Extraction',
    description: 'Extract individual icons from grids and sprite sheets with AI precision',
    features: [
      'Perfect for UI designers and developers',
      'Handles complex grid layouts automatically',
      'Bulk download as individual files or ZIP'
    ],
    beforeImage: '/images/icon-before.webp',
    afterImage: ['/images/icon-after-1.webp', '/images/icon-after-2.webp', '/images/icon-after-3.webp'],
    cta: { text: 'Try Icon Extraction', href: '/extract?mode=icon' },
    icon: Grid3X3
  },
  {
    id: 'portrait',
    title: 'Portrait Background Removal',
    description: 'AI-powered background removal optimized for human subjects',
    features: [
      'Professional results in seconds',
      'Preserves fine details like hair and edges',
      'Custom background replacement options'
    ],
    beforeImage: '/images/portrait-before.webp',
    afterImage: '/images/portrait-after.webp',
    cta: { text: 'Try Portrait Mode', href: '/extract?mode=portrait' },
    icon: User
  },
  {
    id: 'object',
    title: 'Object Segmentation',
    description: 'Extract any object from complex backgrounds with smart AI detection',
    features: [
      'Perfect for e-commerce and product photography',
      'Clean white or transparent backgrounds',
      'Handles reflections and shadows intelligently'
    ],
    beforeImage: '/images/object-before.webp',
    afterImage: '/images/object-after.webp',
    cta: { text: 'Try Object Mode', href: '/extract?mode=object' },
    icon: Package
  }
]

export function ModeShowcase() {
  return (
    <section className="py-24 bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <h2 className="text-3xl sm:text-4xl lg:text-5xl font-bold text-gray-900 mb-6">
            Choose Your Processing Mode
          </h2>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Three powerful AI modes designed for different use cases. 
            From extracting icons to removing backgrounds, we&apos;ve got you covered.
          </p>
        </motion.div>

        <div className="space-y-12">
          {modes.map((mode, index) => (
            <motion.div
              key={mode.id}
              initial={{ opacity: 0, y: 40 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: index * 0.2 }}
              viewport={{ once: true }}
            >
              <Card className="p-8 hover:shadow-2xl transition-shadow duration-300 border-0 shadow-lg">
                <div className="grid lg:grid-cols-2 gap-8 items-center">
                  {/* Content */}
                  <div className="space-y-6">
                    <div className="flex items-center gap-4">
                      <div className="p-3 bg-gradient-to-r from-indigo-500 to-purple-500 rounded-xl">
                        <mode.icon className="h-6 w-6 text-white" />
                      </div>
                      <h3 className="text-2xl lg:text-3xl font-bold text-gray-900">
                        {mode.title}
                      </h3>
                    </div>

                    <p className="text-lg text-gray-600 leading-relaxed">
                      {mode.description}
                    </p>

                    <ul className="space-y-3">
                      {mode.features.map((feature, featureIndex) => (
                        <motion.li
                          key={featureIndex}
                          initial={{ opacity: 0, x: -20 }}
                          whileInView={{ opacity: 1, x: 0 }}
                          transition={{ duration: 0.4, delay: 0.1 * featureIndex }}
                          viewport={{ once: true }}
                          className="flex items-center gap-3"
                        >
                          <div className="w-2 h-2 bg-gradient-to-r from-indigo-500 to-purple-500 rounded-full"></div>
                          <span className="text-gray-700">{feature}</span>
                        </motion.li>
                      ))}
                    </ul>

                    <Button
                      asChild
                      className="bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 text-white px-6 py-3 rounded-xl font-semibold shadow-lg hover:shadow-xl transform hover:-translate-y-0.5 transition-all duration-200"
                    >
                      <Link href={mode.cta.href}>
                        {mode.cta.text}
                        <ArrowRight className="ml-2 h-4 w-4" />
                      </Link>
                    </Button>
                  </div>

                  {/* Before/After Demo */}
                  <div className="relative">
                    <div className="bg-white rounded-2xl p-6 shadow-xl border border-gray-100">
                      <div className="grid grid-cols-2 gap-4">
                        {/* Before */}
                        <div className="space-y-3">
                          <div className="flex items-center justify-between">
                            <span className="text-sm font-semibold text-gray-600">Before</span>
                            <div className="px-2 py-1 bg-gray-100 rounded-full text-xs text-gray-600">
                              Original
                            </div>
                          </div>
                          <motion.div
                            whileHover={{ scale: 1.05 }}
                            transition={{ duration: 0.2 }}
                            className="aspect-square bg-gradient-to-br from-gray-100 to-gray-200 rounded-xl flex items-center justify-center relative overflow-hidden"
                          >
                            {mode.id === 'icon' && (
                              <div className="grid grid-cols-2 gap-1 p-2">
                                <div className="bg-blue-400 rounded w-8 h-8 flex items-center justify-center">📱</div>
                                <div className="bg-green-400 rounded w-8 h-8 flex items-center justify-center">🎮</div>
                                <div className="bg-purple-400 rounded w-8 h-8 flex items-center justify-center">🎯</div>
                                <div className="bg-pink-400 rounded w-8 h-8 flex items-center justify-center">🎨</div>
                              </div>
                            )}
                            {mode.id === 'portrait' && (
                              <div className="relative">
                                <div className="w-16 h-20 bg-gradient-to-br from-amber-200 to-amber-300 rounded-full relative">
                                  <div className="absolute inset-0 bg-gradient-to-br from-gray-300/50 to-gray-400/50 rounded-full"></div>
                                  <div className="absolute top-2 left-1/2 transform -translate-x-1/2 w-4 h-4 bg-amber-600 rounded-full"></div>
                                </div>
                                <div className="absolute inset-0 bg-gradient-to-br from-green-200/30 to-blue-200/30 rounded-xl -z-10"></div>
                              </div>
                            )}
                            {mode.id === 'object' && (
                              <div className="relative">
                                <div className="w-12 h-12 bg-gradient-to-br from-blue-400 to-indigo-500 rounded-lg shadow-lg"></div>
                                <div className="absolute inset-0 bg-gradient-to-br from-gray-300/40 to-brown-200/40 rounded-xl -z-10"></div>
                              </div>
                            )}
                          </motion.div>
                        </div>

                        {/* After */}
                        <div className="space-y-3">
                          <div className="flex items-center justify-between">
                            <span className="text-sm font-semibold text-gray-600">After</span>
                            <div className="px-2 py-1 bg-gradient-to-r from-indigo-100 to-purple-100 text-indigo-700 rounded-full text-xs font-medium">
                              ✨ AI Processed
                            </div>
                          </div>
                          <motion.div
                            whileHover={{ scale: 1.05 }}
                            transition={{ duration: 0.2 }}
                            className="aspect-square bg-white rounded-xl flex items-center justify-center relative overflow-hidden border-2 border-dashed border-indigo-200"
                          >
                            {mode.id === 'icon' && (
                              <div className="flex flex-wrap gap-2 p-2">
                                <div className="bg-blue-400 rounded w-6 h-6 flex items-center justify-center text-xs shadow-sm">📱</div>
                                <div className="bg-green-400 rounded w-6 h-6 flex items-center justify-center text-xs shadow-sm">🎮</div>
                                <div className="bg-purple-400 rounded w-6 h-6 flex items-center justify-center text-xs shadow-sm">🎯</div>
                                <div className="bg-pink-400 rounded w-6 h-6 flex items-center justify-center text-xs shadow-sm">🎨</div>
                              </div>
                            )}
                            {mode.id === 'portrait' && (
                              <div className="w-16 h-20 bg-gradient-to-br from-amber-200 to-amber-300 rounded-full relative shadow-lg">
                                <div className="absolute top-2 left-1/2 transform -translate-x-1/2 w-4 h-4 bg-amber-600 rounded-full"></div>
                              </div>
                            )}
                            {mode.id === 'object' && (
                              <div className="w-12 h-12 bg-gradient-to-br from-blue-400 to-indigo-500 rounded-lg shadow-lg"></div>
                            )}
                          </motion.div>
                        </div>
                      </div>

                      {/* Processing arrow */}
                      <motion.div
                        animate={{
                          x: [0, 4, 0],
                          opacity: [0.7, 1, 0.7]
                        }}
                        transition={{
                          duration: 2,
                          repeat: Infinity,
                          ease: "easeInOut"
                        }}
                        className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 bg-white rounded-full p-2 shadow-lg border border-gray-200"
                      >
                        <ArrowRight className="h-4 w-4 text-indigo-600" />
                      </motion.div>
                    </div>

                    {/* Floating badge */}
                    <motion.div
                      animate={{
                        y: [0, -5, 0],
                        rotate: [0, 2, 0]
                      }}
                      transition={{
                        duration: 3,
                        repeat: Infinity,
                        ease: "easeInOut"
                      }}
                      className="absolute -top-3 -right-3 bg-gradient-to-r from-green-500 to-emerald-500 text-white px-3 py-1 rounded-full text-sm font-semibold shadow-lg"
                    >
                      Free to try
                    </motion.div>
                  </div>
                </div>
              </Card>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  )
}