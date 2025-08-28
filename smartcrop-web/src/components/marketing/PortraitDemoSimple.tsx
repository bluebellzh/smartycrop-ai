'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import Link from 'next/link'
import { Briefcase, Sparkles } from 'lucide-react'
import { Button } from '@/components/ui/button'
import Image from 'next/image'

const professionalTemplates = [
  {
    id: 'male',
    name: 'Professional Male',
    description: 'LinkedIn & Business Headshot',
    before: '/images/templates/professional/male/before.webp',
    after: '/images/templates/professional/male/preview.webp',
    features: ['Corporate attire', 'Natural smile', 'Clean background', 'LinkedIn optimized']
  },
  {
    id: 'female',
    name: 'Professional Female',
    description: 'Executive & Real Estate Portrait',
    before: '/images/templates/professional/female/before.webp',
    after: '/images/templates/professional/female/preview.webp',
    features: ['Business professional', 'Soft lighting', 'Minimal background', 'MLS ready']
  }
]

export function PortraitDemoSimple() {
  const [activeTemplate, setActiveTemplate] = useState(0)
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

  const currentTemplate = professionalTemplates[activeTemplate]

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
          <div className="inline-flex items-center gap-2 bg-gradient-to-r from-gray-100 to-slate-100 px-4 py-2 rounded-full mb-6">
            <Briefcase className="w-4 h-4 text-slate-600" />
            <span className="text-sm font-semibold text-slate-800">Professional AI Headshots</span>
          </div>
          
          <h2 className="text-4xl sm:text-5xl font-bold text-gray-900 mb-6">
            LinkedIn & Real Estate Agent Photos
          </h2>
          
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Transform any photo into professional headshots perfect for LinkedIn profiles, 
            real estate listings, MLS directories, and business websites. Instant AI generation 
            for realtors, brokers, and corporate professionals.
          </p>
        </motion.div>

        {/* Template Selector */}
        <div className="flex justify-center gap-4 mb-8">
          {professionalTemplates.map((template, index) => (
            <button
              key={template.id}
              onClick={() => {
                setActiveTemplate(index)
                setShowResult(false)
              }}
              className={`px-6 py-3 rounded-xl font-semibold transition-all ${
                activeTemplate === index
                  ? 'bg-gradient-to-r from-gray-600 to-slate-700 text-white shadow-lg'
                  : 'bg-white text-gray-700 hover:bg-gray-100 border border-gray-200'
              }`}
            >
              {template.name}
            </button>
          ))}
        </div>

        {/* Demo Area */}
        <motion.div
          key={activeTemplate}
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.5 }}
          className="max-w-5xl mx-auto"
        >
          <div className="bg-white rounded-3xl shadow-xl p-8">
            <div className="grid lg:grid-cols-2 gap-8 items-center">
              {/* Before/After Images */}
              <div className="space-y-4">
                <div className="relative aspect-[4/5] bg-gradient-to-br from-gray-100 to-gray-200 rounded-2xl overflow-hidden">
                  <motion.div
                    animate={isProcessing ? {
                      scale: [1, 1.02, 1],
                      opacity: [1, 0.9, 1]
                    } : {}}
                    transition={{
                      duration: 0.8,
                      repeat: isProcessing ? Infinity : 0
                    }}
                    className="relative w-full h-full"
                  >
                    {/* Before Image */}
                    <Image
                      src={currentTemplate.before}
                      alt={`Original photo before ${currentTemplate.name} transformation`}
                      fill
                      className={`object-cover transition-opacity duration-500 ${showResult ? 'opacity-0' : 'opacity-100'}`}
                      priority
                    />
                    
                    {/* After Image */}
                    <Image
                      src={currentTemplate.after}
                      alt={`${currentTemplate.name} professional headshot result`}
                      fill
                      className={`object-cover transition-opacity duration-500 ${showResult ? 'opacity-100' : 'opacity-0'}`}
                      priority
                    />
                  </motion.div>

                  {/* Processing overlay */}
                  {isProcessing && (
                    <motion.div
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                      className="absolute inset-0 bg-white/90 backdrop-blur flex items-center justify-center"
                    >
                      <div className="text-center">
                        <Sparkles className="w-8 h-8 text-slate-600 animate-pulse mx-auto mb-2" />
                        <p className="text-sm font-medium text-gray-700">Creating professional headshot...</p>
                      </div>
                    </motion.div>
                  )}

                  {/* Labels */}
                  <div className={`absolute top-4 left-4 transition-opacity ${showResult ? 'opacity-0' : 'opacity-100'}`}>
                    <span className="bg-gray-900/70 text-white px-3 py-1.5 rounded-lg text-sm font-semibold">
                      Original
                    </span>
                  </div>
                  
                  <div className={`absolute top-4 right-4 transition-opacity ${showResult ? 'opacity-100' : 'opacity-0'}`}>
                    <span className="bg-gradient-to-r from-gray-600 to-slate-700 text-white px-3 py-1.5 rounded-lg text-sm font-semibold">
                      Professional
                    </span>
                  </div>

                  {/* Result badge */}
                  {showResult && (
                    <motion.div
                      initial={{ scale: 1.5, opacity: 0 }}
                      animate={{ scale: 1, opacity: 1 }}
                      transition={{ duration: 0.5 }}
                      className="absolute bottom-4 left-1/2 transform -translate-x-1/2 z-10"
                    >
                      <span className="bg-green-100 text-green-700 px-4 py-2 rounded-full text-sm font-medium shadow-lg inline-block">
                        ✓ Professional Headshot Ready
                      </span>
                    </motion.div>
                  )}
                </div>
              </div>

              {/* Info */}
              <div className="space-y-6">
                <div>
                  <h3 className="text-2xl font-bold text-gray-900 mb-2">
                    {currentTemplate.description}
                  </h3>
                  <p className="text-gray-600">
                    Perfect for LinkedIn profiles, real estate agent directories, 
                    MLS listings, company websites, and professional networking.
                  </p>
                </div>
                
                <div className="space-y-3">
                  <h4 className="font-semibold text-gray-900">Features:</h4>
                  <ul className="space-y-2">
                    {currentTemplate.features.map((feature) => (
                      <li key={feature} className="flex items-center gap-3">
                        <div className="w-2 h-2 bg-slate-600 rounded-full" />
                        <span className="text-gray-700">{feature}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                <div className="bg-gradient-to-r from-gray-50 to-slate-50 rounded-xl p-4">
                  <p className="text-sm text-gray-600 mb-2">
                    <strong>Ideal for:</strong>
                  </p>
                  <p className="text-sm text-gray-700">
                    Real estate agents, brokers, LinkedIn users, corporate executives, 
                    consultants, entrepreneurs, and business professionals
                  </p>
                </div>

                <div className="flex gap-4">
                  <Button
                    onClick={handleDemo}
                    disabled={isProcessing}
                    size="lg"
                    className="bg-gradient-to-r from-gray-600 to-slate-700 hover:from-gray-700 hover:to-slate-800 text-white"
                  >
                    {isProcessing ? 'Processing...' : 'Try Demo'}
                  </Button>
                  
                  <Button
                    variant="outline"
                    size="lg"
                    asChild
                  >
                    <Link href="/styles/professional/create">
                      <Sparkles className="w-4 h-4 mr-2" />
                      Create Your Headshot
                    </Link>
                  </Button>
                </div>
              </div>
            </div>
          </div>
        </motion.div>

        {/* SEO Content */}
        <div className="mt-16 grid md:grid-cols-3 gap-6 max-w-5xl mx-auto">
          <div className="text-center">
            <div className="w-12 h-12 bg-gradient-to-r from-gray-600 to-slate-700 rounded-xl flex items-center justify-center mx-auto mb-3">
              <Briefcase className="w-6 h-6 text-white" />
            </div>
            <h3 className="font-semibold text-gray-900 mb-2">LinkedIn Optimized</h3>
            <p className="text-sm text-gray-600">
              Professional headshots that make your LinkedIn profile stand out
            </p>
          </div>
          <div className="text-center">
            <div className="w-12 h-12 bg-gradient-to-r from-gray-600 to-slate-700 rounded-xl flex items-center justify-center mx-auto mb-3">
              <Sparkles className="w-6 h-6 text-white" />
            </div>
            <h3 className="font-semibold text-gray-900 mb-2">Real Estate Ready</h3>
            <p className="text-sm text-gray-600">
              Perfect for MLS listings, agent directories, and property marketing
            </p>
          </div>
          <div className="text-center">
            <div className="w-12 h-12 bg-gradient-to-r from-gray-600 to-slate-700 rounded-xl flex items-center justify-center mx-auto mb-3">
              <svg className="w-6 h-6 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
            <h3 className="font-semibold text-gray-900 mb-2">Affordable</h3>
            <p className="text-sm text-gray-600">
              Professional quality at a fraction of traditional photography costs
            </p>
          </div>
        </div>
      </div>
    </section>
  )
}