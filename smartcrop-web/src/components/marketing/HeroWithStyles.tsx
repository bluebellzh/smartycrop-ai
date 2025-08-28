'use client'

import { Button } from "@/components/ui/button"
import { motion, AnimatePresence } from "framer-motion"
import { Wand2 } from "lucide-react"
import { useState, useEffect } from "react"
import Link from "next/link"
import Image from "next/image"

const styleExamples = [
  {
    name: "One-Line Minimal",
    image: "/images/templates/one-line/minimal/preview.webp",
    gradient: "from-purple-600 to-pink-600"
  },
  {
    name: "One-Line Detailed",
    image: "/images/templates/one-line/detailed/preview.webp",
    gradient: "from-amber-500 to-orange-600"
  },
  {
    name: "One-Line Outline",
    image: "/images/templates/one-line/outline/preview.webp",
    gradient: "from-indigo-500 to-blue-600"
  },
  {
    name: "Watercolor Portrait",
    image: "/images/templates/watercolor/portrait/preview.webp",
    gradient: "from-pink-500 to-rose-600"
  },
  {
    name: "Watercolor Soft",
    image: "/images/templates/watercolor/soft/preview.webp",
    gradient: "from-cyan-500 to-blue-600"
  },
  {
    name: "Watercolor Vibrant",
    image: "/images/templates/watercolor/vibrant/preview.webp",
    gradient: "from-green-500 to-emerald-600"
  },
  {
    name: "Oil Painting",
    image: "/images/templates/oil-painting/impressionist/preview.webp",
    gradient: "from-yellow-500 to-orange-600"
  },
  {
    name: "Professional Male",
    image: "/images/templates/professional/male/preview.webp",
    gradient: "from-gray-600 to-slate-700"
  },
  {
    name: "Professional Female",
    image: "/images/templates/professional/female/preview.webp",
    gradient: "from-gray-600 to-slate-700"
  }
]

