'use client'

import { apiClient } from './api'

export interface PointsPackage {
  id: string
  points: number
  price: number
  currency: string
  popular: boolean
}

export interface SubscriptionPlan {
  id: string
  name: string
  price: number
  points: number
  interval: 'month' | 'year'
  period: string
  popular: boolean
  features: string[]
  savings?: string
}

export interface PricingConfig {
  points_packages: {
    small: { points: number; price: number }
    medium: { points: number; price: number }
    large: { points: number; price: number }
  }
  subscription_plans: SubscriptionPlan[]
  currency: string
  free_points_signup: number
  how_points_work: string[]
  extraction_costs?: {
    standard_extraction: number
    style_generation: number
    style_hd_download: number
    batch_background_removal?: number
  }
  style_costs?: {
    'one-line': number
    'watercolor': number
    'oil-painting': number
    'realestate': number
  }
}

let cachedPricing: PointsPackage[] | null = null
let cachedSubscriptionPlans: SubscriptionPlan[] | null = null
let cachedConfig: PricingConfig | null = null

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
      { id: 'small', points: 10, price: 3.99, currency: 'USD', popular: false },
      { id: 'medium', points: 50, price: 17.99, currency: 'USD', popular: true },
      { id: 'large', points: 100, price: 28.99, currency: 'USD', popular: false }
    ]
    
    cachedPricing = fallbackPackages
    return fallbackPackages
  }
}

export async function fetchSubscriptionPlans(): Promise<SubscriptionPlan[]> {
  // Return cached plans if available
  if (cachedSubscriptionPlans) {
    return cachedSubscriptionPlans
  }

  try {
    const config = await fetchPricingConfig()
    cachedSubscriptionPlans = config.subscription_plans
    return config.subscription_plans
  } catch (error) {
    console.error('Failed to fetch subscription plans from API, using fallback:', error)
    
    // Fallback to hardcoded subscription plans if API fails
    // Use environment variables if available
    const monthlyPoints = Number(process.env.NEXT_PUBLIC_MONTHLY_POINTS) || 40
    const monthlyPrice = Number(process.env.NEXT_PUBLIC_MONTHLY_PRICE) || 9.99
    const annualPrice = Number(process.env.NEXT_PUBLIC_ANNUAL_PRICE) || 99.99
    const annualPoints = Number(process.env.NEXT_PUBLIC_YEARLY_POINTS) || 480
    
    // Calculate savings percentage
    const monthlyCost = monthlyPrice * 12
    const savings = Math.round(((monthlyCost - annualPrice) / monthlyCost) * 100)
    
    const fallbackPlans: SubscriptionPlan[] = [
      {
        id: `monthly_${monthlyPoints}`,
        name: 'Pro Monthly',
        price: monthlyPrice,
        points: monthlyPoints,
        interval: 'month',
        period: 'per month',
        popular: true,
        features: [
          `${monthlyPoints} points per month`,
          'Premium extraction quality',
          'Priority processing'
        ]
      },
      {
        id: `annual_${annualPoints}`,
        name: 'Pro Annual',
        price: annualPrice,
        points: annualPoints,
        interval: 'year',
        period: 'per year',
        popular: false,
        savings: `Save ${savings}%`,
        features: [
          `${annualPoints} points per year`,
          'Premium extraction quality',
          'Priority processing',
          'Exclusive features'
        ]
      }
    ]
    
    cachedSubscriptionPlans = fallbackPlans
    return fallbackPlans
  }
}

