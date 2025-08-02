'use client'

import { useState, useEffect } from 'react'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import { ConfirmationDialog } from '@/components/ui/confirmation-dialog'
import { formatCurrency } from '@/lib/pricing-config'
import { fetchPointsPackages, fetchPricingConfig, type PointsPackage, type PricingConfig } from '@/lib/pricing-api'
import { apiClient } from '@/lib/api'
import { toast } from '@/lib/toast'
import { motion } from 'framer-motion'
import { Coins, Star } from 'lucide-react'
import { PaymentModal } from '@/components/payment/PaymentModal'

interface PointsPackagesCardProps {
  user?: { points_balance: number } | null
  onPurchaseComplete?: () => void
  showBalance?: boolean
  compact?: boolean
}

export function PointsPackagesCard({ 
  user, 
  onPurchaseComplete,
  showBalance = true,
  compact = false
}: PointsPackagesCardProps) {
  const [selectedPoints, setSelectedPoints] = useState(50)
  const [purchasing, setPurchasing] = useState<Record<number, boolean>>({})
  const [confirmDialog, setConfirmDialog] = useState<{
    open: boolean
    points: number
    price: number
  }>({ open: false, points: 0, price: 0 })
  const [paymentModal, setPaymentModal] = useState<{
    open: boolean
    clientSecret: string
    amount: number
    points: number
  }>({ open: false, clientSecret: '', amount: 0, points: 0 })
  const [pointsPackages, setPointsPackages] = useState<PointsPackage[]>([])
  const [pricingConfig, setPricingConfig] = useState<PricingConfig | null>(null)
  const [loadingPricing, setLoadingPricing] = useState(true)

  // Ensure API client has the latest token on client side
  useEffect(() => {
    if (typeof window !== 'undefined') {
      apiClient.refreshTokenFromStorage()
    }
  }, [user])

  // Fetch pricing data from API
  useEffect(() => {
    const fetchPricingData = async () => {
      try {
        setLoadingPricing(true)
        const [packages, config] = await Promise.all([
          fetchPointsPackages(),
          fetchPricingConfig()
        ])
        setPointsPackages(packages)
        setPricingConfig(config)
      } catch (error) {
        console.error('Failed to fetch pricing data:', error)
      } finally {
        setLoadingPricing(false)
      }
    }

    fetchPricingData()
  }, [])

  const handlePurchase = (points: number, price: number) => {
    if (!user) {
      toast.info('Please sign in to purchase points')
      window.location.href = '/login'
      return
    }
    setConfirmDialog({ open: true, points, price })
  }

  const confirmPurchase = async () => {
    const { points, price } = confirmDialog
    setPurchasing(prev => ({ ...prev, [points]: true }))
    
    try {
      // Debug: Check current token
      const currentToken = typeof window !== 'undefined' ? localStorage.getItem('access_token') : null
      console.log('Purchase attempt - Token check:', {
        hasToken: !!currentToken,
        tokenLength: currentToken?.length || 0,
        user: user
      })
      
      // Create payment intent
      const paymentIntent = await apiClient.purchasePoints(points)
      
      // Show Stripe payment modal
      setPaymentModal({
        open: true,
        clientSecret: paymentIntent.client_secret,
        amount: price * 100, // Convert to cents
        points: points
      })
      
      // Close confirmation dialog
      setConfirmDialog({ open: false, points: 0, price: 0 })
    } catch (error) {
      console.error('Purchase failed:', error)
      const errorMessage = error instanceof Error ? error.message : 'Failed to purchase points'
      
      // Check if it's an authentication error
      if (errorMessage.includes('fetch') || errorMessage.includes('401') || errorMessage.includes('unauthorized') || errorMessage.includes('expired')) {
        toast.error(errorMessage.includes('expired') ? errorMessage : 'Please sign in to purchase points')
        window.location.href = '/login'
      } else {
        toast.error(`Failed to create payment: ${errorMessage}`)
      }
    } finally {
      setPurchasing(prev => ({ ...prev, [points]: false }))
    }
  }

  const handlePaymentSuccess = async () => {
    const { points } = paymentModal
    try {
      // Close the modal first
      setPaymentModal({ open: false, clientSecret: '', amount: 0, points: 0 })
      toast.success(`Successfully purchased ${points} points!`)
      
      // Add a small delay to ensure webhook has processed
      // This gives the backend time to update the user's points
      setTimeout(async () => {
        if (onPurchaseComplete) {
          await onPurchaseComplete()
        }
      }, 2000) // 2 second delay
    } catch (error) {
      console.error('Error after payment:', error)
    }
  }

  const handlePaymentError = (error: string) => {
    console.error('Payment error:', error)
    setPaymentModal({ open: false, clientSecret: '', amount: 0, points: 0 })
  }

  return (
    <>
      <Card className={compact ? "p-6" : "p-8 h-full"}>
        <div className="flex items-center gap-2 mb-4">
          <div className="p-2 bg-gradient-to-r from-indigo-600 to-purple-600 rounded-lg">
            <Coins className="w-5 h-5 text-white" />
          </div>
          <h2 className="text-2xl font-bold text-gray-900">Points Balance</h2>
        </div>
        
        {showBalance && user && (
          <div className="flex items-baseline gap-2 mb-4">
            <span className="text-4xl font-bold text-blue-700">{user.points_balance}</span>
            <span className="text-lg text-blue-600">points</span>
          </div>
        )}
        
        <p className="text-gray-600 mb-6">
          Use points for premium extractions without watermarks
        </p>

        <Button 
          variant="outline" 
          className="w-full mb-6 border-purple-600 text-purple-600 hover:bg-purple-50"
        >
          <span className="text-lg font-semibold">+ Buy More Points</span>
        </Button>

        <div className="space-y-3 mb-8">
          {loadingPricing ? (
            // Loading skeleton
            Array.from({ length: 3 }).map((_, i) => (
              <div key={i} className="p-4 rounded-lg border-2 border-gray-200">
                <div className="animate-pulse">
                  <div className="h-6 bg-gray-200 rounded w-3/4 mb-2"></div>
                  <div className="h-4 bg-gray-100 rounded w-1/2"></div>
                </div>
              </div>
            ))
          ) : (
            pointsPackages.map((pkg) => (
            <motion.div
              key={pkg.points}
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              className={`relative p-4 rounded-lg border-2 cursor-pointer transition-all ${
                selectedPoints === pkg.points
                  ? 'border-purple-600 bg-purple-50'
                  : 'border-gray-200 hover:border-purple-300'
              }`}
              onClick={() => {
                setSelectedPoints(pkg.points)
                handlePurchase(pkg.points, pkg.price)
              }}
            >
              {pkg.popular && (
                <span className="absolute -top-3 right-4 bg-orange-500 text-white text-xs px-3 py-1 rounded-full flex items-center gap-1">
                  <Star className="w-3 h-3 fill-white" />
                  Popular
                </span>
              )}
              <div className="flex justify-between items-center">
                <div>
                  <span className="text-xl font-bold text-gray-900">{pkg.points} points</span>
                  {pkg.id === 'large' && (
                    <span className="ml-2 text-sm text-green-600 font-medium">
                      {Math.round((1 - (pkg.price / pkg.points) / (pointsPackages[0]?.price / pointsPackages[0]?.points || 1)) * 100)}% off
                    </span>
                  )}
                </div>
                <div className="text-right">
                  <span className="text-2xl font-bold text-gray-900">{formatCurrency(pkg.price)}</span>
                </div>
              </div>
              {purchasing[pkg.points] && (
                <div className="absolute inset-0 flex items-center justify-center bg-black/20 rounded-lg">
                  <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-purple-600"></div>
                </div>
              )}
            </motion.div>
          ))
          )}
        </div>

        <div className="bg-gray-50 rounded-lg p-6">
          <h3 className="font-semibold text-gray-900 mb-3">How Points Work</h3>
          <ul className="space-y-2 text-sm text-gray-600">
            {(pricingConfig?.how_points_work || [
              '1 point = 1 watermark-free extraction',
              'Points never expire',
              `Get ${pricingConfig?.free_points_signup || 10} free points when you sign up`,
              'Anonymous users get watermarked results for free'
            ]).map((item, index) => (
              <li key={index} className="flex items-start gap-2">
                <span className="text-purple-600 mt-0.5">•</span>
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </div>
      </Card>

      <ConfirmationDialog
        open={confirmDialog.open}
        onOpenChange={(open) => !open && setConfirmDialog({ open: false, points: 0, price: 0 })}
        title="Confirm Purchase"
        description={`Purchase ${confirmDialog.points} points for ${formatCurrency(confirmDialog.price)}?${user ? ` Your balance will be: ${user.points_balance + confirmDialog.points} points` : ''}`}
        confirmText="Purchase"
        cancelText="Cancel"
        onConfirm={confirmPurchase}
      />

      <PaymentModal
        open={paymentModal.open}
        onOpenChange={(open) => !open && setPaymentModal({ open: false, clientSecret: '', amount: 0, points: 0 })}
        clientSecret={paymentModal.clientSecret}
        amount={paymentModal.amount}
        currency="USD"
        title="Complete Your Purchase"
        description={`Purchasing ${paymentModal.points} points`}
        onSuccess={handlePaymentSuccess}
        onError={handlePaymentError}
      />
    </>
  )
}