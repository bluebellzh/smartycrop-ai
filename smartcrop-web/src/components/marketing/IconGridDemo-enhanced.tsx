'use client'

import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Grid3X3, Download, ArrowRight, Zap, Package, ChevronLeft, ChevronRight } from 'lucide-react'
import { SmartyCropLogo } from '@/components/shared/SmartyCropLogo'
import { Button } from '@/components/ui/button'
import Image from 'next/image'
import Link from 'next/link'

interface DemoSet {
  id: string
  name: string
  gridImage: string
  extractedPath: string
  gridSize: { rows: number; cols: number }
  description: string
}

// Define your demo sets here
const demoSets: DemoSet[] = [
  {
    id: 'emoji-modern',
    name: 'Modern Emoji Set',
    gridImage: '/images/demo-grids/emoji-grid-1.webp', // Your beautiful emoji grid
    extractedPath: '/images/extracted/emoji-grid-1/',
    gridSize: { rows: 3, cols: 3 },
    description: 'Beautiful 3D-style emoji expressions'
  },
  {
    id: 'ui-icons',
    name: 'UI Icon Pack',
    gridImage: '/images/demo-grids/ui-icons-grid.webp',
    extractedPath: '/images/extracted/ui-icons-grid/',
    gridSize: { rows: 4, cols: 4 },
    description: 'Modern interface icons for apps and websites'
  }
]