export async function fetchPricingConfig(): Promise<PricingConfig> {
  // Return cached config if available
  if (cachedConfig) {
    return cachedConfig
  }

  try {
    const config = await apiClient.request<PricingConfig>('/pricing/config')
    cachedConfig = config
    return config
  } catch (error) {
    // Silently fall back to default config if backend is unavailable
    if (process.env.NODE_ENV === 'development' && 
        !(error instanceof Error && error.message.includes('Network error'))) {
      console.error('Failed to fetch pricing config from API, using fallback:', error)
    }
    
    // Fallback configuration with environment variables
    const monthlyPoints = Number(process.env.NEXT_PUBLIC_MONTHLY_POINTS) || 40
    const monthlyPrice = Number(process.env.NEXT_PUBLIC_MONTHLY_PRICE) || 9.99
    const annualPrice = Number(process.env.NEXT_PUBLIC_ANNUAL_PRICE) || 99.99
    const annualPoints = Number(process.env.NEXT_PUBLIC_YEARLY_POINTS) || 480
    
    // Calculate savings percentage
    const monthlyCost = monthlyPrice * 12
    const savings = Math.round(((monthlyCost - annualPrice) / monthlyCost) * 100)
    
    const fallbackFreePoints = 10
    const fallbackConfig: PricingConfig = {
      points_packages: {
        small: { points: 10, price: 3.99 },
        medium: { points: 50, price: 17.99 },
        large: { points: 100, price: 28.99 }
      },
      subscription_plans: [
        {
          id: `monthly_${monthlyPoints}`,
          name: 'Pro Monthly',
          price: monthlyPrice,
          points: monthlyPoints,
          interval: 'month',
          period: 'per month',
          popular: true,
          features: [
            `${monthlyPoints} points per month`,
            'Premium extraction quality',
            'Priority processing'
          ]
        },
        {
          id: `annual_${annualPoints}`,
          name: 'Pro Annual',
          price: annualPrice,
          points: annualPoints,
          interval: 'year',
          period: 'per year',
          popular: false,
          savings: `Save ${savings}%`,
          features: [
            `${annualPoints} points per year`,
            'Premium extraction quality',
            'Priority processing',
            'Exclusive features'
          ]
        }
      ],
      currency: 'USD',
      free_points_signup: fallbackFreePoints,
      how_points_work: [
        '1 point = 1 watermark-free extraction',
        'Points never expire',
        `Get ${fallbackFreePoints} free points when you sign up`,
        'Anonymous users get watermarked results for free'
      ]
    }
    
    cachedConfig = fallbackConfig
    return fallbackConfig
  }
}

export function clearPricingCache() {
  cachedPricing = null
  cachedSubscriptionPlans = null
  cachedConfig = null
}

export async function getFeatureCost(feature: 'realestate' | 'one-line' | 'watercolor' | 'oil-painting' | 'extraction' | 'batch_background_removal'): Promise<number> {
  try {
    const config = await fetchPricingConfig()
    
    if (feature === 'extraction') {
      return config.extraction_costs?.standard_extraction || 1
    }
    
    if (feature === 'batch_background_removal') {
      return config.extraction_costs?.batch_background_removal || 1
    }
    
    if (config.style_costs && feature in config.style_costs) {
      return config.style_costs[feature]
    }
    
    // Default fallback values
    const defaults = {
      'realestate': 2,
      'one-line': 2,
      'watercolor': 2,
      'oil-painting': 2,
      'extraction': 1,
      'batch_background_removal': 1
    }
    
    return defaults[feature] || 2
  } catch (error) {
    console.error('Failed to fetch feature cost:', error)
    // Return default values if API fails
    const defaults = {
      'realestate': 2,
      'one-line': 2,
      'watercolor': 2,
      'oil-painting': 2,
      'extraction': 1,
      'batch_background_removal': 1
    }
    return defaults[feature] || 2
  }
}

export function formatCurrency(amount: number): string {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD'
  }).format(amount)
}

// Export for backward compatibility - will be populated from API
export let SUBSCRIPTION_PLANS: SubscriptionPlan[] = []

// Initialize SUBSCRIPTION_PLANS on first import
if (typeof window !== 'undefined') {
  fetchSubscriptionPlans().then(plans => {
    SUBSCRIPTION_PLANS = plans
  }).catch(() => {
    // Use fallback plans if fetch fails with environment variables
    const monthlyPoints = Number(process.env.NEXT_PUBLIC_MONTHLY_POINTS) || 40
    const monthlyPrice = Number(process.env.NEXT_PUBLIC_MONTHLY_PRICE) || 9.99
    const annualPrice = Number(process.env.NEXT_PUBLIC_ANNUAL_PRICE) || 99.99
    const annualPoints = Number(process.env.NEXT_PUBLIC_YEARLY_POINTS) || 480
    
    // Calculate savings percentage
    const monthlyCost = monthlyPrice * 12
    const savings = Math.round(((monthlyCost - annualPrice) / monthlyCost) * 100)
    
    SUBSCRIPTION_PLANS = [
      {
        id: `monthly_${monthlyPoints}`,
        name: 'Pro Monthly',
        price: monthlyPrice,
        points: monthlyPoints,
        interval: 'month',
        period: 'per month',
        popular: true,
        features: [
          `${monthlyPoints} points per month`,
          'Premium extraction quality',
          'Priority processing'
        ]
      },
      {
        id: `annual_${annualPoints}`,
        name: 'Pro Annual',
        price: annualPrice,
        points: annualPoints,
        interval: 'year',
        period: 'per year',
        popular: false,
        savings: `Save ${savings}%`,
        features: [
          `${annualPoints} points per year`,
          'Premium extraction quality',
          'Priority processing',
          'Exclusive features'
        ]
      }
    ]
  })
}