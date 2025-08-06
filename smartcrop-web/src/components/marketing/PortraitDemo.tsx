'use client'

import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import Link from 'next/link'
import { User, Download, ChevronLeft, ChevronRight } from 'lucide-react'
import { Button } from '@/components/ui/button'
import Image from 'next/image'
import { SmartyCropLogo } from '@/components/shared/SmartyCropLogo'

interface DemoImage {
  id: string
  title: string
  before: string
  after: string
  description: string
}

const demoImages: DemoImage[] = [
  {
    id: 'professional',
    title: 'Professional Headshot',
    before: '/images/portrait-before.png?v=2',  // Version number to bypass cache
    after: '/images/portrait-after.png?v=2',    // Version number to bypass cache
    description: 'Perfect for LinkedIn profiles and corporate photos'
  }
]

export function PortraitDemo() {
  const [currentImageIndex, setCurrentImageIndex] = useState(0)
  const [isComparing, setIsComparing] = useState(false)
  const [sliderPosition, setSliderPosition] = useState(50)

  const currentImage = demoImages[currentImageIndex]

  const handleSliderChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setSliderPosition(Number(e.target.value))
  }

  return (
    <section className="py-24 bg-gradient-to-br from-purple-50 via-white to-indigo-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          className="text-center mb-16"
        >
          <div className="inline-flex items-center gap-2 bg-gradient-to-r from-purple-100 to-indigo-100 px-4 py-2 rounded-full mb-6">
            <SmartyCropLogo size={16} className="text-purple-600" />
            <span className="text-sm font-semibold text-purple-800">AI-Powered Technology</span>
          </div>
          
          <h2 className="text-4xl sm:text-5xl font-bold text-gray-900 mb-6">
            Portrait Background Removal
          </h2>
          
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Professional-grade background removal that preserves every detail. 
            Perfect for headshots, profile pictures, and creative projects.
          </p>
        </motion.div>

        {/* Main Demo Area */}
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.8, delay: 0.2 }}
          className="relative max-w-5xl mx-auto"
        >
          {/* Glass Card Container */}
          <div className="relative bg-white/90 backdrop-blur-xl rounded-3xl shadow-2xl border border-white/50 overflow-hidden">
            {/* Header */}
            <div className="bg-gradient-to-r from-purple-600 to-indigo-600 p-6">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="p-2 bg-white/20 rounded-lg backdrop-blur">
                    <User className="w-5 h-5 text-white" />
                  </div>
                  <div className="text-white">
                    <h3 className="font-semibold text-lg">{currentImage.title}</h3>
                    <p className="text-white/80 text-sm">{currentImage.description}</p>
                  </div>
                </div>
                
                <div className="flex items-center gap-2">
                  <Button
                    variant={!isComparing ? "secondary" : "ghost"}
                    size="sm"
                    onClick={() => setIsComparing(false)}
                    className={!isComparing ? "bg-white text-purple-600" : "bg-white/20 text-white"}
                  >
                    Side by Side
                  </Button>
                  <Button
                    variant={isComparing ? "secondary" : "ghost"}
                    size="sm"
                    onClick={() => setIsComparing(true)}
                    className={isComparing ? "bg-white text-purple-600" : "bg-white/20 text-white"}
                  >
                    Compare
                  </Button>
                </div>
              </div>
            </div>

            {/* Image Display Area */}
            <div className="p-8">
              <AnimatePresence mode="wait">
                {!isComparing ? (
                  /* Side by Side View */
                  <motion.div
                    key="side-by-side"
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    transition={{ duration: 0.3 }}
                    className="grid md:grid-cols-2 gap-8"
                  >
                    {/* Before */}
                    <div className="space-y-4">
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-semibold text-gray-600">Original</span>
                        <div className="px-3 py-1 bg-gray-100 rounded-full text-xs text-gray-600">
                          With Background
                        </div>
                      </div>
                      <motion.div
                        whileHover={{ scale: 1.02 }}
                        transition={{ duration: 0.2 }}
                        className="relative aspect-[3/4] bg-gray-100 rounded-2xl overflow-hidden shadow-lg"
                      >
                        <Image
                          src={currentImage.before}
                          alt="Original portrait"
                          fill
                          className="object-cover"
                        />
                      </motion.div>
                    </div>

                    {/* After */}
                    <div className="space-y-4">
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-semibold text-gray-600">Processed</span>
                        <div className="px-3 py-1 bg-gradient-to-r from-purple-100 to-indigo-100 text-purple-700 rounded-full text-xs font-medium">
                          ✨ Background Removed
                        </div>
                      </div>
                      <motion.div
                        whileHover={{ scale: 1.02 }}
                        transition={{ duration: 0.2 }}
                        className="relative aspect-[3/4] bg-gradient-to-br from-gray-50 to-gray-100 rounded-2xl overflow-hidden shadow-lg"
                        style={{
                          backgroundImage: `url("data:image/svg+xml,%3Csvg width='20' height='20' viewBox='0 0 20 20' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='%239ca3af' fill-opacity='0.1'%3E%3Cpath d='M0 0h10v10H0zM10 10h10v10H10z'/%3E%3C/g%3E%3C/svg%3E")`
                        }}
                      >
                        <Image
                          src={currentImage.after}
                          alt="Processed portrait"
                          fill
                          className="object-contain"
                        />
                      </motion.div>
                    </div>
                  </motion.div>
                ) : (
                  /* Comparison Slider View */
                  <motion.div
                    key="comparison"
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    transition={{ duration: 0.3 }}
                    className="relative"
                  >
                    <div className="relative aspect-[3/4] max-w-md mx-auto rounded-2xl overflow-hidden shadow-2xl">
                      {/* Before Image (Full) */}
                      <div className="absolute inset-0">
                        <Image
                          src={currentImage.before}
                          alt="Original portrait"
                          fill
                          className="object-cover"
                        />
                      </div>

                      {/* After Image (Clipped) */}
                      <div 
                        className="absolute inset-0"
                        style={{ clipPath: `inset(0 ${100 - sliderPosition}% 0 0)` }}
                      >
                        <div className="relative w-full h-full bg-gradient-to-br from-gray-50 to-gray-100"
                          style={{
                            backgroundImage: `url("data:image/svg+xml,%3Csvg width='20' height='20' viewBox='0 0 20 20' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='%239ca3af' fill-opacity='0.1'%3E%3Cpath d='M0 0h10v10H0zM10 10h10v10H10z'/%3E%3C/g%3E%3C/svg%3E")`
                          }}
                        >
                          <Image
                            src={currentImage.after}
                            alt="Processed portrait"
                            fill
                            className="object-contain"
                          />
                        </div>
                      </div>

                      {/* Slider Line */}
                      <div 
                        className="absolute top-0 bottom-0 w-1 bg-white shadow-lg"
                        style={{ left: `${sliderPosition}%` }}
                      >
                        <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 w-10 h-10 bg-white rounded-full shadow-lg flex items-center justify-center">
                          <ChevronLeft className="w-3 h-3 text-gray-600 absolute -left-0.5" />
                          <ChevronRight className="w-3 h-3 text-gray-600 absolute -right-0.5" />
                        </div>
                      </div>
                    </div>

                    {/* Slider Control */}
                    <div className="mt-6 px-4">
                      <input
                        type="range"
                        min="0"
                        max="100"
                        value={sliderPosition}
                        onChange={handleSliderChange}
                        className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer slider"
                      />
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>

            {/* Feature Tags */}
            <div className="px-8 pb-8">
              <div className="flex flex-wrap gap-2 justify-center">
                {[
                  'Preserves Hair Details',
                  'Clean Edges',
                  'Instant Processing',
                  'High Resolution',
                  'No Quality Loss'
                ].map((feature) => (
                  <motion.div
                    key={feature}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.3 }}
                    className="px-3 py-1 bg-gradient-to-r from-purple-50 to-indigo-50 rounded-full text-xs font-medium text-purple-700 border border-purple-200"
                  >
                    {feature}
                  </motion.div>
                ))}
              </div>
            </div>
          </div>

          {/* Floating Elements */}
          <motion.div
            animate={{
              y: [0, -10, 0],
              rotate: [0, 5, 0]
            }}
            transition={{
              duration: 4,
              repeat: Infinity,
              ease: "easeInOut"
            }}
            className="absolute -top-6 -right-6 bg-gradient-to-r from-green-500 to-emerald-500 text-white px-4 py-2 rounded-full text-sm font-bold shadow-xl"
          >
            Free Trial Available
          </motion.div>

          <motion.div
            animate={{
              y: [0, 10, 0],
              rotate: [0, -5, 0]
            }}
            transition={{
              duration: 4,
              repeat: Infinity,
              ease: "easeInOut",
              delay: 2
            }}
            className="absolute -bottom-6 -left-6 bg-gradient-to-r from-purple-500 to-pink-500 text-white px-4 py-2 rounded-full text-sm font-bold shadow-xl"
          >
            No Credit Card Required
          </motion.div>
        </motion.div>

        {/* CTA Section */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="text-center mt-12"
        >
          <Button
            size="lg"
            className="bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-700 hover:to-indigo-700 text-white px-8 py-6 rounded-2xl font-semibold shadow-xl hover:shadow-2xl transform hover:-translate-y-1 transition-all duration-200"
            asChild
          >
            <Link href="/extract?mode=portrait">
              Try Portrait Mode Now
              <SmartyCropLogo size={20} className="ml-2" />
            </Link>
          </Button>
          
          <p className="mt-4 text-sm text-gray-600">
            No signup required • Process up to 5 images free
          </p>
        </motion.div>
      </div>

      <style jsx>{`
        .slider::-webkit-slider-thumb {
          appearance: none;
          width: 20px;
          height: 20px;
          background: linear-gradient(to right, #9333ea, #6366f1);
          cursor: pointer;
          border-radius: 50%;
          box-shadow: 0 2px 6px rgba(0, 0, 0, 0.2);
        }
        .slider::-moz-range-thumb {
          width: 20px;
          height: 20px;
          background: linear-gradient(to right, #9333ea, #6366f1);
          cursor: pointer;
          border-radius: 50%;
          border: none;
          box-shadow: 0 2px 6px rgba(0, 0, 0, 0.2);
        }
      `}</style>
    </section>
  )
}