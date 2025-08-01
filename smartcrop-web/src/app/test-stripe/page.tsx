'use client'

import { useEffect, useState } from 'react'
import { loadStripe } from '@stripe/stripe-js'

export default function TestStripePage() {
  const [stripeLoaded, setStripeLoaded] = useState<boolean | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const testStripe = async () => {
      try {
        const key = process.env.NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY
        if (!key) {
          throw new Error('Stripe key not found in environment')
        }
        
        const stripe = await loadStripe(key)
        setStripeLoaded(!!stripe)
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load Stripe')
        setStripeLoaded(false)
      }
    }

    testStripe()
  }, [])

  return (
    <div className="p-8">
      <h1 className="text-2xl font-bold mb-4">Stripe Integration Test</h1>
      
      <div className="space-y-2">
        <p>Stripe Key Available: {process.env.NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY ? '✅ Yes' : '❌ No'}</p>
        <p>Stripe Loaded: {stripeLoaded === null ? '⏳ Loading...' : stripeLoaded ? '✅ Yes' : '❌ No'}</p>
        {error && <p className="text-red-600">Error: {error}</p>}
      </div>
    </div>
  )
}