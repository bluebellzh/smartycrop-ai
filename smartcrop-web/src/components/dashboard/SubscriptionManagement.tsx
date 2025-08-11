'use client'

import { useState, useEffect } from 'react'
import { User, Subscription, apiClient } from '@/lib/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { fetchSubscriptionPlans, formatCurrency, type SubscriptionPlan } from '@/lib/pricing-api'
import { toast } from '@/lib/toast'
import { ConfirmationDialog } from '@/components/ui/confirmation-dialog'
import { Crown, Star, Zap } from 'lucide-react'

interface SubscriptionManagementProps {
  user: User
  onUpdate: () => void
}

export function SubscriptionManagement({ onUpdate }: SubscriptionManagementProps) {
  const [subscribing, setSubscribing] = useState<Record<string, boolean>>({})
  const [subscription, setSubscription] = useState<Subscription | null>(null)
  const [loadingSubscription, setLoadingSubscription] = useState(true)
  const [subscriptionPlans, setSubscriptionPlans] = useState<SubscriptionPlan[]>([])
  const [loadingPlans, setLoadingPlans] = useState(true)
  const [confirmDialog, setConfirmDialog] = useState<{
    open: boolean
    planId: string
    plan?: SubscriptionPlan
  }>({ open: false, planId: '' })
  
  const [cancelDialog, setCancelDialog] = useState(false)
  const [managingSubscription, setManagingSubscription] = useState(false)

  useEffect(() => {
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
  }, [])


  const handleSubscribe = async (planId: string) => {
    const plan = subscriptionPlans.find(p => p.id === planId)
    if (!plan) return
    
    setConfirmDialog({ open: true, planId, plan })
  }

  const confirmSubscription = async () => {
    const { planId, plan } = confirmDialog
    if (!plan) return
    
    setSubscribing(prev => ({ ...prev, [planId]: true }))
    
    try {
      // Create subscription
      const paymentIntent = await apiClient.subscribe(planId)
      
      // For demo purposes, immediately complete the payment
      await apiClient.completePayment(paymentIntent.payment_intent_id)
      
      toast.success('Successfully subscribed!')
      
      // Fetch updated subscription data
      const updatedSubscription = await apiClient.getSubscription()
      setSubscription(updatedSubscription)
      
      // Refresh user data
      onUpdate()
    } catch (error) {
      console.error('Subscription failed:', error)
      toast.error(`Failed to subscribe: ${error instanceof Error ? error.message : 'Unknown error'}`)
    } finally {
      setSubscribing(prev => ({ ...prev, [planId]: false }))
      setConfirmDialog({ open: false, planId: '' })
    }
  }

  const handleCancelSubscription = async () => {
    if (!subscription) return
    setCancelDialog(true)
  }

  const confirmCancellation = async () => {
    try {
      await apiClient.cancelSubscription()
      
      // Fetch updated subscription data
      const updatedSubscription = await apiClient.getSubscription()
      setSubscription(updatedSubscription)
      
      toast.success('Subscription cancelled successfully')
      onUpdate()
    } catch (error) {
      toast.error(`Failed to cancel subscription: ${error instanceof Error ? error.message : 'Unknown error'}`)
    } finally {
      setCancelDialog(false)
    }
  }

  const handleManageSubscription = async () => {
    setManagingSubscription(true)
    try {
      // For now, show a message about billing portal
      // In a real app, this would redirect to Stripe billing portal
      toast.info('Billing portal functionality will be implemented with Stripe integration')
      
      // Stripe billing portal integration placeholder
      // const { url } = await apiClient.createBillingPortalSession()
      // window.open(url, '_blank')
    } catch (error) {
      toast.error(`Failed to open billing portal: ${error instanceof Error ? error.message : 'Unknown error'}`)
    } finally {
      setManagingSubscription(false)
    }
  }

  const hasSubscription = subscription?.status === 'active'
  const pointsPercentage = subscription 
    ? (subscription.points_remaining / subscription.points_per_period) * 100
    : 0

  if (loadingSubscription) {
    return (
      <Card className="bg-gradient-to-br from-purple-50 to-pink-50 border-purple-200 shadow-lg">
        <CardHeader>
          <CardTitle className="text-xl text-purple-900 flex items-center gap-2">
            <Crown className="h-5 w-5" />
            Subscription
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="animate-pulse space-y-4">
            <div className="h-4 bg-purple-200 rounded w-3/4"></div>
            <div className="h-2 bg-purple-100 rounded-full"></div>
            <div className="h-10 bg-purple-200 rounded"></div>
          </div>
        </CardContent>
      </Card>
    )
  }

  return (
    <div>
      <Card className="bg-gradient-to-br from-purple-50 to-pink-50 border-purple-200 shadow-lg">
        <CardHeader>
          <CardTitle className="text-xl text-purple-900 flex items-center gap-2">
            <Crown className="h-5 w-5" />
            Subscription
          </CardTitle>
          {hasSubscription ? (
            <div>
              <p className="text-purple-700">Pro Plan Active</p>
              <p className="text-sm text-purple-600">Next billing: {new Date(subscription?.current_period_end || '').toLocaleDateString('en-US', {
                year: 'numeric',
                month: 'long',
                day: 'numeric'
              })}</p>
            </div>
          ) : (
            <p className="text-purple-700">
              Subscribe for unlimited access and premium features
            </p>
          )}
        </CardHeader>

        <CardContent className="space-y-6">
          {hasSubscription ? (
            <div className="space-y-4">
              <div className="bg-white/60 rounded-lg p-4 border border-purple-200">
                <div className="flex items-center justify-between mb-2">
                  <span className="font-medium text-gray-900">
                    Points this {subscription?.plan_id.includes('annual') ? 'year' : 'month'}
                  </span>
                  <span className="text-sm text-gray-600">
                    {subscription?.points_remaining} / {subscription?.points_per_period}
                  </span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-gradient-to-r from-purple-500 to-pink-500 h-2 rounded-full"
                    style={{ width: `${pointsPercentage}%` }}
                  />
                </div>
                <p className="text-xs text-gray-600 mt-1">
                  {subscription?.points_remaining} points remaining
                </p>
                <div className="mt-3 flex items-center justify-between text-xs text-gray-600">
                  <span>Status: <span className="font-medium text-purple-700">{subscription?.status}</span></span>
                  <span>Renews: {new Date(subscription?.current_period_end || '').toLocaleDateString()}</span>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <Button
                  variant="outline"
                  className="h-auto p-4 border-2 border-purple-200 hover:border-purple-300 hover:bg-purple-50"
                  onClick={handleManageSubscription}
                  disabled={managingSubscription}
                >
                  <div className="text-center">
                    <div className="font-medium">
                      {managingSubscription ? (
                        <div className="flex items-center gap-2">
                          <div className="animate-spin rounded-full h-3 w-3 border-b-2 border-purple-600"></div>
                          Opening...
                        </div>
                      ) : (
                        'Manage'
                      )}
                    </div>
                    <div className="text-xs text-gray-600">Billing & Plan</div>
                  </div>
                </Button>
                <Button
                  variant="outline"
                  className="h-auto p-4 border-2 border-red-200 hover:border-red-300 hover:bg-red-50 text-red-700"
                  onClick={handleCancelSubscription}
                >
                  <div className="text-center">
                    <div className="font-medium">Cancel</div>
                    <div className="text-xs text-red-600">End subscription</div>
                  </div>
                </Button>
              </div>
            </div>
          ) : (
            <div className="space-y-4">
              <div className="text-center py-4">
                <Zap className="h-12 w-12 text-indigo-600 mx-auto mb-2" />
                <h3 className="text-lg font-semibold text-gray-900 mb-2">Choose Your Plan</h3>
                <p className="text-gray-600 text-sm">
                  Get unlimited access with a subscription plan
                </p>
              </div>

              <div className="space-y-3">
                {loadingPlans ? (
                  <div className="text-center py-8">
                    <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-purple-600"></div>
                    <p className="mt-2 text-gray-600">Loading plans...</p>
                  </div>
                ) : subscriptionPlans.map((plan) => (
                  <div key={plan.id} className="relative">
                    {plan.popular && (
                      <span className="absolute -top-2 -right-2 z-10 bg-orange-400 text-white text-xs px-2 py-1 rounded-full font-medium">
                        <Star className="h-3 w-3 mr-1" />
                        Popular
                      </span>
                    )}
                    <Card className={`
                      transition-all duration-200 hover:shadow-lg hover:scale-[1.02]
                      ${plan.popular ? 'ring-2 ring-purple-300 shadow-lg' : 'border-2 border-gray-200'}
                    `}>
                      <CardContent className="p-4">
                        <div className="flex items-center justify-between mb-3">
                          <div>
                            <h4 className="font-bold text-lg text-gray-900">{plan.name}</h4>
                            {plan.savings && (
                              <span className="text-xs bg-green-100 text-green-800 px-2 py-1 rounded-full">
                                {plan.savings}
                              </span>
                            )}
                          </div>
                          <div className="text-right">
                            <div className="text-2xl font-bold text-purple-700">
                              {formatCurrency(plan.price)}
                            </div>
                            <div className="text-sm text-gray-600">per {plan.interval}</div>
                          </div>
                        </div>

                        <ul className="text-sm text-gray-700 space-y-1 mb-4">
                          {plan.features.map((feature, index) => (
                            <li key={index} className="flex items-center gap-2">
                              <span className="text-green-600">✓</span>
                              <span>{feature}</span>
                            </li>
                          ))}
                        </ul>

                        <Button
                          onClick={() => handleSubscribe(plan.id)}
                          disabled={subscribing[plan.id]}
                          className={`
                            w-full relative
                            ${plan.popular 
                              ? 'bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700' 
                              : 'bg-gray-600 hover:bg-gray-700'
                            }
                          `}
                        >
                          {subscribing[plan.id] ? (
                            <div className="flex items-center gap-2">
                              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                              Processing...
                            </div>
                          ) : (
                            'Subscribe Now'
                          )}
                        </Button>
                      </CardContent>
                    </Card>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div className="bg-white/60 rounded-lg p-4 border border-purple-200">
            <h5 className="font-medium text-gray-900 mb-2">Subscription Benefits</h5>
            <ul className="text-sm text-gray-700 space-y-1">
              <li>• Regular point allocation</li>
              <li>• Priority processing queue</li>
              <li>• Premium extraction algorithms</li>
              <li>• Cancel anytime</li>
            </ul>
          </div>
        </CardContent>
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

      <ConfirmationDialog
        open={cancelDialog}
        onOpenChange={setCancelDialog}
        title="Cancel Subscription"
        description="Are you sure you want to cancel your subscription? Your subscription will remain active until the end of the current billing period."
        confirmText="Yes, Cancel Subscription"
        cancelText="Keep Subscription"
        onConfirm={confirmCancellation}
        variant="destructive"
      />
    </div>
  )
}