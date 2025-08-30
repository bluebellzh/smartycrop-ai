'use client'

import { useState, useEffect } from 'react'
import { User, Subscription, apiClient } from '@/lib/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { toast } from '@/lib/toast'
import { ConfirmationDialog } from '@/components/ui/confirmation-dialog'
import { Crown } from 'lucide-react'
import { SubscriptionPlansCard } from '@/components/shared/pricing/SubscriptionPlansCard'

interface SubscriptionManagementProps {
  user: User
  onUpdate: () => void
}

export function SubscriptionManagement({ user, onUpdate }: SubscriptionManagementProps) {
  const [subscription, setSubscription] = useState<Subscription | null>(null)
  const [loadingSubscription, setLoadingSubscription] = useState(true)
  const [cancelDialog, setCancelDialog] = useState(false)
  const [cancelling, setCancelling] = useState(false)

  useEffect(() => {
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


  const handleCancelSubscription = async () => {
    if (!subscription) return
    setCancelDialog(true)
  }

  const confirmCancellation = async () => {
    setCancelling(true)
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
      setCancelling(false)
      setCancelDialog(false)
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

  // If no active subscription, use the SubscriptionPlansCard component
  if (!hasSubscription) {
    return (
      <SubscriptionPlansCard 
        user={user}
        onSubscribeComplete={onUpdate}
        showCurrentPlan={false}
        compact={false}
      />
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

            <Button
              variant="outline"
              className="w-full h-auto p-4 border-2 border-red-200 hover:border-red-300 hover:bg-red-50 text-red-700"
              onClick={handleCancelSubscription}
              disabled={cancelling}
            >
              <div className="text-center">
                <div className="font-medium">
                  {cancelling ? (
                    <div className="flex items-center gap-2">
                      <div className="animate-spin rounded-full h-3 w-3 border-b-2 border-red-600"></div>
                      Cancelling...
                    </div>
                  ) : (
                    'Cancel Subscription'
                  )}
                </div>
                <div className="text-xs text-red-600">End subscription at period end</div>
              </div>
            </Button>
          </div>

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