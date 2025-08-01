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
}

let cachedPricing: PointsPackage[] | null = null

export async function fetchPointsPackages(): Promise<PointsPackage[]> {
  // Return cached pricing if available
  if (cachedPricing) {
    return cachedPricing
  }

  try {
    const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1/pricing/points-packages`)
    
    if (!response.ok) {
      throw new Error(`Failed to fetch pricing: ${response.status}`)
    }
    
    const data = await response.json()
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
    const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1/pricing/config`)
    
    if (!response.ok) {
      throw new Error(`Failed to fetch pricing config: ${response.status}`)
    }
    
    return await response.json()
  } catch (error) {
    console.error('Failed to fetch pricing config from API, using fallback:', error)
    
    // Fallback configuration
    return {
      points_packages: {
        small: { points: 10, price: 9.99 },
        medium: { points: 50, price: 39.99 },
        large: { points: 100, price: 79.99 }
      },
      currency: 'USD'
    }
  }
}

export function clearPricingCache() {
  cachedPricing = null
}