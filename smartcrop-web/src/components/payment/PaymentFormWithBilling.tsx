'use client'

import React, { useState, useEffect } from 'react'
import {
  useStripe,
  useElements,
  PaymentElement,
  AddressElement,
  Elements
} from '@stripe/react-stripe-js'
import { loadStripe, Stripe } from '@stripe/stripe-js'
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
  const [isElementReady, setIsElementReady] = useState(false)

  const handleSubmit = async (event: React.FormEvent) => {
    event.preventDefault()

    if (!stripe || !elements) {
      return
    }

    setIsProcessing(true)
    setError(null)

    try {
      const { error: submitError } = await elements.submit()
      if (submitError) {
        setError(submitError.message || 'Please fill in all required fields')
        setIsProcessing(false)
        return
      }

      const { error: stripeError, paymentIntent } = await stripe.confirmPayment({
        elements,
        confirmParams: {
          return_url: `${window.location.origin}/payment/success`,
        },
        redirect: 'if_required'
      })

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

  const paymentElementOptions = {
    layout: {
      type: 'tabs' as const,
      defaultCollapsed: false,
      radios: true,
      spacedAccordionItems: false
    },
    fields: {
      billingDetails: {
        address: {
          country: 'auto'
        }
      }
    }
  }

  const addressElementOptions = {
    mode: 'billing' as const,
    fields: {
      phone: 'always' as const,
    },
    validation: {
      phone: {
        required: 'never' as const,
      },
    },
    display: {
      name: 'split' as const,
    },
    defaultValues: {
      address: {
        country: 'CA', // Default to Canada
      }
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <div className="space-y-4">
        <div>
          <h3 className="text-sm font-medium mb-3">Payment Information</h3>
          <div className="border border-input rounded-lg p-4 bg-background">
            <PaymentElement 
              options={paymentElementOptions}
              onReady={() => setIsElementReady(true)}
            />
          </div>
        </div>

        <div>
          <h3 className="text-sm font-medium mb-3">Billing Address</h3>
          <div className="border border-input rounded-lg p-4 bg-background">
            <AddressElement options={addressElementOptions} />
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
        disabled={!stripe || isProcessing || !isElementReady}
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
export const PaymentFormWithBilling: React.FC<PaymentFormProps> = (props) => {
  const [stripePromise, setStripePromise] = useState<Promise<Stripe | null> | null>(null)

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

  const options = {
    clientSecret: props.clientSecret,
    appearance: {
      theme: 'stripe' as const,
      variables: {
        colorPrimary: '#0070f3',
        colorBackground: '#ffffff',
        colorText: '#000000',
        colorDanger: '#df1b41',
        fontFamily: 'system-ui, sans-serif',
        borderRadius: '8px',
      },
      rules: {
        '.Input': {
          border: '1px solid #e0e0e0',
          boxShadow: 'none',
          padding: '12px',
        },
        '.Input:focus': {
          border: '1px solid #0070f3',
          boxShadow: '0 0 0 1px #0070f3',
        },
        '.Label': {
          fontWeight: '500',
          marginBottom: '6px',
        },
        '.Error': {
          marginTop: '8px',
        }
      }
    }
  }

  return (
    <Elements stripe={stripePromise} options={options}>
      <PaymentFormContent {...props} />
    </Elements>
  )
}

export default PaymentFormWithBilling