'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import Image from 'next/image'
import { apiClient, type Style } from '@/lib/api'

export function ArtStylesShowcase() {
  const [styles, setStyles] = useState<Style[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedTemplates, setSelectedTemplates] = useState<Record<string, number>>({})

  useEffect(() => {
    async function loadStyles() {
      try {
        const data = await apiClient.getAvailableStyles()
        setStyles(data.styles)
        
        // Initialize with first template for each style
        const initialSelection: Record<string, number> = {}
        data.styles.forEach((style: Style) => {
          initialSelection[style.code] = 0
        })
        setSelectedTemplates(initialSelection)
      } catch (error) {
        console.error('Failed to fetch styles:', error)
      } finally {
        setLoading(false)
      }
    }
    loadStyles()
  }, [])

  const cycleTemplate = (styleCode: string, templatesCount: number) => {
    setSelectedTemplates(prev => ({
      ...prev,
      [styleCode]: (prev[styleCode] + 1) % templatesCount
    }))
  }

  if (loading) {
    return (
      <section className="py-24 bg-gradient-to-b from-gray-50 to-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-4xl sm:text-5xl font-bold text-gray-900 mb-6">
              Transform Portraits into Art
            </h2>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto">
              Loading artistic styles...
            </p>
          </div>
          <div className="grid md:grid-cols-3 gap-8">
            {[1, 2, 3].map(i => (
              <div key={i} className="bg-white rounded-2xl shadow-lg overflow-hidden animate-pulse">
                <div className="h-64 bg-gray-200"></div>
                <div className="p-6">
                  <div className="h-6 bg-gray-200 rounded mb-2"></div>
                  <div className="h-4 bg-gray-200 rounded"></div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>
    )
  }

  return (
    <section className="py-24 bg-gradient-to-b from-gray-50 to-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-4xl sm:text-5xl font-bold text-gray-900 mb-6">
            Transform Portraits into Art
          </h2>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Convert your photos into stunning artistic styles with our AI-powered art generator
          </p>
        </div>
        
        <div className="grid md:grid-cols-3 gap-8">
          {styles.map((style) => {
            const currentTemplate = style.templates?.[selectedTemplates[style.code] || 0]
            const hasMultipleTemplates = (style.templates?.length || 0) > 1
            
            return (
              <div key={style.id} className="group relative">
                <Link href={`/styles/${style.code}/create`}>
                  <div className="bg-white rounded-2xl shadow-lg hover:shadow-xl transition-all duration-300 overflow-hidden">
                    <div className="relative h-64 bg-gray-100">
                      <div 
                        className="absolute inset-0 opacity-10"
                        style={{ background: style.gradient }}
                      />
                      {currentTemplate?.preview_image_url ? (
                        <div className="relative h-full w-full flex items-center justify-center p-4">
                          <img
                            src={`${process.env.NEXT_PUBLIC_API_URL}${currentTemplate.preview_image_url}`}
                            alt={`${style.name} - ${currentTemplate.name}`}
                            className="max-h-full max-w-full object-contain rounded-lg"
                          />
                        </div>
                      ) : (
                        <div className="flex items-center justify-center h-full">
                          <span className="text-6xl">{style.icon}</span>
                        </div>
                      )}
                      
                      {hasMultipleTemplates && (
                        <button
                          onClick={(e) => {
                            e.preventDefault()
                            cycleTemplate(style.code, style.templates?.length || 0)
                          }}
                          className="absolute bottom-2 right-2 bg-white/90 backdrop-blur-sm rounded-full p-2 shadow-md hover:bg-white transition-colors"
                          aria-label="Next template"
                        >
                          <svg className="w-5 h-5 text-gray-700" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                          </svg>
                        </button>
                      )}
                    </div>
                    
                    <div className="p-6">
                      <h3 className="text-xl font-bold text-gray-900 mb-2">
                        {style.name}
                      </h3>
                      {currentTemplate && (
                        <p className="text-sm font-medium text-purple-600 mb-2">
                          {currentTemplate.name} Style
                        </p>
                      )}
                      <p className="text-gray-600">
                        {style.description}
                      </p>
                      
                      {hasMultipleTemplates && (
                        <div className="mt-4 flex gap-1">
                          {style.templates?.map((_, idx) => (
                            <div
                              key={idx}
                              className={`h-1.5 flex-1 rounded-full transition-colors ${
                                idx === selectedTemplates[style.code]
                                  ? 'bg-purple-600'
                                  : 'bg-gray-300'
                              }`}
                            />
                          ))}
                        </div>
                      )}
                    </div>
                  </div>
                </Link>
              </div>
            )
          })}
        </div>
        
        <div className="text-center mt-12">
          <Link
            href="/templates"
            className="inline-flex items-center px-8 py-4 text-lg font-semibold text-white bg-gradient-to-r from-purple-600 to-pink-600 rounded-2xl hover:from-purple-700 hover:to-pink-700 transform hover:-translate-y-0.5 transition-all duration-200 shadow-lg hover:shadow-xl"
          >
            Explore All Art Styles
            <svg className="ml-2 w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7l5 5m0 0l-5 5m5-5H6" />
            </svg>
          </Link>
        </div>
      </div>
    </section>
  )
}