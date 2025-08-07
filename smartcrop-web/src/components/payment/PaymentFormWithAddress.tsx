'use client'

import React, { useState } from 'react'
import {
  useStripe,
  useElements,
  PaymentElement,
  AddressElement,
  Elements
} from '@stripe/react-stripe-js'
import { loadStripe } from '@stripe/stripe-js'
import { Button } from '@/components/ui/button'
import { toast } from '@/lib/toast'
import { Loader2, CreditCard, Shield, Lock } from 'lucide-react'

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
  clientSecret: _clientSecret, // eslint-disable-line @typescript-eslint/no-unused-vars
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

    try {
      const { error: stripeError, paymentIntent } = await stripe.confirmPayment({
        elements,
        confirmParams: {
          // Return URL for redirect-based payment methods
          return_url: `${window.location.origin}/payment/success`,
        },
        redirect: 'if_required'
      })

      if (stripeError) {
        if (stripeError.type === 'card_error' || stripeError.type === 'validation_error') {
          setError(stripeError.message || 'Payment failed')
        } else {
          setError('An unexpected error occurred.')
        }
        onError?.(stripeError.message || 'Payment failed')
        toast.error(stripeError.message || 'Payment failed')
      } else if (paymentIntent?.status === 'succeeded') {
        // Don't show toast here - let the parent component handle success messaging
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

  const paymentElementOptions = {
    layout: 'tabs',
    defaultValues: {
      billingDetails: {
        address: {
          country: 'US',
        }
      }
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <div className="space-y-4">
        {/* Payment Method */}
        <div>
          <label className="block text-sm font-medium mb-3">
            Payment Information
          </label>
          <div className="border border-input rounded-lg p-4 bg-background">
            <PaymentElement options={paymentElementOptions} />
          </div>
        </div>

        {/* Billing Address */}
        <div>
          <label className="block text-sm font-medium mb-3">
            Billing Address
          </label>
          <div className="border border-input rounded-lg p-4 bg-background">
            <AddressElement 
              options={{
                mode: 'billing',
                defaultValues: {
                  address: {
                    country: 'US'
                  }
                }
              }} 
            />
          </div>
        </div>

        {error && (
          <div className="bg-destructive/10 border border-destructive/20 rounded-lg p-3 text-sm text-destructive">
            {error}
          </div>
        )}

        {/* Order Summary */}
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
export const PaymentFormWithAddress: React.FC<PaymentFormProps> = (props) => {
  const [stripePromise] = useState(() => getStripePromise())

  if (!stripePromise) {
    return (
      <div className="text-center py-8">
        <p className="text-sm text-muted-foreground">Loading payment system...</p>
      </div>
    )
  }

  const options = {
    clientSecret: props.clientSecret,
    appearance: {
      theme: 'stripe' as const,
      variables: {
        colorPrimary: '#7c3aed',
        colorBackground: '#ffffff',
        colorText: '#1f2937',
        colorDanger: '#ef4444',
        fontFamily: 'system-ui, -apple-system, sans-serif',
        spacingUnit: '4px',
        borderRadius: '8px',
      },
      rules: {
        '.Tab': {
          border: '1px solid #e5e7eb',
          boxShadow: 'none',
        },
        '.Tab:hover': {
          border: '1px solid #9333ea',
        },
        '.Tab--selected': {
          border: '1px solid #7c3aed',
          backgroundColor: '#f3f4f6',
        },
        '.Input': {
          border: '1px solid #e5e7eb',
        },
        '.Input:focus': {
          border: '1px solid #7c3aed',
          boxShadow: '0 0 0 1px #7c3aed',
        },
      }
    }
  }

  return (
    <Elements stripe={stripePromise} options={options}>
      <PaymentFormContent {...props} />
    </Elements>
  )
}

export default PaymentFormWithAddress