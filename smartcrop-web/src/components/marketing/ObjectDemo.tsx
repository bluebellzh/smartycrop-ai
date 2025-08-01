'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import { Package } from 'lucide-react'
import { SmartyCropLogo } from '@/components/shared/SmartyCropLogo'
import { Button } from '@/components/ui/button'

export function ObjectDemo() {
  const [isProcessing, setIsProcessing] = useState(false)
  const [showResult, setShowResult] = useState(false)

  const handleDemo = () => {
    setIsProcessing(true)
    setShowResult(false)
    
    setTimeout(() => {
      setIsProcessing(false)
      setShowResult(true)
    }, 1500)
  }

  return (
    <section className="py-24 bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          className="text-center mb-16"
        >
          <div className="inline-flex items-center gap-2 bg-gradient-to-r from-green-100 to-emerald-100 px-4 py-2 rounded-full mb-6">
            <Package className="w-4 h-4 text-green-600" />
            <span className="text-sm font-semibold text-green-800">Smart Detection</span>
          </div>
          
          <h2 className="text-4xl sm:text-5xl font-bold text-gray-900 mb-6">
            Object Segmentation
          </h2>
          
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Extract any object from complex backgrounds. Perfect for e-commerce, 
            product photography, and creative projects.
          </p>
        </motion.div>

        {/* Simple Demo */}
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.8, delay: 0.2 }}
          className="max-w-4xl mx-auto"
        >
          <div className="bg-white rounded-3xl shadow-xl p-8">
            <div className="grid md:grid-cols-2 gap-8 items-center">
              {/* Demo Area */}
              <div className="space-y-4">
                <div className="relative aspect-square bg-gradient-to-br from-gray-100 to-gray-200 rounded-2xl overflow-hidden">
                  {/* Placeholder for object */}
                  <div className="absolute inset-0 flex items-center justify-center">
                    <motion.div
                      animate={isProcessing ? {
                        scale: [1, 1.1, 1],
                        rotate: [0, 5, -5, 0]
                      } : {}}
                      transition={{
                        duration: 0.5,
                        repeat: isProcessing ? Infinity : 0
                      }}
                      className="w-32 h-32 bg-gradient-to-br from-blue-400 to-indigo-500 rounded-2xl shadow-lg"
                    />
                  </div>

                  {/* Processing overlay */}
                  {isProcessing && (
                    <motion.div
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                      className="absolute inset-0 bg-white/80 backdrop-blur flex items-center justify-center"
                    >
                      <div className="text-center">
                        <SmartyCropLogo size={32} className="text-indigo-600 animate-spin mx-auto mb-2" />
                        <p className="text-sm font-medium text-gray-700">Processing...</p>
                      </div>
                    </motion.div>
                  )}

                  {/* Result overlay */}
                  {showResult && (
                    <motion.div
                      initial={{ opacity: 0, scale: 0.8 }}
                      animate={{ opacity: 1, scale: 1 }}
                      className="absolute inset-0 bg-white/95 backdrop-blur flex items-center justify-center"
                    >
                      <div className="text-center">
                        <motion.div
                          initial={{ scale: 0 }}
                          animate={{ scale: 1 }}
                          transition={{ type: "spring", stiffness: 200 }}
                          className="w-32 h-32 bg-gradient-to-br from-blue-400 to-indigo-500 rounded-2xl shadow-2xl mb-4"
                        />
                        <p className="text-sm font-medium text-green-600">✓ Background Removed</p>
                      </div>
                    </motion.div>
                  )}
                </div>
              </div>

              {/* Info */}
              <div className="space-y-6">
                <h3 className="text-2xl font-bold text-gray-900">
                  Smart AI Detection
                </h3>
                
                <ul className="space-y-3">
                  {[
                    'Handles complex backgrounds',
                    'Preserves shadows & reflections',
                    'Works with any object type',
                    'Export with transparency'
                  ].map((feature) => (
                    <li key={feature} className="flex items-center gap-3">
                      <div className="w-2 h-2 bg-green-500 rounded-full" />
                      <span className="text-gray-700">{feature}</span>
                    </li>
                  ))}
                </ul>

                <div className="flex gap-4">
                  <Button
                    onClick={handleDemo}
                    disabled={isProcessing}
                    className="bg-gradient-to-r from-green-600 to-emerald-600 hover:from-green-700 hover:to-emerald-700 text-white"
                  >
                    {isProcessing ? 'Processing...' : 'Try Demo'}
                  </Button>
                  
                  <Button
                    variant="outline"
                    asChild
                  >
                    <a href="/extract?mode=object">
                      Start Extracting
                    </a>
                  </Button>
                </div>
              </div>
            </div>
          </div>
        </motion.div>
      </div>
    </section>
  )
}