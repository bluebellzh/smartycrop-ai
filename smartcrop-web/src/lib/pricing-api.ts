'use client'

import { apiClient } from './api'

export interface PointsPackage {
  id: string
  points: number
  price: number
  currency: string
  popular: boolean
}

export interface PricingConfig {
  points_packages: {
    small: { points: number; price: number }
    medium: { points: number; price: number }
    large: { points: number; price: number }
  }
  currency: string
  free_points_signup: number
  how_points_work: string[]
}

let cachedPricing: PointsPackage[] | null = null

export async function fetchPointsPackages(): Promise<PointsPackage[]> {
  // Return cached pricing if available
  if (cachedPricing) {
    return cachedPricing
  }

  try {
    const data = await apiClient.request<{ packages: PointsPackage[] }>('/pricing/points-packages')
    cachedPricing = data.packages
    return data.packages
  } catch (error) {
    console.error('Failed to fetch pricing from API, using fallback:', error)
    
    // Fallback to hardcoded pricing if API fails
    const fallbackPackages: PointsPackage[] = [
      { id: 'small', points: 10, price: 9.99, currency: 'USD', popular: false },
      { id: 'medium', points: 50, price: 39.99, currency: 'USD', popular: true },
      { id: 'large', points: 100, price: 79.99, currency: 'USD', popular: false }
    ]
    
    cachedPricing = fallbackPackages
    return fallbackPackages
  }
}

export async function fetchPricingConfig(): Promise<PricingConfig> {
  try {
    return await apiClient.request<PricingConfig>('/pricing/config')
  } catch (error) {
    // Silently fall back to default config if backend is unavailable
    if (process.env.NODE_ENV === 'development' && 
        !(error instanceof Error && error.message.includes('Network error'))) {
      console.error('Failed to fetch pricing config from API, using fallback:', error)
    }
    
    // Fallback configuration
    const fallbackFreePoints = 10
    return {
      points_packages: {
        small: { points: 10, price: 9.99 },
        medium: { points: 50, price: 39.99 },
        large: { points: 100, price: 79.99 }
      },
      currency: 'USD',
      free_points_signup: fallbackFreePoints,
      how_points_work: [
        '1 point = 1 watermark-free extraction',
        'Points never expire',
        `Get ${fallbackFreePoints} free points when you sign up`,
        'Anonymous users get watermarked results for free'
      ]
    }
  }
}

export function clearPricingCache() {
  cachedPricing = null
}