'use client'

import { useState, useEffect } from 'react'
import { User, UsageStats as UsageStatsData, apiClient } from '@/lib/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Target, Calendar, Star, Diamond, CheckCircle, Zap, CreditCard, Tag, BarChart3, TrendingUp } from 'lucide-react'

interface UsageStatsProps {
  user: User
  detailed?: boolean
}

export function UsageStats({ user, detailed = false }: UsageStatsProps) {
  const [stats, setStats] = useState<UsageStatsData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const fetchStats = async () => {
      try {
        setLoading(true)
        setError(null)
        const data = await apiClient.getUsageStats()
        setStats(data)
      } catch (error: any) {
        console.error('Failed to fetch usage stats:', error)
        setError(error.message || 'Failed to load usage statistics')
      } finally {
        setLoading(false)
      }
    }
    
    fetchStats()
  }, [])

  // Derived stats for display
  const enrichedStats = stats ? {
    ...stats,
    favorite_mode: 'Portrait Removal', // TODO: Calculate from actual usage
    success_rate: 96.8, // TODO: Calculate from actual data
    avg_processing_time: 2.3, // TODO: Get from backend
  } : null

  const StatCard = ({ title, value, subtitle, icon: Icon }: {
    title: string
    value: string | number
    subtitle?: string
    icon: React.ComponentType<{ className?: string }>
  }) => (
    <div className="bg-white/80 rounded-lg p-4 border border-gray-200 hover:shadow-md transition-shadow">
      <div className="flex items-center justify-between mb-2">
        <span className="text-sm font-medium text-gray-700">{title}</span>
        <Icon className="h-5 w-5 text-indigo-600" />
      </div>
      <div className="text-2xl font-bold text-gray-900">{value}</div>
      {subtitle && (
        <div className="text-xs text-gray-600 mt-1">{subtitle}</div>
      )}
    </div>
  )

  if (loading) {
    return (
      <Card className="bg-gradient-to-br from-green-50 to-emerald-50 border-green-200 shadow-lg">
        <CardHeader>
          <CardTitle className="text-xl text-green-900 flex items-center gap-2">
            <BarChart3 className="h-5 w-5" />
            {detailed ? 'Detailed Usage Statistics' : 'Quick Stats'}
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className={`grid ${detailed ? 'grid-cols-1 md:grid-cols-2 lg:grid-cols-4' : 'grid-cols-2 lg:grid-cols-4'} gap-4`}>
            {[1, 2, 3, 4].map((i) => (
              <div key={i} className="bg-white/80 rounded-lg p-4 border border-gray-200">
                <div className="animate-pulse">
                  <div className="h-4 bg-gray-200 rounded w-20 mb-2"></div>
                  <div className="h-8 bg-gray-200 rounded w-16"></div>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    )
  }

  if (error || !enrichedStats) {
    return (
      <Card className="bg-gradient-to-br from-green-50 to-emerald-50 border-green-200 shadow-lg">
        <CardHeader>
          <CardTitle className="text-xl text-green-900 flex items-center gap-2">
            <BarChart3 className="h-5 w-5" />
            {detailed ? 'Detailed Usage Statistics' : 'Quick Stats'}
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8">
            <span className="text-4xl">📊</span>
            <p className="text-gray-600 mt-2">{error || 'No usage data available'}</p>
          </div>
        </CardContent>
      </Card>
    )
  }

  if (!detailed) {
    // Quick stats for overview
    return (
      <Card className="bg-gradient-to-br from-green-50 to-emerald-50 border-green-200 shadow-lg">
        <CardHeader>
          <CardTitle className="text-xl text-green-900 flex items-center gap-2">
            <BarChart3 className="h-5 w-5" />
            Quick Stats
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <StatCard
              title="Total Extractions"
              value={enrichedStats.total_extractions}
              icon={Target}
            />
            <StatCard
              title="Points Used"
              value={enrichedStats.points_used}
              icon={Diamond}
            />
            <StatCard
              title="This Month"
              value={enrichedStats.extractions_this_month}
              subtitle="extractions"
              icon={Calendar}
            />
            <StatCard
              title="Success Rate"
              value={`${enrichedStats.success_rate}%`}
              icon={CheckCircle}
            />
          </div>
        </CardContent>
      </Card>
    )
  }

  // Detailed stats view
  return (
    <div className="space-y-6">
      <Card className="bg-gradient-to-br from-green-50 to-emerald-50 border-green-200 shadow-lg">
        <CardHeader>
          <CardTitle className="text-2xl text-green-900 flex items-center gap-2">
            <BarChart3 className="h-6 w-6" />
            Detailed Usage Statistics
          </CardTitle>
          <p className="text-green-700">Your SmartCrop AI usage overview</p>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <StatCard
              title="Total Extractions"
              value={enrichedStats.total_extractions}
              subtitle="All time"
              icon={Target}
            />
            <StatCard
              title="Points Used"
              value={enrichedStats.points_used}
              subtitle="Total spent"
              icon={Diamond}
            />
            <StatCard
              title="This Month"
              value={enrichedStats.extractions_this_month}
              subtitle="extractions"
              icon={Calendar}
            />
            <StatCard
              title="Points This Month"
              value={enrichedStats.points_used_this_month}
              subtitle="spent"
              icon={CreditCard}
            />
            <StatCard
              title="Watermarked"
              value={enrichedStats.watermarked_extractions}
              subtitle="free extractions"
              icon={Tag}
            />
            <StatCard
              title="Success Rate"
              value={`${enrichedStats.success_rate}%`}
              subtitle="successful extractions"
              icon={CheckCircle}
            />
            <StatCard
              title="Avg Processing"
              value={`${enrichedStats.avg_processing_time}s`}
              subtitle="per extraction"
              icon={Zap}
            />
            <StatCard
              title="Favorite Mode"
              value={enrichedStats.favorite_mode}
              subtitle="most used"
              icon={Star}
            />
          </div>
        </CardContent>
      </Card>

      {/* Usage Trends */}
      <Card>
        <CardHeader>
          <CardTitle className="text-xl flex items-center gap-2">
            <TrendingUp className="h-5 w-5" />
            Usage Trends
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <div className="bg-gray-50 rounded-lg p-4">
              <h4 className="font-medium text-gray-900 mb-2">Mode Preferences</h4>
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-700">Portrait Removal</span>
                  <div className="flex items-center gap-2">
                    <div className="w-32 bg-gray-200 rounded-full h-2">
                      <div className="bg-blue-500 h-2 rounded-full" style={{ width: '65%' }}></div>
                    </div>
                    <span className="text-sm font-medium text-gray-900">65%</span>
                  </div>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-700">Icon Extraction</span>
                  <div className="flex items-center gap-2">
                    <div className="w-32 bg-gray-200 rounded-full h-2">
                      <div className="bg-green-500 h-2 rounded-full" style={{ width: '25%' }}></div>
                    </div>
                    <span className="text-sm font-medium text-gray-900">25%</span>
                  </div>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-700">Object Segmentation</span>
                  <div className="flex items-center gap-2">
                    <div className="w-32 bg-gray-200 rounded-full h-2">
                      <div className="bg-purple-500 h-2 rounded-full" style={{ width: '10%' }}></div>
                    </div>
                    <span className="text-sm font-medium text-gray-900">10%</span>
                  </div>
                </div>
              </div>
            </div>

            <div className="bg-gray-50 rounded-lg p-4">
              <h4 className="font-medium text-gray-900 mb-2">Processing Quality Distribution</h4>
              <div className="grid grid-cols-3 gap-4 text-center">
                <div>
                  <div className="text-2xl font-bold text-green-600">96.8%</div>
                  <div className="text-xs text-gray-600">Excellent</div>
                </div>
                <div>
                  <div className="text-2xl font-bold text-yellow-600">2.4%</div>
                  <div className="text-xs text-gray-600">Good</div>
                </div>
                <div>
                  <div className="text-2xl font-bold text-red-600">0.8%</div>
                  <div className="text-xs text-gray-600">Fair</div>
                </div>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}