'use client'

import { motion } from "framer-motion"
import { Grid3X3, User, Package, ArrowRight } from "lucide-react"
import { Button } from "@/components/ui/button"

const modes = [
  {
    id: 'icon',
    title: 'Icon Extraction',
    description: 'Extract individual icons from grids and sprite sheets with AI precision',
    icon: Grid3X3,
    color: 'from-blue-600 to-indigo-600',
    lightColor: 'from-blue-50 to-indigo-50',
    href: '/extract?mode=icon'
  },
  {
    id: 'portrait',
    title: 'Portrait Background Removal',
    description: 'AI-powered background removal optimized for human subjects',
    icon: User,
    color: 'from-purple-600 to-pink-600',
    lightColor: 'from-purple-50 to-pink-50',
    href: '/extract?mode=portrait'
  },
  {
    id: 'object',
    title: 'Object Segmentation',
    description: 'Extract any object from complex backgrounds with smart AI detection',
    icon: Package,
    color: 'from-green-600 to-emerald-600',
    lightColor: 'from-green-50 to-emerald-50',
    href: '/extract?mode=object'
  }
]

export function ModeShowcaseMinimal() {
  return (
    <section className="py-24 bg-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <h2 className="text-3xl sm:text-4xl lg:text-5xl font-bold text-gray-900 mb-4">
            Three Powerful Modes
          </h2>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto">
            Choose the right tool for your specific needs
          </p>
        </motion.div>

        <div className="grid md:grid-cols-3 gap-8">
          {modes.map((mode, index) => (
            <motion.div
              key={mode.id}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: index * 0.1 }}
              viewport={{ once: true }}
              className="group relative"
            >
              <div className="h-full bg-white rounded-2xl p-8 shadow-sm border border-gray-100 hover:shadow-xl hover:border-gray-200 transition-all duration-300">
                {/* Icon */}
                <div className={`inline-flex p-3 rounded-xl bg-gradient-to-r ${mode.lightColor} mb-6`}>
                  <mode.icon className="h-6 w-6 text-gray-700" />
                </div>

                {/* Content */}
                <h3 className="text-xl font-semibold text-gray-900 mb-3">
                  {mode.title}
                </h3>
                <p className="text-gray-600 mb-6">
                  {mode.description}
                </p>

                {/* CTA */}
                <Button
                  asChild
                  variant="ghost"
                  className="text-gray-700 hover:text-gray-900 p-0 h-auto font-medium group"
                >
                  <a href={mode.href}>
                    Try {mode.title.split(' ')[0]} Mode
                    <ArrowRight className="ml-2 h-4 w-4 transition-transform group-hover:translate-x-1" />
                  </a>
                </Button>

                {/* Hover gradient effect */}
                <div className={`absolute inset-0 rounded-2xl bg-gradient-to-r ${mode.color} opacity-0 group-hover:opacity-5 transition-opacity duration-300`} />
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  )
}