export function IconGridDemoEnhanced() {
  const [currentSetIndex, setCurrentSetIndex] = useState(0)
  const [isExtracting, setIsExtracting] = useState(false)
  const [showExtracted, setShowExtracted] = useState(false)
  const [hoveredIcon, setHoveredIcon] = useState<string | null>(null)

  const currentSet = demoSets[currentSetIndex]
  const totalIcons = currentSet.gridSize.rows * currentSet.gridSize.cols

  // Generate extracted icon paths dynamically
  const extractedIcons = Array.from({ length: totalIcons }, (_, i) => ({
    id: `${i + 1}`,
    src: `${currentSet.extractedPath}icon_${Math.floor(i / currentSet.gridSize.cols) + 1}_${(i % currentSet.gridSize.cols) + 1}.png`,
    delay: i * 0.1
  }))

  const handleExtractDemo = () => {
    setIsExtracting(true)
    setShowExtracted(false)
    
    setTimeout(() => {
      setIsExtracting(false)
      setShowExtracted(true)
    }, 1500)
  }

  const switchDemoSet = (direction: 'prev' | 'next') => {
    setShowExtracted(false)
    setCurrentSetIndex(prev => {
      if (direction === 'next') {
        return (prev + 1) % demoSets.length
      } else {
        return prev === 0 ? demoSets.length - 1 : prev - 1
      }
    })
  }

  return (
    <section className="py-24 bg-gradient-to-br from-blue-50 via-white to-purple-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          className="text-center mb-16"
        >
          <div className="inline-flex items-center gap-2 bg-gradient-to-r from-blue-100 to-purple-100 px-4 py-2 rounded-full mb-6">
            <Grid3X3 className="w-4 h-4 text-blue-600" />
            <span className="text-sm font-semibold text-blue-800">Smart Grid Detection</span>
          </div>
          
          <h2 className="text-4xl sm:text-5xl font-bold text-gray-900 mb-6">
            Icon Grid Extraction
          </h2>
          
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Extract individual icons from grids and sprite sheets automatically. 
            Perfect for UI designers and developers working with icon sets.
          </p>
        </motion.div>

        {/* Demo Description with Navigation */}
        <div className="max-w-6xl mx-auto mb-8">
          <div className="flex items-center justify-between">
            {/* Previous Button */}
            <Button
              variant="outline"
              size="sm"
              onClick={() => switchDemoSet('prev')}
              disabled={demoSets.length <= 1}
              className="p-2"
            >
              <ChevronLeft className="w-5 h-5" />
            </Button>

            {/* Demo Info */}
            <div className="text-center flex-1">
              <h3 className="font-semibold text-lg">{currentSet.name}</h3>
              <p className="text-sm text-gray-600">{currentSet.description}</p>
              <div className="flex justify-center gap-2 mt-2">
                {demoSets.map((_, index) => (
                  <button
                    key={index}
                    onClick={() => {
                      setShowExtracted(false)
                      setCurrentSetIndex(index)
                    }}
                    className={`w-2 h-2 rounded-full transition-all ${
                      index === currentSetIndex 
                        ? 'bg-blue-600 w-6' 
                        : 'bg-gray-300 hover:bg-gray-400'
                    }`}
                    aria-label={`Go to demo ${index + 1}`}
                  />
                ))}
              </div>
            </div>

            {/* Next Button */}
            <Button
              variant="outline"
              size="sm"
              onClick={() => switchDemoSet('next')}
              disabled={demoSets.length <= 1}
              className="p-2"
            >
              <ChevronRight className="w-5 h-5" />
            </Button>
          </div>
        </div>

        {/* Main Demo Container */}
        <div className="max-w-6xl mx-auto">
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.8, delay: 0.2 }}
            className="bg-white/90 backdrop-blur-xl rounded-3xl shadow-2xl border border-white/50 overflow-hidden"
          >
            {/* Header */}
            <div className="bg-gradient-to-r from-blue-600 to-purple-600 p-6">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="p-2 bg-white/20 rounded-lg backdrop-blur">
                    <Grid3X3 className="w-5 h-5 text-white" />
                  </div>
                  <div className="text-white">
                    <h3 className="font-semibold text-lg">Icon Grid Processor</h3>
                    <p className="text-white/80 text-sm">AI-powered grid detection & extraction</p>
                  </div>
                </div>
                
                <Button
                  onClick={handleExtractDemo}
                  disabled={isExtracting}
                  className="bg-white text-blue-600 hover:bg-white/90 font-semibold"
                >
                  {isExtracting ? (
                    <>
                      <motion.div
                        animate={{ rotate: 360 }}
                        transition={{ duration: 1, repeat: Infinity, ease: "linear" }}
                      >
                        <Zap className="w-4 h-4 mr-2" />
                      </motion.div>
                      Extracting...
                    </>
                  ) : (
                    <>
                      <SmartyCropLogo size={16} className="mr-2" />
                      Extract Icons
                    </>
                  )}
                </Button>
              </div>
            </div>

            {/* Content Area */}
            <div className="p-8">
              <div className="grid lg:grid-cols-2 gap-8">
                {/* Original Grid */}
                <div>
                  <div className="flex items-center justify-between mb-4">
                    <span className="text-sm font-semibold text-gray-600">Original Icon Grid</span>
                    <div className="px-3 py-1 bg-gray-100 rounded-full text-xs text-gray-600">
                      {currentSet.gridSize.rows}x{currentSet.gridSize.cols} Grid Detected
                    </div>
                  </div>
                  
                  <motion.div
                    key={currentSet.id}
                    animate={isExtracting ? { scale: [1, 1.02, 1] } : {}}
                    transition={{ duration: 0.5, repeat: isExtracting ? Infinity : 0 }}
                    className="relative aspect-square bg-gray-50 rounded-2xl overflow-hidden shadow-lg"
                  >
                    <Image
                      src={currentSet.gridImage}
                      alt="Icon grid"
                      fill
                      className="object-contain p-4"
                    />
                    
                    {/* Grid Overlay Animation */}
                    <AnimatePresence>
                      {isExtracting && (
                        <motion.div
                          initial={{ opacity: 0 }}
                          animate={{ opacity: 1 }}
                          exit={{ opacity: 0 }}
                          className="absolute inset-0 pointer-events-none"
                        >
                          {/* Dynamic Grid Lines */}
                          <svg className="absolute inset-0 w-full h-full p-4" viewBox="0 0 100 100">
                            {/* Horizontal lines */}
                            {Array.from({ length: currentSet.gridSize.rows - 1 }, (_, i) => (
                              <motion.line
                                key={`h-${i}`}
                                x1="0" 
                                y1={`${((i + 1) / currentSet.gridSize.rows) * 100}`} 
                                x2="100" 
                                y2={`${((i + 1) / currentSet.gridSize.rows) * 100}`}
                                stroke="url(#gradient)" 
                                strokeWidth="0.5"
                                initial={{ pathLength: 0 }}
                                animate={{ pathLength: 1 }}
                                transition={{ duration: 0.5, delay: i * 0.1 }}
                              />
                            ))}
                            {/* Vertical lines */}
                            {Array.from({ length: currentSet.gridSize.cols - 1 }, (_, i) => (
                              <motion.line
                                key={`v-${i}`}
                                x1={`${((i + 1) / currentSet.gridSize.cols) * 100}`}
                                y1="0" 
                                x2={`${((i + 1) / currentSet.gridSize.cols) * 100}`}
                                y2="100"
                                stroke="url(#gradient)" 
                                strokeWidth="0.5"
                                initial={{ pathLength: 0 }}
                                animate={{ pathLength: 1 }}
                                transition={{ duration: 0.5, delay: (currentSet.gridSize.rows + i) * 0.1 }}
                              />
                            ))}
                            <defs>
                              <linearGradient id="gradient" x1="0%" y1="0%" x2="100%" y2="100%">
                                <stop offset="0%" stopColor="#3B82F6" />
                                <stop offset="100%" stopColor="#8B5CF6" />
                              </linearGradient>
                            </defs>
                          </svg>
                          
                          {/* Scanning Effect */}
                          <motion.div
                            className="absolute inset-x-4 h-1 bg-gradient-to-r from-transparent via-blue-400 to-transparent"
                            initial={{ top: '16px' }}
                            animate={{ top: 'calc(100% - 16px)' }}
                            transition={{ duration: 1.5, repeat: Infinity }}
                          />
                        </motion.div>
                      )}
                    </AnimatePresence>
                  </motion.div>
                </div>

                {/* Extracted Icons */}
                <div>
                  <div className="flex items-center justify-between mb-4">
                    <span className="text-sm font-semibold text-gray-600">Extracted Icons</span>
                    <AnimatePresence>
                      {showExtracted && (
                        <motion.div
                          initial={{ opacity: 0, scale: 0.8 }}
                          animate={{ opacity: 1, scale: 1 }}
                          className="px-3 py-1 bg-gradient-to-r from-green-100 to-emerald-100 text-green-700 rounded-full text-xs font-medium"
                        >
                          ✓ {totalIcons} Icons Extracted
                        </motion.div>
                      )}
                    </AnimatePresence>
                  </div>
                  
                  <div className="aspect-square bg-gradient-to-br from-gray-50 to-gray-100 rounded-2xl p-6 relative overflow-hidden">
                    <div 
                      className={`grid grid-cols-${currentSet.gridSize.cols} gap-4 h-full`}
                      style={{
                        gridTemplateColumns: `repeat(${currentSet.gridSize.cols}, minmax(0, 1fr))`
                      }}
                    >
                      <AnimatePresence mode="wait">
                        {showExtracted ? (
                          extractedIcons.map((icon) => (
                            <motion.div
                              key={`${currentSet.id}-${icon.id}`}
                              initial={{ opacity: 0, scale: 0, rotate: -180 }}
                              animate={{ opacity: 1, scale: 1, rotate: 0 }}
                              exit={{ opacity: 0, scale: 0 }}
                              transition={{
                                duration: 0.5,
                                delay: icon.delay,
                                type: "spring",
                                stiffness: 200
                              }}
                              whileHover={{ scale: 1.1, zIndex: 10 }}
                              onHoverStart={() => setHoveredIcon(icon.id)}
                              onHoverEnd={() => setHoveredIcon(null)}
                              className="relative bg-white rounded-xl shadow-lg hover:shadow-xl transition-shadow cursor-pointer"
                            >
                              <div className="absolute inset-0 bg-gradient-to-br from-blue-500/10 to-purple-500/10 rounded-xl opacity-0 hover:opacity-100 transition-opacity" />
                              <Image
                                src={icon.src}
                                alt={`Extracted icon ${icon.id}`}
                                fill
                                className="object-contain p-2"
                              />
                              
                              {/* Hover Label */}
                              <AnimatePresence>
                                {hoveredIcon === icon.id && (
                                  <motion.div
                                    initial={{ opacity: 0, y: 10 }}
                                    animate={{ opacity: 1, y: 0 }}
                                    exit={{ opacity: 0, y: 10 }}
                                    className="absolute -bottom-8 left-1/2 transform -translate-x-1/2 bg-gray-900 text-white px-2 py-1 rounded text-xs whitespace-nowrap z-20"
                                  >
                                    icon_{icon.id}.png
                                  </motion.div>
                                )}
                              </AnimatePresence>
                            </motion.div>
                          ))
                        ) : (
                          <div className={`col-span-${currentSet.gridSize.cols} flex items-center justify-center`}>
                            <div className="text-center">
                              <Package className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                              <p className="text-gray-500 text-sm">
                                {isExtracting ? 'Processing grid...' : 'Click "Extract Icons" to begin'}
                              </p>
                            </div>
                          </div>
                        )}
                      </AnimatePresence>
                    </div>
                    
                    {/* Background Pattern */}
                    <div 
                      className="absolute inset-0 pointer-events-none opacity-5"
                      style={{
                        backgroundImage: `url("data:image/svg+xml,%3Csvg width='20' height='20' viewBox='0 0 20 20' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='%239ca3af' fill-opacity='0.5'%3E%3Cpath d='M0 0h10v10H0zM10 10h10v10H10z'/%3E%3C/g%3E%3C/svg%3E")`
                      }}
                    />
                  </div>

                  {/* Download Options */}
                  <AnimatePresence>
                    {showExtracted && (
                      <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 1.2 }}
                        className="mt-4 flex gap-3"
                      >
                        <Button
                          variant="outline"
                          size="sm"
                          className="flex-1"
                        >
                          <Download className="w-4 h-4 mr-2" />
                          Download ZIP
                        </Button>
                        <Button
                          variant="outline"
                          size="sm"
                          className="flex-1"
                        >
                          Copy as SVG
                        </Button>
                      </motion.div>
                    )}
                  </AnimatePresence>
                </div>
              </div>

              {/* Features */}
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.6 }}
                className="mt-8 grid grid-cols-2 md:grid-cols-4 gap-4"
              >
                {[
                  { icon: '🎯', label: 'Auto Grid Detection' },
                  { icon: '⚡', label: 'Instant Processing' },
                  { icon: '🎨', label: 'Preserves Quality' },
                  { icon: '📦', label: 'Bulk Export' }
                ].map((feature, index) => (
                  <motion.div
                    key={feature.label}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.8 + index * 0.1 }}
                    className="flex items-center gap-3 bg-gradient-to-r from-gray-50 to-gray-100 rounded-xl p-3"
                  >
                    <span className="text-2xl">{feature.icon}</span>
                    <span className="text-sm font-medium text-gray-700">{feature.label}</span>
                  </motion.div>
                ))}
              </motion.div>
            </div>
          </motion.div>
        </div>

        {/* CTA Section */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.8 }}
          className="text-center mt-12"
        >
          <Button
            size="lg"
            className="bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-white px-8 py-6 rounded-2xl font-semibold shadow-xl hover:shadow-2xl transform hover:-translate-y-1 transition-all duration-200"
            asChild
          >
            <Link href="/extract?mode=icon">
              Try Icon Extraction Now
              <ArrowRight className="ml-2 h-5 w-5" />
            </Link>
          </Button>
          
          <p className="mt-4 text-sm text-gray-600">
            Free for up to 50 icons • No signup required
          </p>
        </motion.div>
      </div>
    </section>
  )
}