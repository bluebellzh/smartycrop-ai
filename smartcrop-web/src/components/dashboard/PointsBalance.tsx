'use client'

import { useState } from 'react'
import { User } from '@/lib/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'

interface PointsBalanceProps {
  user: User
  onUpdate: () => void
}

const POINTS_PACKAGES = [
  { points: 10, price: 1.00, popular: false },
  { points: 50, price: 5.00, popular: true },
  { points: 100, price: 9.00, popular: false, savings: '10% off' },
] as const

export function PointsBalance({ user, onUpdate }: PointsBalanceProps) {
  const [purchasing, setPurchasing] = useState<Record<number, boolean>>({})

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(amount)
  }

  const handlePurchase = async (points: number, price: number) => {
    setPurchasing(prev => ({ ...prev, [points]: true }))
    
    try {
      // Mock purchase for demo
      const confirmed = confirm(
        `Purchase ${points} points for ${formatCurrency(price)}?\n\n` +
        `Your balance will be: ${user.points_balance + points} points`
      )
      
      if (confirmed) {
        // TODO: Integrate with actual payment API
        alert('Payment functionality will be integrated with backend API')
        onUpdate()
      }
    } catch (error) {
      console.error('Purchase failed:', error)
    } finally {
      setPurchasing(prev => ({ ...prev, [points]: false }))
    }
  }

  return (
    <Card className="bg-gradient-to-br from-blue-50 to-indigo-50 border-blue-200 shadow-lg">
      <CardHeader>
        <CardTitle className="text-xl text-blue-900 flex items-center gap-2">
          💳 Points Balance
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
            {POINTS_PACKAGES.map((pkg) => (
              <div key={pkg.points} className="relative">
                {pkg.popular && (
                  <span className="absolute -top-2 -right-2 z-10 bg-orange-400 text-white text-xs px-2 py-1 rounded-full font-medium">
                    ⭐ Popular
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
                      {formatCurrency(pkg.price / pkg.points)}/point
                    </div>
                  </div>
                  {purchasing[pkg.points] && (
                    <div className="absolute inset-0 flex items-center justify-center bg-black/20 rounded-lg">
                      <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-white"></div>
                    </div>
                  )}
                </Button>
              </div>
            ))}
          </div>
        </div>

        {/* Points Usage Info */}
        <div className="bg-white/60 rounded-lg p-4 border border-blue-200">
          <h5 className="font-medium text-gray-900 mb-2">How Points Work</h5>
          <ul className="text-sm text-gray-700 space-y-1">
            <li>• 1 point = 1 watermark-free extraction</li>
            <li>• Points never expire</li>
            <li>• Get 3 free points when you sign up</li>
            <li>• Anonymous users get watermarked results for free</li>
          </ul>
        </div>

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
  )
}