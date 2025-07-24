'use client'

import { useState } from 'react'
import { User } from '@/lib/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'

interface SubscriptionManagementProps {
  user: User
  onUpdate: () => void
}

const SUBSCRIPTION_PLANS = [
  {
    id: 'monthly_40',
    name: 'Pro Monthly',
    price: 9.99,
    points: 40,
    interval: 'month',
    popular: true,
    features: [
      '40 points per month',
      'Premium extraction quality',
      'Priority processing',
      'Email support',
    ],
  },
  {
    id: 'annual_400',
    name: 'Pro Annual',
    price: 99.99,
    points: 400,
    interval: 'year',
    popular: false,
    savings: 'Save 17%',
    features: [
      '400 points per year',
      'Premium extraction quality',
      'Priority processing',
      'Priority email support',
      'Early access to new features',
    ],
  },
] as const

export function SubscriptionManagement({ user, onUpdate }: SubscriptionManagementProps) {
  const [subscribing, setSubscribing] = useState<Record<string, boolean>>({})

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(amount)
  }

  const handleSubscribe = async (planId: string) => {
    setSubscribing(prev => ({ ...prev, [planId]: true }))
    
    try {
      const plan = SUBSCRIPTION_PLANS.find(p => p.id === planId)
      if (!plan) return

      const confirmed = confirm(
        `Subscribe to ${plan.name} for ${formatCurrency(plan.price)}/${plan.interval}?\n\n` +
        `You'll get ${plan.points} points per ${plan.interval}.`
      )
      
      if (confirmed) {
        // TODO: Integrate with actual subscription API
        alert('Subscription functionality will be integrated with backend API')
        onUpdate()
      }
    } catch (error) {
      console.error('Subscription failed:', error)
    } finally {
      setSubscribing(prev => ({ ...prev, [planId]: false }))
    }
  }

  // Mock subscription data - in real app this would come from user object
  const hasSubscription = false // user.subscription?.status === 'active'

  return (
    <Card className="bg-gradient-to-br from-purple-50 to-pink-50 border-purple-200 shadow-lg">
      <CardHeader>
        <CardTitle className="text-xl text-purple-900 flex items-center gap-2">
          👑 Subscription
        </CardTitle>
        {hasSubscription ? (
          <div>
            <p className="text-purple-700">Pro Plan Active</p>
            <p className="text-sm text-purple-600">Next billing: March 15, 2024</p>
          </div>
        ) : (
          <p className="text-purple-700">
            Subscribe for unlimited access and premium features
          </p>
        )}
      </CardHeader>

      <CardContent className="space-y-6">
        {hasSubscription ? (
          // Active Subscription View
          <div className="space-y-4">
            <div className="bg-white/60 rounded-lg p-4 border border-purple-200">
              <div className="flex items-center justify-between mb-2">
                <span className="font-medium text-gray-900">Points this month</span>
                <span className="text-sm text-gray-600">32 / 40</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div 
                  className="bg-gradient-to-r from-purple-500 to-pink-500 h-2 rounded-full"
                  style={{ width: '80%' }}
                ></div>
              </div>
              <p className="text-xs text-gray-600 mt-1">8 points remaining</p>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <Button
                variant="outline"
                className="h-auto p-4 border-2 border-purple-200 hover:border-purple-300 hover:bg-purple-50"
              >
                <div className="text-center">
                  <div className="font-medium">Manage</div>
                  <div className="text-xs text-gray-600">Billing & Plan</div>
                </div>
              </Button>
              <Button
                variant="outline"
                className="h-auto p-4 border-2 border-red-200 hover:border-red-300 hover:bg-red-50 text-red-700"
              >
                <div className="text-center">
                  <div className="font-medium">Cancel</div>
                  <div className="text-xs text-red-600">End subscription</div>
                </div>
              </Button>
            </div>
          </div>
        ) : (
          // No Subscription - Show Plans
          <div className="space-y-4">
            <div className="text-center py-4">
              <div className="text-4xl mb-2">⚡</div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">Choose Your Plan</h3>
              <p className="text-gray-600 text-sm">
                Get unlimited access with a subscription plan
              </p>
            </div>

            <div className="space-y-3">
              {SUBSCRIPTION_PLANS.map((plan) => (
                <div key={plan.id} className="relative">
                  {plan.popular && (
                    <span className="absolute -top-2 -right-2 z-10 bg-orange-400 text-white text-xs px-2 py-1 rounded-full font-medium">
                      ⭐ Popular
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

        {/* Subscription Benefits */}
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
  )
}