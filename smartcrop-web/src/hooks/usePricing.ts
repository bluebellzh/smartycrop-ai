'use client'

import { useState, useEffect } from 'react'
import { fetchPointsPackages, fetchPricingConfig, formatCurrency, PointsPackage } from '@/lib/pricing-api'

export interface PointsPackageWithCalc extends PointsPackage {
  perPoint: number
  savings?: string
}

export function usePricing() {
  const [packages, setPackages] = useState<PointsPackageWithCalc[]>([])
  const [howPointsWork, setHowPointsWork] = useState<string[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const loadPricing = async () => {
    try {
      setLoading(true)
      
      // Fetch both packages and config in parallel
      const [data, config] = await Promise.all([
        fetchPointsPackages(),
        fetchPricingConfig()
      ])
      
      // Calculate per-point price and savings
      const packagesWithCalc: PointsPackageWithCalc[] = data.map((pkg, index) => {
        const perPoint = pkg.price / pkg.points
        
        // Calculate savings for larger packages
        let savings: string | undefined
        if (index > 0 && data[0]) {
          const basePerPoint = data[0].price / data[0].points
          const savingsPercent = Math.round((1 - perPoint / basePerPoint) * 100)
          if (savingsPercent > 0) {
            savings = `${savingsPercent}% off`
          }
        }
        
        return {
          ...pkg,
          perPoint,
          savings
        }
      })
      
      setPackages(packagesWithCalc)
      setHowPointsWork(config.how_points_work)
      setError(null)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load pricing')
      console.error('Failed to load pricing:', err)
      
      // Set fallback values
      setHowPointsWork([
        '1 point = 1 watermark-free extraction',
        'Points never expire',
        'Get 10 free points when you sign up',
        'Anonymous users get watermarked results for free'
      ])
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadPricing()
  }, [])

  return { packages, howPointsWork, loading, error, refetch: loadPricing }
}

// Export static HOW_POINTS_WORK for backward compatibility
// This will be populated from API or use fallback values
export let HOW_POINTS_WORK: string[] = [
  '1 point = 1 watermark-free extraction',
  'Points never expire', 
  'Get 10 free points when you sign up',
  'Anonymous users get watermarked results for free'
]

// Update HOW_POINTS_WORK when API data is available
if (typeof window !== 'undefined') {
  fetchPricingConfig().then(config => {
    HOW_POINTS_WORK = config.how_points_work
  }).catch(() => {
    // Keep default values on error
  })
}

// Re-export formatCurrency from pricing-api for backward compatibility
export { formatCurrency }