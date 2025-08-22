'use client'

import { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { ChevronLeft, ChevronRight, Sparkles } from 'lucide-react'
import { apiClient, type Style } from '@/lib/api'

export function InteractiveStylePreview() {
  const [styles, setStyles] = useState<Style[]>([])
  const [selectedStyle, setSelectedStyle] = useState(0)
  const [selectedTemplate, setSelectedTemplate] = useState(0)
  const [loading, setLoading] = useState(true)
  const [isHovered, setIsHovered] = useState(false)

  useEffect(() => {
    async function loadStyles() {
      try {
        const data = await apiClient.getAvailableStyles()
        setStyles(data.styles)
      } catch (error) {
        console.error('Failed to fetch styles:', error)
      } finally {
        setLoading(false)
      }
    }
    loadStyles()
  }, [])

  const currentStyle = styles[selectedStyle]
  const currentTemplate = currentStyle?.templates?.[selectedTemplate]

  const nextStyle = () => {
    setSelectedStyle((prev) => (prev + 1) % styles.length)
    setSelectedTemplate(0)
  }

  const prevStyle = () => {
    setSelectedStyle((prev) => (prev - 1 + styles.length) % styles.length)
    setSelectedTemplate(0)
  }

  const selectTemplate = (index: number) => {
    setSelectedTemplate(index)
  }

  if (loading || styles.length === 0) {
    return (
      <section className="py-16 bg-gradient-to-b from-white to-gray-50">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="bg-white rounded-3xl shadow-xl p-8 animate-pulse">
            <div className="h-96 bg-gray-200 rounded-2xl"></div>
          </div>
        </div>
      </section>
    )
  }

  return (
    <section className="py-16 bg-gradient-to-b from-white to-gray-50">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          className="text-center mb-12"
        >
          <div className="inline-flex items-center gap-2 bg-gradient-to-r from-purple-100 to-pink-100 px-4 py-2 rounded-full mb-4">
            <Sparkles className="w-4 h-4 text-purple-600" />
            <span className="text-sm font-semibold text-purple-700">Interactive Preview</span>
          </div>
          <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
            Try Different Art Styles
          </h2>
          <p className="text-lg text-gray-600 max-w-2xl mx-auto">
            Click through our various artistic styles and templates to find the perfect look for your images
          </p>
        </motion.div>

        <div className="bg-white rounded-3xl shadow-xl overflow-hidden">
          <div className="grid lg:grid-cols-2">
            {/* Left side - Preview */}
            <div 
              className="relative bg-gradient-to-br from-gray-50 to-gray-100 p-8 lg:p-12"
              onMouseEnter={() => setIsHovered(true)}
              onMouseLeave={() => setIsHovered(false)}
            >
              <AnimatePresence mode="wait">
                <motion.div
                  key={`${selectedStyle}-${selectedTemplate}`}
                  initial={{ opacity: 0, scale: 0.95 }}
                  animate={{ opacity: 1, scale: 1 }}
                  exit={{ opacity: 0, scale: 0.95 }}
                  transition={{ duration: 0.3 }}
                  className="relative aspect-square max-w-md mx-auto"
                >
                  <div 
                    className="absolute inset-0 rounded-2xl opacity-20"
                    style={{ background: currentStyle?.gradient }}
                  />
                  <div className="relative h-full w-full bg-white rounded-2xl shadow-lg overflow-hidden">
                    {currentTemplate?.preview_image_url ? (
                      <img
                        src={`${process.env.NEXT_PUBLIC_API_URL}${currentTemplate.preview_image_url}`}
                        alt={`${currentStyle?.name} - ${currentTemplate.name}`}
                        className="w-full h-full object-cover"
                      />
                    ) : (
                      <div className="flex items-center justify-center h-full">
                        <span className="text-8xl">{currentStyle?.icon}</span>
                      </div>
                    )}
                    
                    {/* Hover overlay */}
                    <AnimatePresence>
                      {isHovered && (
                        <motion.div
                          initial={{ opacity: 0 }}
                          animate={{ opacity: 1 }}
                          exit={{ opacity: 0 }}
                          className="absolute inset-0 bg-gradient-to-t from-black/50 to-transparent flex items-end p-6"
                        >
                          <div className="text-white">
                            <p className="text-sm opacity-90 mb-1">Style</p>
                            <p className="text-xl font-bold">{currentStyle?.name}</p>
                            <p className="text-sm mt-1 opacity-90">{currentTemplate?.name} Template</p>
                          </div>
                        </motion.div>
                      )}
                    </AnimatePresence>
                  </div>
                </motion.div>
              </AnimatePresence>

              {/* Navigation arrows */}
              <button
                onClick={prevStyle}
                className="absolute left-2 lg:left-4 top-1/2 -translate-y-1/2 bg-white/90 backdrop-blur-sm rounded-full p-2 shadow-lg hover:bg-white transition-colors"
                aria-label="Previous style"
              >
                <ChevronLeft className="w-5 h-5 text-gray-700" />
              </button>
              <button
                onClick={nextStyle}
                className="absolute right-2 lg:right-4 top-1/2 -translate-y-1/2 bg-white/90 backdrop-blur-sm rounded-full p-2 shadow-lg hover:bg-white transition-colors"
                aria-label="Next style"
              >
                <ChevronRight className="w-5 h-5 text-gray-700" />
              </button>
            </div>

            {/* Right side - Controls */}
            <div className="p-8 lg:p-12">
              <div className="space-y-6">
                {/* Style selector */}
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">Select Art Style</h3>
                  <div className="grid grid-cols-1 gap-3">
                    {styles.map((style, index) => (
                      <button
                        key={style.id}
                        onClick={() => {
                          setSelectedStyle(index)
                          setSelectedTemplate(0)
                        }}
                        className={`text-left p-4 rounded-xl border-2 transition-all ${
                          selectedStyle === index
                            ? 'border-purple-500 bg-purple-50'
                            : 'border-gray-200 hover:border-gray-300 bg-white'
                        }`}
                      >
                        <div className="flex items-center gap-3">
                          <span className="text-2xl">{style.icon}</span>
                          <div className="flex-1">
                            <p className="font-semibold text-gray-900">{style.name}</p>
                            <p className="text-sm text-gray-600">{style.description}</p>
                          </div>
                          {selectedStyle === index && (
                            <div className="w-2 h-2 bg-purple-500 rounded-full animate-pulse" />
                          )}
                        </div>
                      </button>
                    ))}
                  </div>
                </div>

                {/* Template selector */}
                {currentStyle && (currentStyle.templates?.length || 0) > 1 && (
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900 mb-4">Choose Template</h3>
                    <div className="flex flex-wrap gap-2">
                      {currentStyle.templates?.map((template, index) => (
                        <button
                          key={template.id}
                          onClick={() => selectTemplate(index)}
                          className={`px-4 py-2 rounded-lg transition-all ${
                            selectedTemplate === index
                              ? 'bg-gradient-to-r from-purple-600 to-pink-600 text-white shadow-md'
                              : 'bg-gray-100 hover:bg-gray-200 text-gray-700'
                          }`}
                        >
                          {template.name}
                        </button>
                      ))}
                    </div>
                  </div>
                )}

                {/* CTA */}
                <div className="pt-4">
                  <a
                    href={`/styles/${currentStyle?.code}/create`}
                    className="inline-flex items-center justify-center w-full px-6 py-3 text-base font-semibold text-white bg-gradient-to-r from-purple-600 to-pink-600 rounded-xl hover:from-purple-700 hover:to-pink-700 transform hover:-translate-y-0.5 transition-all duration-200 shadow-lg hover:shadow-xl"
                  >
                    Try This Style
                    <svg className="ml-2 w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7l5 5m0 0l-5 5m5-5H6" />
                    </svg>
                  </a>
                  <p className="text-center text-sm text-gray-500 mt-3">
                    {currentStyle?.generation_cost} points per generation
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}