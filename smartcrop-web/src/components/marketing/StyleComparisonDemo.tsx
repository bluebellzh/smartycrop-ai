'use client'

import { useState, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { ChevronLeft, ChevronRight, Sparkles } from 'lucide-react'
import { Button } from '@/components/ui/button'
import Link from 'next/link'
import Image from 'next/image'

const comparisons = [
  {
    id: 1,
    title: "Portrait Background Removal",
    before: "/images/portrait-before.webp",
    after: "/images/portrait-after.webp",
    style: "background-removal",
    gradient: "from-purple-600 to-pink-600"
  },
  {
    id: 2,
    title: "Object Extraction",
    before: "/images/object-before.webp",
    after: "/images/object-after.webp",
    style: "object",
    gradient: "from-cyan-500 to-blue-600"
  },
  {
    id: 3,
    title: "Portrait to One-Line Art",
    before: "/images/before-after/one-line-before.webp",
    after: "/images/before-after/one-line-after.webp",
    style: "one-line",
    gradient: "from-amber-500 to-orange-600"
  },
  {
    id: 4,
    title: "Portrait to Watercolor",
    before: "/images/before-after/watercolor-before.webp",
    after: "/images/style-samples/watercolor-sample.webp",
    style: "watercolor",
    gradient: "from-cyan-500 to-blue-600"
  },
  {
    id: 5,
    title: "Watercolor Portrait Style",
    before: "/images/before-after/watercolor-portrait-before.webp",
    after: "/images/templates/watercolor/portrait/preview.webp",
    style: "watercolor",
    gradient: "from-pink-500 to-rose-600"
  }
]

export function StyleComparisonDemo() {
  const [currentComparison, setCurrentComparison] = useState(0)
  const [sliderPosition, setSliderPosition] = useState(50)
  const [isDragging, setIsDragging] = useState(false)
  const containerRef = useRef<HTMLDivElement>(null)

  const comparison = comparisons[currentComparison]

  const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
    if (!isDragging || !containerRef.current) return
    
    const rect = containerRef.current.getBoundingClientRect()
    const x = e.clientX - rect.left
    const percentage = (x / rect.width) * 100
    setSliderPosition(Math.max(0, Math.min(100, percentage)))
  }

  const handleTouchMove = (e: React.TouchEvent<HTMLDivElement>) => {
    if (!isDragging || !containerRef.current) return
    
    const rect = containerRef.current.getBoundingClientRect()
    const x = e.touches[0].clientX - rect.left
    const percentage = (x / rect.width) * 100
    setSliderPosition(Math.max(0, Math.min(100, percentage)))
  }

  const nextComparison = () => {
    setCurrentComparison((prev) => (prev + 1) % comparisons.length)
    setSliderPosition(50)
  }

  const prevComparison = () => {
    setCurrentComparison((prev) => (prev - 1 + comparisons.length) % comparisons.length)
    setSliderPosition(50)
  }

  return (
    <section className="py-24 bg-gradient-to-b from-white to-gray-50">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          className="text-center mb-12"
        >
          <div className="inline-flex items-center gap-2 bg-gradient-to-r from-purple-100 to-pink-100 px-4 py-2 rounded-full mb-4">
            <Sparkles className="w-4 h-4 text-purple-600" />
            <span className="text-sm font-semibold text-purple-700">Before & After</span>
          </div>
          <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
            See the Transformation
          </h2>
          <p className="text-lg text-gray-600 max-w-2xl mx-auto">
            Drag the slider to compare original photos with their AI-generated artistic versions
          </p>
        </motion.div>

        <div className="relative max-w-4xl mx-auto">
          {/* Navigation Buttons */}
          <button
            onClick={prevComparison}
            className="absolute left-0 top-1/2 -translate-y-1/2 -translate-x-12 z-20 bg-white rounded-full p-2 shadow-lg hover:shadow-xl transition-shadow"
            aria-label="Previous comparison"
          >
            <ChevronLeft className="w-5 h-5 text-gray-700" />
          </button>
          <button
            onClick={nextComparison}
            className="absolute right-0 top-1/2 -translate-y-1/2 translate-x-12 z-20 bg-white rounded-full p-2 shadow-lg hover:shadow-xl transition-shadow"
            aria-label="Next comparison"
          >
            <ChevronRight className="w-5 h-5 text-gray-700" />
          </button>

          {/* Comparison Container */}
          <AnimatePresence mode="wait">
            <motion.div
              key={currentComparison}
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.95 }}
              transition={{ duration: 0.3 }}
              className="relative"
            >
              {/* Title */}
              <div className="text-center mb-6">
                <h3 className="text-xl font-semibold text-gray-900">{comparison.title}</h3>
              </div>

              {/* Comparison Slider */}
              <div
                ref={containerRef}
                className="relative aspect-[4/3] bg-gray-100 rounded-2xl overflow-hidden cursor-ew-resize select-none"
                onMouseMove={handleMouseMove}
                onMouseDown={() => setIsDragging(true)}
                onMouseUp={() => setIsDragging(false)}
                onMouseLeave={() => setIsDragging(false)}
                onTouchMove={handleTouchMove}
                onTouchStart={() => setIsDragging(true)}
                onTouchEnd={() => setIsDragging(false)}
              >
                {/* After Image (Background) */}
                <div className="absolute inset-0 bg-white">
                  <Image 
                    src={comparison.after}
                    alt={`${comparison.title} - After transformation using SmartyCrop AI. Result shows enhanced artistic style with professional quality.`}
                    className="w-full h-full object-contain"
                    fill
                    sizes="(max-width: 768px) 100vw, (max-width: 1200px) 50vw, 800px"
                    quality={85}
                  />
                  <div className="absolute bottom-4 right-4 bg-black/70 text-white px-3 py-1.5 rounded-lg text-sm font-semibold z-10">
                    After
                  </div>
                </div>

                {/* Before Image (Overlay) */}
                <div 
                  className="absolute inset-0 overflow-hidden bg-white"
                  style={{ width: `${sliderPosition}%` }}
                >
                  <div className="relative h-full" style={{ width: `${containerRef.current?.offsetWidth || 0}px` }}>
                    <Image 
                      src={comparison.before}
                      alt={`${comparison.title} - Original image before SmartyCrop AI transformation. Shows untouched photograph ready for artistic enhancement.`}
                      className="w-full h-full object-contain"
                      fill
                      sizes="(max-width: 768px) 100vw, (max-width: 1200px) 50vw, 800px"
                      quality={85}
                    />
                    <div className="absolute bottom-4 left-4 bg-white/90 text-gray-900 px-3 py-1.5 rounded-lg text-sm font-semibold z-10">
                      Before
                    </div>
                  </div>
                </div>

                {/* Slider Line */}
                <div 
                  className="absolute top-0 bottom-0 w-1 bg-white shadow-lg"
                  style={{ left: `${sliderPosition}%`, transform: 'translateX(-50%)' }}
                >
                  <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-10 h-10 bg-white rounded-full shadow-lg flex items-center justify-center">
                    <svg className="w-5 h-5 text-gray-600" viewBox="0 0 20 20" fill="currentColor">
                      <path fillRule="evenodd" d="M3 10a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1z" clipRule="evenodd" />
                      <path fillRule="evenodd" d="M7.707 6.293a1 1 0 010 1.414L5.414 10l2.293 2.293a1 1 0 11-1.414 1.414l-3-3a1 1 0 010-1.414l3-3a1 1 0 011.414 0z" clipRule="evenodd" />
                      <path fillRule="evenodd" d="M12.293 6.293a1 1 0 011.414 0l3 3a1 1 0 010 1.414l-3 3a1 1 0 01-1.414-1.414L14.586 10l-2.293-2.293a1 1 0 010-1.414z" clipRule="evenodd" />
                    </svg>
                  </div>
                </div>
              </div>

              {/* Dots Indicator */}
              <div className="flex justify-center gap-2 mt-6">
                {comparisons.map((_, index) => (
                  <button
                    key={index}
                    onClick={() => {
                      setCurrentComparison(index)
                      setSliderPosition(50)
                    }}
                    className={`w-2 h-2 rounded-full transition-all ${
                      currentComparison === index 
                        ? 'bg-purple-600 w-6' 
                        : 'bg-gray-300'
                    }`}
                    aria-label={`Go to comparison ${index + 1}`}
                  />
                ))}
              </div>
            </motion.div>
          </AnimatePresence>

          {/* CTA */}
          <div className="text-center mt-8">
            {(comparison.style === 'one-line' || comparison.style === 'watercolor' || comparison.style === 'oil-painting') ? (
              <Button
                asChild
                size="lg"
                className="bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 text-white px-8 py-3 rounded-xl shadow-lg hover:shadow-xl transform hover:-translate-y-0.5 transition-all duration-200"
              >
                <Link href={`/styles/${comparison.style}/create`}>
                  <Sparkles className="w-5 h-5 mr-2" />
                  Try This Style
                </Link>
              </Button>
            ) : (
              <Button
                asChild
                size="lg"
                className="bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 text-white px-8 py-3 rounded-xl shadow-lg hover:shadow-xl transform hover:-translate-y-0.5 transition-all duration-200"
              >
                <Link href="/extract">
                  <Sparkles className="w-5 h-5 mr-2" />
                  Try Now
                </Link>
              </Button>
            )}</div>
        </div>
      </div>
    </section>
  )
}