export function HeroWithStyles() {
  const [currentStyle, setCurrentStyle] = useState(0)
  
  useEffect(() => {
    const interval = setInterval(() => {
      setCurrentStyle((prev) => {
        const next = (prev + 1) % styleExamples.length
        console.log(`Rotating from ${styleExamples[prev].name} (${prev}) to ${styleExamples[next].name} (${next}), total: ${styleExamples.length}`)
        return next
      })
    }, 3000)
    return () => clearInterval(interval)
  }, [])

  return (
    <section className="relative min-h-[90vh] flex items-center justify-center overflow-hidden bg-gradient-to-br from-white via-purple-50/20 to-indigo-50/30">
      {/* Animated background gradient */}
      <div className="absolute inset-0">
        <div className="absolute inset-0 bg-gradient-to-br from-purple-100/20 via-transparent to-blue-100/20 animate-pulse" />
        <div className="absolute top-20 -right-20 w-96 h-96 bg-purple-200/30 rounded-full blur-3xl animate-float" />
        <div className="absolute -bottom-20 -left-20 w-96 h-96 bg-blue-200/30 rounded-full blur-3xl animate-float-delayed" />
      </div>

      <div className="relative z-10 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
        <div className="grid lg:grid-cols-2 gap-12 items-center">
          {/* Left side - Text content */}
          <motion.div
            initial={{ opacity: 0, x: -50 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.8 }}
          >

            {/* Headline */}
            <motion.h1
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.8, delay: 0.2 }}
              className="text-5xl sm:text-6xl font-bold text-gray-900 mb-6 leading-tight"
            >
              Transform Images into{' '}
              <span className="bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent">
                Stunning Art
              </span>
            </motion.h1>

            {/* Subheadline */}
            <motion.p
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.8, delay: 0.3 }}
              className="text-xl text-gray-600 mb-8 leading-relaxed"
            >
              Professional headshots for LinkedIn and real estate agents. Remove backgrounds, extract icons, 
              and transform portraits into one-line art, watercolors, and oil paintings with AI-powered precision.
            </motion.p>

            {/* Features list */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.8, delay: 0.4 }}
              className="space-y-3 mb-8"
            >
              <div className="flex items-center gap-3">
                <div className="w-5 h-5 rounded-full bg-green-500 flex items-center justify-center">
                  <svg className="w-3 h-3 text-white" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                  </svg>
                </div>
                <span className="text-gray-700">Instant background removal with 99% accuracy</span>
              </div>
              <div className="flex items-center gap-3">
                <div className="w-5 h-5 rounded-full bg-green-500 flex items-center justify-center">
                  <svg className="w-3 h-3 text-white" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                  </svg>
                </div>
                <span className="text-gray-700">Professional headshots & artistic styles for LinkedIn, real estate</span>
              </div>
              <div className="flex items-center gap-3">
                <div className="w-5 h-5 rounded-full bg-green-500 flex items-center justify-center">
                  <svg className="w-3 h-3 text-white" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                  </svg>
                </div>
                <span className="text-gray-700">HD downloads and commercial usage rights</span>
              </div>
            </motion.div>

            {/* CTA Button */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.8, delay: 0.5 }}
            >
              <Button
                asChild
                size="lg"
                className="bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 text-white px-8 py-6 text-lg font-semibold rounded-2xl shadow-lg hover:shadow-xl transform hover:-translate-y-0.5 transition-all duration-200"
              >
                <Link href="/templates">
                  Start Creating
                  <Wand2 className="ml-2 h-5 w-5" />
                </Link>
              </Button>
            </motion.div>
          </motion.div>

          {/* Right side - Interactive style showcase */}
          <motion.div
            initial={{ opacity: 0, x: 50 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.8, delay: 0.2 }}
            className="relative"
          >
            <div className="relative w-full aspect-square max-w-lg mx-auto">
              {/* Style selector dots */}
              <div className="absolute -bottom-8 left-1/2 transform -translate-x-1/2 flex gap-2 z-20">
                {styleExamples.map((style, index) => (
                  <button
                    key={index}
                    onClick={() => setCurrentStyle(index)}
                    className={`w-3 h-3 rounded-full transition-all duration-300 ${
                      currentStyle === index 
                        ? 'bg-purple-600 w-8' 
                        : 'bg-gray-300 hover:bg-gray-400'
                    }`}
                    aria-label={`Select ${style.name}`}
                  />
                ))}
              </div>

              {/* Image display with animation */}
              <AnimatePresence mode="wait">
                <motion.div
                  key={currentStyle}
                  initial={{ opacity: 0, scale: 0.9 }}
                  animate={{ opacity: 1, scale: 1 }}
                  exit={{ opacity: 0, scale: 0.9 }}
                  transition={{ duration: 0.5 }}
                  className="relative w-full h-full"
                >
                  <div className={`absolute inset-0 bg-gradient-to-br ${styleExamples[currentStyle].gradient} rounded-3xl opacity-10`} />
                  <div className="relative w-full h-full bg-white rounded-3xl shadow-2xl overflow-hidden border border-gray-100">
                    <div className="absolute top-4 left-4 z-10 bg-white/90 backdrop-blur-sm px-3 py-1.5 rounded-full">
                      <span className="text-sm font-semibold text-gray-700">
                        {styleExamples[currentStyle].name}
                      </span>
                    </div>
                    <div className="w-full h-full bg-gradient-to-br from-gray-50 to-gray-100">
                      {/* Display actual demo images */}
                      <Image 
                        src={styleExamples[currentStyle].image} 
                        alt={`${styleExamples[currentStyle].name} - AI-generated art style example showcasing SmartyCrop's portrait transformation capabilities`}
                        className="w-full h-full object-cover"
                        width={500}
                        height={500}
                        priority
                        quality={90}
                      />
                    </div>
                  </div>
                </motion.div>
              </AnimatePresence>

              {/* Floating elements */}
              <div className="absolute -top-4 -right-4 w-20 h-20 bg-purple-200/50 rounded-full blur-2xl animate-float" />
              <div className="absolute -bottom-4 -left-4 w-20 h-20 bg-blue-200/50 rounded-full blur-2xl animate-float-delayed" />
            </div>
          </motion.div>
        </div>
      </div>

      <style jsx>{`
        @keyframes float {
          0%, 100% { transform: translateY(0px); }
          50% { transform: translateY(-20px); }
        }
        
        @keyframes float-delayed {
          0%, 100% { transform: translateY(0px); }
          50% { transform: translateY(-15px); }
        }
        
        .animate-float {
          animation: float 6s ease-in-out infinite;
        }
        
        .animate-float-delayed {
          animation: float-delayed 6s ease-in-out infinite;
          animation-delay: 2s;
        }
      `}</style>
    </section>
  )
}