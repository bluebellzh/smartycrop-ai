'use client'

import { useState, useEffect } from 'react'
import { fetchPointsPackages, PointsPackage } from '@/lib/pricing-api'

export interface PointsPackageWithCalc extends PointsPackage {
  perPoint: number
  savings?: string
}

export function usePricing() {
  const [packages, setPackages] = useState<PointsPackageWithCalc[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    async function loadPricing() {
      try {
        setLoading(true)
        const data = await fetchPointsPackages()
        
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
        setError(null)
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load pricing')
        console.error('Failed to load pricing:', err)
      } finally {
        setLoading(false)
      }
    }
    
    loadPricing()
  }, [])

  return { packages, loading, error, refetch: () => loadPricing }
}

// How points work - this can remain static
export const HOW_POINTS_WORK = [
  '1 point = 1 watermark-free extraction',
  'Points never expire', 
  'Get 3 free points when you sign up',
  'Anonymous users get watermarked results for free'
]

// Currency formatter
export const formatCurrency = (amount: number) => {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD'
  }).format(amount)
}