'use client'

import { useState, useEffect } from 'react'
import { User, PointsTransaction, apiClient } from '@/lib/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { usePricing, HOW_POINTS_WORK, formatCurrency } from '@/hooks/usePricing'
import { toast } from '@/lib/toast'
import { PaymentDialog } from '@/components/payment/PaymentDialog'
import { Star, ArrowDown, CreditCard, Gift, BarChart3, Coins, Activity } from 'lucide-react'

interface PointsBalanceProps {
  user: User
  onUpdate: () => void
}

export function PointsBalance({ user, onUpdate }: PointsBalanceProps) {
  const [purchasing, setPurchasing] = useState<Record<number, boolean>>({})
  const [transactions, setTransactions] = useState<PointsTransaction[]>([])
  const [loadingTransactions, setLoadingTransactions] = useState(true)
  const [paymentDialog, setPaymentDialog] = useState<{
    open: boolean
    points: number
    price: number
  }>({ open: false, points: 0, price: 0 })
  
  // Use dynamic pricing from API
  const { packages, loading: loadingPricing, error: pricingError } = usePricing()

  // Fetch recent transactions
  useEffect(() => {
    const fetchTransactions = async () => {
      try {
        const response = await apiClient.getPointsHistory()
        setTransactions(response.transactions.slice(0, 5)) // Show last 5
      } catch (error) {
        console.error('Failed to fetch transactions:', error)
      } finally {
        setLoadingTransactions(false)
      }
    }
    fetchTransactions()
  }, [user.points_balance])


  const handlePurchase = async (points: number, price: number) => {
    setPaymentDialog({ open: true, points, price })
  }

  const handlePaymentSuccess = async () => {
    // Give the backend a moment to process the payment
    await new Promise(resolve => setTimeout(resolve, 1000))
    
    // Refresh user data to get updated balance
    await onUpdate()
    
    // The PaymentDialog will handle showing success message
    setPurchasing({})
  }

  const handlePaymentClose = () => {
    setPaymentDialog({ open: false, points: 0, price: 0 })
    setPurchasing({})
  }

  return (
    <>
    <Card className="bg-gradient-to-br from-blue-50 to-indigo-50 border-blue-200 shadow-lg">
      <CardHeader>
        <CardTitle className="text-xl text-blue-900 flex items-center gap-2">
          <Coins className="h-5 w-5" />
          Points Balance
        </CardTitle>
        <div className="flex items-baseline gap-2">
          <span className="text-4xl font-bold text-blue-700">{user.points_balance}</span>
          <span className="text-lg text-blue-600">points</span>
        </div>
        <p className="text-sm text-blue-700/80">
          Use points for premium extractions without watermarks
        </p>
      </CardHeader>

      <CardContent className="space-y-6">
        {/* Purchase Options */}
        <div>
          <h4 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
            ➕ Buy More Points
          </h4>
          <div className="grid grid-cols-1 gap-3">
            {loadingPricing ? (
              <div className="animate-pulse space-y-3">
                {[1, 2, 3].map((i) => (
                  <div key={i} className="h-16 bg-gray-200 rounded-lg"></div>
                ))}
              </div>
            ) : pricingError ? (
              <div className="text-red-600 text-sm p-4 bg-red-50 rounded-lg">
                Failed to load pricing: {pricingError}
              </div>
            ) : (
              packages.map((pkg) => (
              <div key={pkg.id} className="relative">
                {pkg.popular && (
                  <span className="absolute -top-2 -right-2 z-10 bg-orange-400 text-white text-xs px-2 py-1 rounded-full font-medium flex items-center">
                    <Star className="h-3 w-3 mr-1 fill-white" />
                    Popular
                  </span>
                )}
                <Button
                  onClick={() => handlePurchase(pkg.points, pkg.price)}
                  disabled={purchasing[pkg.points]}
                  className={`
                    w-full h-auto p-4 flex items-center justify-between
                    ${pkg.popular 
                      ? 'bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-white shadow-lg' 
                      : 'bg-white hover:bg-gray-50 text-gray-900 border-2 border-gray-200 hover:border-blue-300'
                    }
                    transition-all duration-200 hover:scale-[1.02]
                  `}
                >
                  <div className="text-left">
                    <div className="font-bold text-lg">{pkg.points} points</div>
                    {pkg.savings && (
                      <div className="text-xs opacity-90">{pkg.savings}</div>
                    )}
                  </div>
                  <div className="text-right">
                    <div className="font-bold text-lg">{formatCurrency(pkg.price)}</div>
                    <div className="text-xs opacity-90">
                      {formatCurrency(pkg.perPoint)}/point
                    </div>
                  </div>
                  {purchasing[pkg.points] && (
                    <div className="absolute inset-0 flex items-center justify-center bg-black/20 rounded-lg">
                      <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-white"></div>
                    </div>
                  )}
                </Button>
              </div>
            ))
            )}
          </div>
        </div>

        {/* Points Usage Info */}
        <div className="bg-white/60 rounded-lg p-4 border border-blue-200">
          <h5 className="font-medium text-gray-900 mb-2">How Points Work</h5>
          <ul className="text-sm text-gray-700 space-y-1">
            {HOW_POINTS_WORK.map((item, index) => (
              <li key={index}>• {item}</li>
            ))}
          </ul>
        </div>

        {/* Recent Transactions */}
        {transactions.length > 0 && !loadingTransactions && (
          <div>
            <h5 className="font-medium text-gray-900 mb-3 flex items-center gap-2">
              <Activity className="h-4 w-4" />
              Recent Activity
            </h5>
            <div className="space-y-2">
              {transactions.map((transaction) => (
                <div
                  key={transaction.id}
                  className="flex items-center justify-between py-2 px-3 rounded-lg bg-white/40 hover:bg-white/60 transition-colors"
                >
                  <div className="flex items-center gap-3">
                    <div className="h-8 w-8 rounded-lg bg-gray-100 flex items-center justify-center">
                      {(() => {
                        if (transaction.type === 'purchase') return <CreditCard className="h-4 w-4 text-green-600" />
                        if (transaction.type === 'usage') return <ArrowDown className="h-4 w-4 text-red-600" />
                        if (transaction.type === 'bonus') return <Gift className="h-4 w-4 text-blue-600" />
                        return <BarChart3 className="h-4 w-4 text-gray-600" />
                      })()}
                    </div>
                    <div>
                      <p className="text-sm font-medium">
                        {transaction.description || transaction.type}
                      </p>
                      <p className="text-xs text-gray-600">
                        {new Date(transaction.created_at).toLocaleDateString()}
                      </p>
                    </div>
                  </div>
                  <div className="text-right">
                    <p className={`text-sm font-semibold ${
                      transaction.amount > 0 ? 'text-green-600' : 'text-red-600'
                    }`}>
                      {transaction.amount > 0 ? '+' : ''}{transaction.amount}
                    </p>
                    <p className="text-xs text-gray-600">
                      Balance: {transaction.balance_after}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Low Balance Warning */}
        {user.points_balance < 3 && (
          <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
            <div className="flex items-center gap-2 text-yellow-800">
              <span className="text-lg">⚠️</span>
              <div>
                <p className="font-medium">Low Point Balance</p>
                <p className="text-sm">Consider purchasing more points for uninterrupted access</p>
              </div>
            </div>
          </div>
        )}
      </CardContent>
    </Card>

    {/* Payment Dialog */}
    <PaymentDialog
      open={paymentDialog.open}
      onClose={handlePaymentClose}
      points={paymentDialog.points}
      price={paymentDialog.price}
      onSuccess={handlePaymentSuccess}
    />
    </>
  )
}