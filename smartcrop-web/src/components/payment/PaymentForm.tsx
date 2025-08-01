'use client'

import React, { useState, useEffect } from 'react'
import {
  useStripe,
  useElements,
  CardElement,
  Elements
} from '@stripe/react-stripe-js'
import { loadStripe } from '@stripe/stripe-js'
import { Button } from '@/components/ui/button'
import { toast } from '@/lib/toast'
import { Loader2, CreditCard, Shield, Lock } from 'lucide-react'
import { cn } from '@/lib/utils'

// Initialize Stripe - will be loaded on client side only
const getStripePromise = () => {
  const key = process.env.NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY
  if (!key) {
    console.error('Stripe publishable key is missing')
    return null
  }
  return loadStripe(key)
}

interface PaymentFormProps {
  clientSecret: string
  amount: number
  currency?: string
  onSuccess?: () => void
  onError?: (error: string) => void
}

const PaymentFormContent: React.FC<PaymentFormProps> = ({
  clientSecret,
  amount,
  currency = 'USD',
  onSuccess,
  onError
}) => {
  const stripe = useStripe()
  const elements = useElements()
  const [isProcessing, setIsProcessing] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleSubmit = async (event: React.FormEvent) => {
    event.preventDefault()

    if (!stripe || !elements) {
      return
    }

    setIsProcessing(true)
    setError(null)

    const cardElement = elements.getElement(CardElement)
    
    if (!cardElement) {
      setError('Card element not found')
      setIsProcessing(false)
      return
    }

    try {
      const { error: stripeError, paymentIntent } = await stripe.confirmCardPayment(
        clientSecret,
        {
          payment_method: {
            card: cardElement,
          }
        }
      )

      if (stripeError) {
        setError(stripeError.message || 'Payment failed')
        onError?.(stripeError.message || 'Payment failed')
        toast.error(stripeError.message || 'Payment failed')
      } else if (paymentIntent?.status === 'succeeded') {
        toast.success('Your payment has been processed successfully.')
        onSuccess?.()
      }
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Payment processing failed'
      setError(errorMessage)
      onError?.(errorMessage)
      toast.error(errorMessage)
    } finally {
      setIsProcessing(false)
    }
  }

  const cardElementOptions = {
    style: {
      base: {
        fontSize: '16px',
        color: 'var(--foreground)',
        '::placeholder': {
          color: 'var(--muted-foreground)',
        },
        fontFamily: 'var(--font-sans)',
        fontSmoothing: 'antialiased',
        ':-webkit-autofill': {
          color: 'var(--foreground)',
        },
      },
      invalid: {
        color: 'var(--destructive)',
        iconColor: 'var(--destructive)',
      },
    },
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium mb-3">
            Card Information
          </label>
          <div className="relative">
            <div className="border border-input rounded-lg p-4 bg-background transition-all focus-within:ring-2 focus-within:ring-ring focus-within:ring-offset-2">
              <CardElement options={cardElementOptions} />
            </div>
            <div className="absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none">
              <Shield className="h-5 w-5 text-muted-foreground" />
            </div>
          </div>
        </div>

        {error && (
          <div className="bg-destructive/10 border border-destructive/20 rounded-lg p-3 text-sm text-destructive">
            {error}
          </div>
        )}

        <div className="border border-border rounded-lg overflow-hidden">
          <div className="bg-muted/30 px-4 py-3">
            <div className="flex justify-between items-center">
              <span className="text-sm text-muted-foreground">Total Amount</span>
              <span className="text-lg font-semibold">
                {new Intl.NumberFormat('en-US', {
                  style: 'currency',
                  currency: currency
                }).format(amount / 100)}
              </span>
            </div>
          </div>
          <div className="px-4 py-3 bg-muted/10">
            <div className="flex items-center gap-2 text-xs text-muted-foreground">
              <Lock className="h-3 w-3" />
              <span>Your payment information is encrypted and secure</span>
            </div>
          </div>
        </div>
      </div>

      <Button
        type="submit"
        disabled={!stripe || isProcessing}
        className="w-full h-12 text-base font-medium"
        size="lg"
      >
        {isProcessing ? (
          <>
            <Loader2 className="mr-2 h-5 w-5 animate-spin" />
            Processing Payment...
          </>
        ) : (
          <>
            <CreditCard className="mr-2 h-5 w-5" />
            Pay {new Intl.NumberFormat('en-US', {
              style: 'currency',
              currency: currency
            }).format(amount / 100)}
          </>
        )}
      </Button>

      <div className="flex items-center justify-center gap-2 pt-2 text-xs text-muted-foreground">
        <Shield className="h-3.5 w-3.5" />
        <span>Secured by Stripe</span>
      </div>
    </form>
  )
}

// Main component with Stripe Elements provider
export const PaymentForm: React.FC<PaymentFormProps> = (props) => {
  const [stripePromise, setStripePromise] = useState<Promise<any> | null>(null)

  useEffect(() => {
    setStripePromise(getStripePromise())
  }, [])

  if (!stripePromise) {
    return (
      <div className="text-center py-8">
        <p className="text-sm text-muted-foreground">Loading payment system...</p>
      </div>
    )
  }

  return (
    <Elements stripe={stripePromise}>
      <PaymentFormContent {...props} />
    </Elements>
  )
}

export default PaymentForm