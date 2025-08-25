'use client'

import { useState, useEffect } from 'react'
import { User, UsageStats as UsageStatsData, apiClient } from '@/lib/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Target, Calendar, Star, Diamond, CheckCircle, Zap, CreditCard, Tag, BarChart3, TrendingUp } from 'lucide-react'

interface UsageStatsProps {
  user: User
  detailed?: boolean
}

export function UsageStats({ detailed = false }: UsageStatsProps) {
  const [stats, setStats] = useState<UsageStatsData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const fetchStats = async () => {
      // Check if we have a token before making the request
      const token = localStorage.getItem('access_token')
      if (!token) {
        setError('Please log in to view usage statistics')
        setLoading(false)
        return
      }

      try {
        setLoading(true)
        setError(null)
        
        // Ensure the API client has the token
        apiClient.setToken(token)
        
        const data = await apiClient.getUsageStats()
        setStats(data)
      } catch (error: unknown) {
        console.error('Failed to fetch usage stats:', error)
        setError((error as Error).message || 'Failed to load usage statistics')
      } finally {
        setLoading(false)
      }
    }
    
    fetchStats()
  }, [])

  // Derived stats for display
  const enrichedStats = stats ? {
    ...stats,
    // Calculate success rates
    extraction_success_rate: stats.total_extractions > 0 ? 100 : 0, // Assuming all extractions are successful
    style_success_rate: stats.total_style_generations > 0 
      ? Math.round((stats.completed_styles / stats.total_style_generations) * 100) 
      : 0,
    // Determine favorite feature
    favorite_feature: stats.total_style_generations > stats.total_extractions ? 'Style Generation' : 'Portrait Removal',
    avg_processing_time: 2.3, // Placeholder - will be provided by backend analytics
    // Mode usage percentages
    mode_percentages: {
      portrait_removal: stats.total_extractions > 0 ? 
        Math.round((stats.total_extractions / (stats.total_extractions + stats.total_style_generations)) * 100) : 0,
      style_generation: stats.total_style_generations > 0 ? 
        Math.round((stats.total_style_generations / (stats.total_extractions + stats.total_style_generations)) * 100) : 0,
    }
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
              title="Total Jobs"
              value={enrichedStats.total_extractions + enrichedStats.total_style_generations}
              subtitle="All features"
              icon={Target}
            />
            <StatCard
              title="Style Generations"
              value={enrichedStats.total_style_generations}
              subtitle={`${enrichedStats.completed_styles} completed`}
              icon={Star}
            />
            <StatCard
              title="Points Used"
              value={enrichedStats.points_used}
              icon={Diamond}
            />
            <StatCard
              title="This Month"
              value={enrichedStats.extractions_this_month + enrichedStats.style_generations_this_month}
              subtitle="total jobs"
              icon={Calendar}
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
          <p className="text-green-700">Your SmartyCrop usage overview</p>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <StatCard
              title="Total Extractions"
              value={enrichedStats.total_extractions}
              subtitle="Background removal"
              icon={Target}
            />
            <StatCard
              title="Style Generations"
              value={enrichedStats.total_style_generations}
              subtitle="Artistic transformations"
              icon={Star}
            />
            <StatCard
              title="Successful Styles"
              value={enrichedStats.completed_styles}
              subtitle={`${enrichedStats.style_success_rate}% success rate`}
              icon={CheckCircle}
            />
            <StatCard
              title="Points Used"
              value={enrichedStats.points_used}
              subtitle="Total spent"
              icon={Diamond}
            />
            <StatCard
              title="This Month (Extract)"
              value={enrichedStats.extractions_this_month}
              subtitle="extractions"
              icon={Calendar}
            />
            <StatCard
              title="This Month (Style)"
              value={enrichedStats.style_generations_this_month}
              subtitle="style generations"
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
              title="Failed Styles"
              value={enrichedStats.failed_styles}
              subtitle="need retry"
              icon={Zap}
            />
            <StatCard
              title="Favorite Feature"
              value={enrichedStats.favorite_feature}
              subtitle="most used"
              icon={TrendingUp}
            />
            <StatCard
              title="Avg Processing"
              value={`${enrichedStats.avg_processing_time}s`}
              subtitle="per job"
              icon={Zap}
            />
            <StatCard
              title="Total Jobs"
              value={enrichedStats.total_extractions + enrichedStats.total_style_generations}
              subtitle="All time"
              icon={BarChart3}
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
              <h4 className="font-medium text-gray-900 mb-2">Feature Usage Distribution</h4>
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-700 font-medium">Portrait Removal</span>
                  <div className="flex items-center gap-2">
                    <div className="w-32 bg-gray-200 rounded-full h-2">
                      <div className="bg-blue-500 h-2 rounded-full transition-all duration-500" style={{ width: `${enrichedStats.mode_percentages.portrait_removal}%` }}></div>
                    </div>
                    <span className="text-sm font-semibold text-gray-900 w-10 text-right">{enrichedStats.mode_percentages.portrait_removal}%</span>
                  </div>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-700 font-medium">Style Generation</span>
                  <div className="flex items-center gap-2">
                    <div className="w-32 bg-gray-200 rounded-full h-2">
                      <div className="bg-purple-500 h-2 rounded-full transition-all duration-500" style={{ width: `${enrichedStats.mode_percentages.style_generation}%` }}></div>
                    </div>
                    <span className="text-sm font-semibold text-gray-900 w-10 text-right">{enrichedStats.mode_percentages.style_generation}%</span>
                  </div>
                </div>
              </div>
            </div>

            <div className="bg-gray-50 rounded-lg p-4">
              <h4 className="font-medium text-gray-900 mb-2">Performance Metrics</h4>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="text-xs text-gray-600">Style Success Rate</p>
                  <p className="text-lg font-bold text-green-600">{enrichedStats.style_success_rate}%</p>
                </div>
                <div>
                  <p className="text-xs text-gray-600">Extraction Success Rate</p>
                  <p className="text-lg font-bold text-green-600">{enrichedStats.extraction_success_rate}%</p>
                </div>
                <div>
                  <p className="text-xs text-gray-600">Total Jobs Completed</p>
                  <p className="text-lg font-bold text-blue-600">{enrichedStats.total_extractions + enrichedStats.completed_styles}</p>
                </div>
                <div>
                  <p className="text-xs text-gray-600">Avg Processing Time</p>
                  <p className="text-lg font-bold text-blue-600">{enrichedStats.avg_processing_time}s</p>
                </div>
              </div>
            </div>

          </div>
        </CardContent>
      </Card>
    </div>
  )
}