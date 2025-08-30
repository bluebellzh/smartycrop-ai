'use client'

import { useState, useEffect } from 'react'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import { ConfirmationDialog } from '@/components/ui/confirmation-dialog'
import { fetchSubscriptionPlans, formatCurrency, type SubscriptionPlan } from '@/lib/pricing-api'
import { apiClient, Subscription } from '@/lib/api'
import { toast } from '@/lib/toast'
import { motion } from 'framer-motion'
import { SmartyCropLogo } from '@/components/shared/SmartyCropLogo'
import { Check, Star } from 'lucide-react'
import { PaymentModal } from '@/components/payment/PaymentModal'

interface SubscriptionPlansCardProps {
  user?: { id: string } | null
  onSubscribeComplete?: () => void
  showCurrentPlan?: boolean
  compact?: boolean
}

export function SubscriptionPlansCard({ 
  user, 
  onSubscribeComplete,
  showCurrentPlan = true,
  compact = false
}: SubscriptionPlansCardProps) {
  const [subscribing, setSubscribing] = useState<Record<string, boolean>>({})
  const [subscription, setSubscription] = useState<Subscription | null>(null)
  const [loadingSubscription, setLoadingSubscription] = useState(showCurrentPlan)
  const [subscriptionPlans, setSubscriptionPlans] = useState<SubscriptionPlan[]>([])
  const [loadingPlans, setLoadingPlans] = useState(true)
  const [confirmDialog, setConfirmDialog] = useState<{
    open: boolean
    planId: string
    plan?: SubscriptionPlan
  }>({ open: false, planId: '' })
  const [paymentModal, setPaymentModal] = useState<{
    open: boolean
    clientSecret: string
    amount: number
    planId: string
    paymentIntentId: string
  }>({ open: false, clientSecret: '', amount: 0, planId: '', paymentIntentId: '' })

  useEffect(() => {
    // Ensure API client has the latest token on client side
    if (typeof window !== 'undefined') {
      apiClient.refreshTokenFromStorage()
    }

    // Fetch subscription plans
    const fetchPlans = async () => {
      try {
        const plans = await fetchSubscriptionPlans()
        setSubscriptionPlans(plans)
      } catch (error) {
        console.error('Failed to fetch subscription plans:', error)
      } finally {
        setLoadingPlans(false)
      }
    }
    fetchPlans()

    if (showCurrentPlan && user) {
      const fetchSubscription = async () => {
        try {
          const data = await apiClient.getSubscription()
          setSubscription(data)
        } catch {
          // No subscription is a valid state
          console.log('No active subscription found')
        } finally {
          setLoadingSubscription(false)
        }
      }
      fetchSubscription()
    } else {
      setLoadingSubscription(false)
    }
  }, [showCurrentPlan, user])

  const handleSubscribe = async (planId: string) => {
    if (!user) {
      toast.info('Please sign in to subscribe')
      window.location.href = '/login'
      return
    }

    const plan = subscriptionPlans.find(p => p.id === planId)
    if (!plan) return
    
    setConfirmDialog({ open: true, planId, plan })
  }

  const confirmSubscription = async () => {
    const { planId, plan } = confirmDialog
    if (!plan) return
    
    setSubscribing(prev => ({ ...prev, [planId]: true }))
    
    try {
      // Create subscription payment intent
      const paymentIntent = await apiClient.subscribe(planId)
      
      // Show Stripe payment modal
      setPaymentModal({
        open: true,
        clientSecret: paymentIntent.client_secret,
        amount: paymentIntent.amount * 100, // Convert to cents
        planId: planId,
        paymentIntentId: paymentIntent.payment_intent_id
      })
      
      // Close confirmation dialog
      setConfirmDialog({ open: false, planId: '', plan: undefined })
    } catch (error) {
      console.error('Subscription failed:', error)
      const errorMessage = error instanceof Error ? error.message : 'Failed to subscribe'
      
      // Check if it's an authentication error
      if (errorMessage.includes('fetch') || errorMessage.includes('401') || errorMessage.includes('unauthorized') || errorMessage.includes('expired')) {
        toast.error(errorMessage.includes('expired') ? errorMessage : 'Please sign in to subscribe')
        window.location.href = '/login'
      } else {
        toast.error(`Failed to create payment: ${errorMessage}`)
      }
    } finally {
      setSubscribing(prev => ({ ...prev, [planId]: false }))
      setConfirmDialog({ open: false, planId: '' })
    }
  }

  const handlePaymentSuccess = async () => {
    const { paymentIntentId } = paymentModal
    try {
      // Complete the payment to activate subscription
      await apiClient.completePayment(paymentIntentId)
      
      // Close the modal first
      setPaymentModal({ open: false, clientSecret: '', amount: 0, planId: '', paymentIntentId: '' })
      toast.success('Successfully subscribed!')
      
      // Add a small delay to ensure webhook has processed
      setTimeout(async () => {
        if (showCurrentPlan) {
          // Fetch updated subscription data
          const updatedSubscription = await apiClient.getSubscription()
          setSubscription(updatedSubscription)
        }
        
        if (onSubscribeComplete) {
          await onSubscribeComplete()
        }
      }, 2000) // 2 second delay
    } catch (error) {
      console.error('Error after payment:', error)
    }
  }

  const handlePaymentError = (error: string) => {
    console.error('Payment error:', error)
    setPaymentModal({ open: false, clientSecret: '', amount: 0, planId: '', paymentIntentId: '' })
  }

  const hasActiveSubscription = subscription?.status === 'active'

  if (loadingSubscription) {
    return (
      <Card className={compact ? "p-6" : "p-8 h-full"}>
        <div className="animate-pulse space-y-4">
          <div className="h-8 bg-gray-200 rounded w-3/4"></div>
          <div className="h-4 bg-gray-100 rounded w-1/2"></div>
          <div className="space-y-2">
            <div className="h-20 bg-gray-100 rounded"></div>
            <div className="h-20 bg-gray-100 rounded"></div>
          </div>
        </div>
      </Card>
    )
  }

  return (
    <>
      <Card className={compact ? "p-6" : "p-8 h-full"}>
        <div className="flex items-center gap-2 mb-4">
          <div className="p-2 bg-gradient-to-r from-purple-600 to-pink-600 rounded-lg">
            <SmartyCropLogo size={20} className="text-white" />
          </div>
          <h2 className="text-2xl font-bold text-gray-900">Subscription</h2>
        </div>
        
        <p className="text-gray-600 mb-6">
          Subscribe for unlimited access and premium features
        </p>

        {!compact && (
          <div className="flex items-center justify-center mb-6">
            <div className="p-3 bg-gradient-to-r from-purple-100 to-pink-100 rounded-full">
              <svg className="w-16 h-16 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
            </div>
          </div>
        )}

        <h3 className="text-center text-2xl font-bold text-gray-900 mb-4">Choose Your Plan</h3>
        <p className="text-center text-gray-600 mb-8">Get unlimited access with a subscription plan</p>

        {hasActiveSubscription && showCurrentPlan ? (
          <div className="bg-purple-50 border-2 border-purple-200 rounded-lg p-4 mb-6">
            <div className="flex items-center justify-between">
              <div>
                <h4 className="font-semibold text-purple-900">Current Plan</h4>
                <p className="text-sm text-purple-700">
                  {subscription.plan_id.includes('annual') ? 'Pro Annual' : 'Pro Monthly'}
                </p>
              </div>
              <div className="text-right">
                <p className="text-sm text-purple-600">Renews</p>
                <p className="text-sm font-semibold text-purple-900">
                  {new Date(subscription.current_period_end).toLocaleDateString()}
                </p>
              </div>
            </div>
          </div>
        ) : null}

        <div className="space-y-6">
          {loadingPlans ? (
            <div className="text-center py-8">
              <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-purple-600"></div>
              <p className="mt-2 text-gray-600">Loading plans...</p>
            </div>
          ) : subscriptionPlans.map((plan, index) => (
            <motion.div
              key={plan.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: 0.1 + index * 0.1 }}
              className="relative"
            >
              {plan.popular && (
                <div className="absolute -top-3 right-4 z-10">
                  <span className="bg-orange-500 text-white text-xs px-3 py-1 rounded-full flex items-center gap-1">
                    <Star className="w-3 h-3 fill-white" />
                    Popular
                  </span>
                </div>
              )}
              
              <Card className={`p-6 ${plan.popular ? 'border-purple-600 border-2' : ''}`}>
                <div className="flex justify-between items-start mb-4">
                  <div>
                    <h3 className="text-xl font-bold text-gray-900">{plan.name}</h3>
                    {plan.savings && (
                      <span className="inline-block mt-1 bg-green-100 text-green-700 text-xs px-2 py-1 rounded-full">
                        {plan.savings}
                      </span>
                    )}
                  </div>
                  <div className="text-right">
                    <span className="text-3xl font-bold text-purple-600">${plan.price}</span>
                    <div className="text-sm text-gray-500">{plan.period}</div>
                  </div>
                </div>

                <ul className="space-y-3 mb-6">
                  {plan.features.map((feature, i) => (
                    <li key={i} className="flex items-start gap-3">
                      <Check className="w-5 h-5 text-green-500 mt-0.5 flex-shrink-0" />
                      <span className="text-gray-700">{feature}</span>
                    </li>
                  ))}
                </ul>

                <Button 
                  onClick={() => handleSubscribe(plan.id)}
                  disabled={subscribing[plan.id] || (hasActiveSubscription && subscription?.plan_id === plan.id)}
                  className={`
                    w-full
                    ${plan.popular 
                      ? 'bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700' 
                      : 'bg-gray-600 hover:bg-gray-700'
                    }
                    text-white
                  `}
                >
                  {subscribing[plan.id] ? (
                    <div className="flex items-center gap-2">
                      <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                      Processing...
                    </div>
                  ) : hasActiveSubscription && subscription?.plan_id === plan.id ? (
                    'Current Plan'
                  ) : (
                    'Subscribe Now'
                  )}
                </Button>
              </Card>
            </motion.div>
          ))}
        </div>
      </Card>

      <ConfirmationDialog
        open={confirmDialog.open}
        onOpenChange={(open) => !open && setConfirmDialog({ open: false, planId: '' })}
        title="Confirm Subscription"
        description={confirmDialog.plan 
          ? `Subscribe to ${confirmDialog.plan.name} for ${formatCurrency(confirmDialog.plan.price)}/${confirmDialog.plan.interval}? You'll get ${confirmDialog.plan.points} points per ${confirmDialog.plan.interval}.`
          : ''
        }
        confirmText="Subscribe Now"
        cancelText="Cancel"
        onConfirm={confirmSubscription}
      />

      <PaymentModal
        open={paymentModal.open}
        onOpenChange={(open) => !open && setPaymentModal({ open: false, clientSecret: '', amount: 0, planId: '', paymentIntentId: '' })}
        clientSecret={paymentModal.clientSecret}
        amount={paymentModal.amount}
        onSuccess={handlePaymentSuccess}
        onError={handlePaymentError}
      />
    </>
  )
}