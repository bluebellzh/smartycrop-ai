'use client'

import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { apiClient } from '@/lib/api'
import { 
  BarChart3, 
  TrendingUp, 
  Users, 
  Activity,
  Calendar,
  Download,
  RefreshCw,
  ArrowUp,
  ArrowDown
} from 'lucide-react'

interface SystemAnalytics {
  userMetrics: {
    totalUsers: number
    activeUsers: number
    newUsersToday: number
    newUsersThisWeek: number
    userGrowthRate: number
  }
  extractionMetrics: {
    totalExtractions: number
    extractionsToday: number
    extractionsThisWeek: number
    averageProcessingTime: number
    successRate: number
    failureRate: number
  }
  systemMetrics: {
    apiRequestsToday: number
    apiRequestsThisWeek: number
    storageUsed: string
    activeJobs: number
    queuedJobs: number
  }
  revenueMetrics: {
    totalRevenue: number
    revenueToday: number
    revenueThisMonth: number
    averageOrderValue: number
    conversionRate: number
  }
  performanceMetrics: {
    averageResponseTime: number
    uptime: number
    errorRate: number
    peakLoad: number
  }
}

export function AdminAnalytics() {
  const [analytics, setAnalytics] = useState<SystemAnalytics | null>(null)
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [timeRange, setTimeRange] = useState<'24h' | '7d' | '30d'>('7d')

  useEffect(() => {
    fetchAnalytics()
  }, [timeRange])

  const fetchAnalytics = async () => {
    try {
      setLoading(true)
      
      // Try to fetch real data from API, fall back to mock data
      try {
        // TODO: Implement when admin analytics endpoints are ready
        // const stats = await apiClient.admin.getSystemStats()
        // const metrics = await apiClient.admin.getMetrics()
        // Process real data here...
        throw new Error('API not implemented yet') // Force fallback for now
      } catch (apiError) {
        console.log('Using mock data, API not ready:', apiError)
      }
      
      // Mock data fallback
      const mockData: SystemAnalytics = {
        userMetrics: {
          totalUsers: 1234,
          activeUsers: 856,
          newUsersToday: 12,
          newUsersThisWeek: 78,
          userGrowthRate: 15.3
        },
        extractionMetrics: {
          totalExtractions: 45678,
          extractionsToday: 234,
          extractionsThisWeek: 1567,
          averageProcessingTime: 3.2,
          successRate: 98.5,
          failureRate: 1.5
        },
        systemMetrics: {
          apiRequestsToday: 12345,
          apiRequestsThisWeek: 87654,
          storageUsed: '123.4 GB',
          activeJobs: 23,
          queuedJobs: 45
        },
        revenueMetrics: {
          totalRevenue: 12345.67,
          revenueToday: 234.56,
          revenueThisMonth: 3456.78,
          averageOrderValue: 45.67,
          conversionRate: 3.4
        },
        performanceMetrics: {
          averageResponseTime: 123,
          uptime: 99.95,
          errorRate: 0.05,
          peakLoad: 234
        }
      }
      setAnalytics(mockData)
    } catch (error) {
      console.error('Failed to fetch analytics:', error)
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }

  const handleRefresh = () => {
    setRefreshing(true)
    fetchAnalytics()
  }

  const handleExport = () => {
    console.log('Exporting analytics data...')
    // TODO: Implement CSV export
  }

  if (loading && !analytics) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-2xl font-bold">System Analytics</h2>
          <p className="text-gray-600">Comprehensive system performance and usage metrics</p>
        </div>
        <div className="flex gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={handleRefresh}
            disabled={refreshing}
          >
            <RefreshCw className={`h-4 w-4 mr-2 ${refreshing ? 'animate-spin' : ''}`} />
            Refresh
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={handleExport}
          >
            <Download className="h-4 w-4 mr-2" />
            Export
          </Button>
        </div>
      </div>

      {/* Time Range Selector */}
      <Card>
        <CardContent className="p-4">
          <div className="flex items-center gap-4">
            <span className="text-sm font-medium">Time Range:</span>
            <div className="flex gap-2">
              {(['24h', '7d', '30d'] as const).map((range) => (
                <Button
                  key={range}
                  variant={timeRange === range ? 'default' : 'outline'}
                  size="sm"
                  onClick={() => setTimeRange(range)}
                >
                  {range === '24h' && '24 Hours'}
                  {range === '7d' && '7 Days'}
                  {range === '30d' && '30 Days'}
                </Button>
              ))}
            </div>
          </div>
        </CardContent>
      </Card>

      {/* User Metrics */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Users</CardTitle>
            <Users className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{analytics?.userMetrics.totalUsers.toLocaleString()}</div>
            <div className="flex items-center text-xs text-green-600 mt-1">
              <ArrowUp className="h-3 w-3 mr-1" />
              {analytics?.userMetrics.userGrowthRate}% growth
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Active Users</CardTitle>
            <Activity className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{analytics?.userMetrics.activeUsers.toLocaleString()}</div>
            <p className="text-xs text-muted-foreground">
              {((analytics?.userMetrics.activeUsers || 0) / (analytics?.userMetrics.totalUsers || 1) * 100).toFixed(1)}% of total
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">New Users Today</CardTitle>
            <Calendar className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{analytics?.userMetrics.newUsersToday}</div>
            <p className="text-xs text-muted-foreground">
              {analytics?.userMetrics.newUsersThisWeek} this week
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Revenue Today</CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">${analytics?.revenueMetrics.revenueToday.toFixed(2)}</div>
            <p className="text-xs text-muted-foreground">
              ${analytics?.revenueMetrics.revenueThisMonth.toFixed(2)} this month
            </p>
          </CardContent>
        </Card>
      </div>

      {/* System Performance */}
      <Card>
        <CardHeader>
          <CardTitle>System Performance</CardTitle>
          <CardDescription>Real-time system health and performance metrics</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
            <div>
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium">API Response Time</span>
                <span className="text-sm text-muted-foreground">{analytics?.performanceMetrics.averageResponseTime}ms</span>
              </div>
              <div className="w-full bg-secondary rounded-full h-2">
                <div 
                  className="bg-primary h-2 rounded-full"
                  style={{ width: `${Math.min((analytics?.performanceMetrics.averageResponseTime || 0) / 500 * 100, 100)}%` }}
                />
              </div>
            </div>

            <div>
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium">System Uptime</span>
                <span className="text-sm text-green-600">{analytics?.performanceMetrics.uptime}%</span>
              </div>
              <div className="w-full bg-secondary rounded-full h-2">
                <div 
                  className="bg-green-500 h-2 rounded-full"
                  style={{ width: `${analytics?.performanceMetrics.uptime}%` }}
                />
              </div>
            </div>

            <div>
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium">Error Rate</span>
                <span className="text-sm text-red-600">{analytics?.performanceMetrics.errorRate}%</span>
              </div>
              <div className="w-full bg-secondary rounded-full h-2">
                <div 
                  className="bg-red-500 h-2 rounded-full"
                  style={{ width: `${analytics?.performanceMetrics.errorRate * 10}%` }}
                />
              </div>
            </div>

            <div>
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium">Storage Used</span>
                <span className="text-sm text-muted-foreground">{analytics?.systemMetrics.storageUsed}</span>
              </div>
              <div className="w-full bg-secondary rounded-full h-2">
                <div 
                  className="bg-purple-500 h-2 rounded-full"
                  style={{ width: '45%' }}
                />
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Extraction Statistics */}
      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Extraction Statistics</CardTitle>
            <CardDescription>Processing performance and success rates</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium">Total Extractions</span>
                <span className="text-2xl font-bold">{analytics?.extractionMetrics.totalExtractions.toLocaleString()}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium">Today</span>
                <span className="text-lg font-semibold">{analytics?.extractionMetrics.extractionsToday}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium">This Week</span>
                <span className="text-lg font-semibold">{analytics?.extractionMetrics.extractionsThisWeek}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium">Avg Processing Time</span>
                <span className="text-lg font-semibold">{analytics?.extractionMetrics.averageProcessingTime}s</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium">Success Rate</span>
                <span className="text-lg font-semibold text-green-600">{analytics?.extractionMetrics.successRate}%</span>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Queue Status</CardTitle>
            <CardDescription>Current job processing status</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium">Active Jobs</span>
                <span className="text-2xl font-bold text-green-600">{analytics?.systemMetrics.activeJobs}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium">Queued Jobs</span>
                <span className="text-2xl font-bold text-yellow-600">{analytics?.systemMetrics.queuedJobs}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium">API Requests Today</span>
                <span className="text-lg font-semibold">{analytics?.systemMetrics.apiRequestsToday.toLocaleString()}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium">API Requests This Week</span>
                <span className="text-lg font-semibold">{analytics?.systemMetrics.apiRequestsThisWeek.toLocaleString()}</span>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}