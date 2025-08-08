'use client'

import { useState, useEffect, useCallback } from 'react'
import { useRouter } from 'next/navigation'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { useAuth } from '@/contexts/AuthContext'
import { 
  BarChart3, 
  TrendingUp, 
  Image, 
  Download,
  Filter,
  RefreshCw,
  Clock
} from 'lucide-react'

interface AnalyticsData {
  overview: {
    totalExtractions: number
    successRate: number
    averageProcessingTime: number
    totalImagesProcessed: number
  }
  dailyStats: Array<{
    date: string
    extractions: number
    success: number
    failed: number
    avgTime: number
  }>
  monthlyTrends: Array<{
    month: string
    extractions: number
    pointsUsed: number
  }>
  popularFormats: Array<{
    format: string
    count: number
    percentage: number
  }>
  processingModes: Array<{
    mode: string
    count: number
    percentage: number
  }>
}

export default function AnalyticsPage() {
  const router = useRouter()
  const { user, isLoading: authLoading } = useAuth()
  const [analytics, setAnalytics] = useState<AnalyticsData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [timeRange, setTimeRange] = useState<'7d' | '30d' | '90d'>('30d')
  const [refreshing, setRefreshing] = useState(false)

  useEffect(() => {
    if (!authLoading && !user) {
      router.push('/login')
    }
  }, [user, authLoading, router])

  const fetchAnalytics = useCallback(async () => {
    try {
      setLoading(true)
      setError(null)
      
      // For now, we'll use mock data until the API endpoint is ready
      const mockData: AnalyticsData = {
        overview: {
          totalExtractions: 1234,
          successRate: 98.5,
          averageProcessingTime: 3.2,
          totalImagesProcessed: 5678
        },
        dailyStats: generateDailyStats(timeRange),
        monthlyTrends: generateMonthlyTrends(),
        popularFormats: [
          { format: 'PNG', count: 456, percentage: 45 },
          { format: 'ICO', count: 304, percentage: 30 },
          { format: 'SVG', count: 152, percentage: 15 },
          { format: 'WEBP', count: 101, percentage: 10 }
        ],
        processingModes: [
          { mode: 'Icon Extraction', count: 789, percentage: 64 },
          { mode: 'Portrait Removal', count: 321, percentage: 26 },
          { mode: 'Object Segmentation', count: 124, percentage: 10 }
        ]
      }
      
      setAnalytics(mockData)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load analytics')
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }, [timeRange])

  useEffect(() => {
    fetchAnalytics()
  }, [fetchAnalytics])

  const handleRefresh = () => {
    setRefreshing(true)
    fetchAnalytics()
  }

  const handleExport = () => {
    // CSV export functionality placeholder - requires backend implementation
    alert('CSV export feature coming soon!')
  }

  if (authLoading || loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="container mx-auto p-6">
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
          Error loading analytics: {error}
        </div>
      </div>
    )
  }

  return (
    <div className="container mx-auto p-6 space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold">Analytics</h1>
          <p className="text-muted-foreground">Track your usage and performance metrics</p>
        </div>
        <div className="flex gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={handleRefresh}
            disabled={refreshing}
          >
            <RefreshCw className={`w-4 h-4 mr-2 ${refreshing ? 'animate-spin' : ''}`} />
            Refresh
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={handleExport}
          >
            <Download className="w-4 h-4 mr-2" />
            Export CSV
          </Button>
        </div>
      </div>

      {/* Time Range Filter */}
      <Card>
        <CardContent className="p-4">
          <div className="flex items-center gap-4">
            <Filter className="w-4 h-4 text-muted-foreground" />
            <span className="text-sm text-muted-foreground">Time Range:</span>
            <div className="flex gap-2">
              {(['7d', '30d', '90d'] as const).map((range) => (
                <Button
                  key={range}
                  variant={timeRange === range ? 'default' : 'outline'}
                  size="sm"
                  onClick={() => setTimeRange(range)}
                >
                  {range === '7d' && 'Last 7 days'}
                  {range === '30d' && 'Last 30 days'}
                  {range === '90d' && 'Last 90 days'}
                </Button>
              ))}
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Overview Stats */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Extractions</CardTitle>
            <BarChart3 className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{analytics?.overview.totalExtractions.toLocaleString()}</div>
            <p className="text-xs text-muted-foreground">All time</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Success Rate</CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{analytics?.overview.successRate}%</div>
            <p className="text-xs text-muted-foreground">Last {timeRange}</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Avg Processing Time</CardTitle>
            <Clock className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{analytics?.overview.averageProcessingTime}s</div>
            <p className="text-xs text-muted-foreground">Per extraction</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Images Processed</CardTitle>
            {/* eslint-disable-next-line jsx-a11y/alt-text */}
            <Image className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{analytics?.overview.totalImagesProcessed.toLocaleString()}</div>
            <p className="text-xs text-muted-foreground">All time</p>
          </CardContent>
        </Card>
      </div>

      {/* Daily Activity Chart */}
      <Card>
        <CardHeader>
          <CardTitle>Daily Activity</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="h-[300px] flex items-center justify-center bg-muted/10 rounded">
            {/* Placeholder for chart - you can integrate a charting library like recharts */}
            <div className="text-muted-foreground">
              <BarChart3 className="w-12 h-12 mx-auto mb-2" />
              <p>Chart visualization coming soon</p>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Format Distribution */}
      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Popular Export Formats</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {analytics?.popularFormats.map((format) => (
                <div key={format.format} className="flex items-center">
                  <div className="flex-1">
                    <div className="flex items-center justify-between mb-1">
                      <span className="text-sm font-medium">{format.format}</span>
                      <span className="text-sm text-muted-foreground">{format.count} exports</span>
                    </div>
                    <div className="w-full bg-secondary rounded-full h-2">
                      <div 
                        className="bg-primary h-2 rounded-full"
                        style={{ width: `${format.percentage}%` }}
                      />
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Processing Modes</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {analytics?.processingModes.map((mode) => (
                <div key={mode.mode} className="flex items-center">
                  <div className="flex-1">
                    <div className="flex items-center justify-between mb-1">
                      <span className="text-sm font-medium">{mode.mode}</span>
                      <span className="text-sm text-muted-foreground">{mode.percentage}%</span>
                    </div>
                    <div className="w-full bg-secondary rounded-full h-2">
                      <div 
                        className="bg-primary h-2 rounded-full"
                        style={{ width: `${mode.percentage}%` }}
                      />
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Monthly Trends */}
      <Card>
        <CardHeader>
          <CardTitle>Monthly Trends</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {analytics?.monthlyTrends.slice(0, 6).map((month) => (
              <div key={month.month} className="flex items-center justify-between py-2 border-b last:border-0">
                <span className="font-medium">{month.month}</span>
                <div className="flex gap-6 text-sm">
                  <span>{month.extractions} extractions</span>
                  <span className="text-muted-foreground">{month.pointsUsed} points used</span>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

// Helper functions to generate mock data
function generateDailyStats(range: '7d' | '30d' | '90d') {
  const days = range === '7d' ? 7 : range === '30d' ? 30 : 90
  const stats = []
  const today = new Date()
  
  for (let i = days - 1; i >= 0; i--) {
    const date = new Date(today)
    date.setDate(date.getDate() - i)
    
    stats.push({
      date: date.toISOString().split('T')[0],
      extractions: Math.floor(Math.random() * 50) + 10,
      success: Math.floor(Math.random() * 45) + 10,
      failed: Math.floor(Math.random() * 5),
      avgTime: Math.random() * 2 + 2
    })
  }
  
  return stats
}

function generateMonthlyTrends() {
  const months = ['January', 'February', 'March', 'April', 'May', 'June']
  return months.map(month => ({
    month,
    extractions: Math.floor(Math.random() * 500) + 200,
    pointsUsed: Math.floor(Math.random() * 1000) + 500
  }))
}