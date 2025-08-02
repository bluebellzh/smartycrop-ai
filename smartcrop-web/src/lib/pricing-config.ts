// Read from environment variables with defaults
const MONTHLY_POINTS = parseInt(process.env.NEXT_PUBLIC_MONTHLY_POINTS || '40', 10)
const MONTHLY_PRICE = parseFloat(process.env.NEXT_PUBLIC_MONTHLY_PRICE || '9.99')
const ANNUAL_PRICE = parseFloat(process.env.NEXT_PUBLIC_ANNUAL_PRICE || '99.99')
const ANNUAL_MONTHS = 12
const ANNUAL_POINTS = MONTHLY_POINTS * ANNUAL_MONTHS

// Calculate savings percentage
const monthlyTotal = MONTHLY_PRICE * ANNUAL_MONTHS
const annualSavings = Math.round(((monthlyTotal - ANNUAL_PRICE) / monthlyTotal) * 100)

// Points packages configuration
const POINTS_PACKAGE_SMALL = parseInt(process.env.NEXT_PUBLIC_POINTS_PACKAGE_SMALL || '10', 10)
const POINTS_PACKAGE_MEDIUM = parseInt(process.env.NEXT_PUBLIC_POINTS_PACKAGE_MEDIUM || '50', 10)
const POINTS_PACKAGE_LARGE = parseInt(process.env.NEXT_PUBLIC_POINTS_PACKAGE_LARGE || '100', 10)

const POINTS_PRICE_SMALL = parseFloat(process.env.NEXT_PUBLIC_POINTS_PRICE_SMALL || '1.00')
const POINTS_PRICE_MEDIUM = parseFloat(process.env.NEXT_PUBLIC_POINTS_PRICE_MEDIUM || '5.00')
const POINTS_PRICE_LARGE = parseFloat(process.env.NEXT_PUBLIC_POINTS_PRICE_LARGE || '9.00')

export const POINTS_PACKAGES = [
  { 
    points: POINTS_PACKAGE_SMALL, 
    price: POINTS_PRICE_SMALL, 
    popular: false, 
    perPoint: POINTS_PRICE_SMALL / POINTS_PACKAGE_SMALL 
  },
  { 
    points: POINTS_PACKAGE_MEDIUM, 
    price: POINTS_PRICE_MEDIUM, 
    popular: true, 
    perPoint: POINTS_PRICE_MEDIUM / POINTS_PACKAGE_MEDIUM 
  },
  { 
    points: POINTS_PACKAGE_LARGE, 
    price: POINTS_PRICE_LARGE, 
    popular: false, 
    perPoint: POINTS_PRICE_LARGE / POINTS_PACKAGE_LARGE,
    savings: `${Math.round((1 - (POINTS_PRICE_LARGE / POINTS_PACKAGE_LARGE) / (POINTS_PRICE_SMALL / POINTS_PACKAGE_SMALL)) * 100)}% off`
  },
] as const

export const SUBSCRIPTION_PLANS = [
  {
    id: `monthly_${MONTHLY_POINTS}`,
    name: 'Pro Monthly',
    price: MONTHLY_PRICE,
    points: MONTHLY_POINTS,
    interval: 'month' as const,
    period: 'per month',
    popular: true,
    features: [
      `${MONTHLY_POINTS} points per month`,
      'Premium extraction quality',
      'Priority processing',
    ],
  },
  {
    id: `annual_${ANNUAL_POINTS}`,
    name: 'Pro Annual', 
    price: ANNUAL_PRICE,
    points: ANNUAL_POINTS,
    interval: 'year' as const,
    period: 'per year',
    popular: false,
    savings: `Save ${annualSavings}%`,
    features: [
      `${ANNUAL_POINTS} points per year`,
      'Premium extraction quality',
      'Priority processing',
      'Exclusive features',
    ],
  },
] as const

export const HOW_POINTS_WORK = [
  '1 point = 1 watermark-free extraction',
  'Points never expire',
  'Get 10 free points when you sign up',
  'Anonymous users get watermarked results for free',
]

export const formatCurrency = (amount: number) => {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD'
  }).format(amount)
}