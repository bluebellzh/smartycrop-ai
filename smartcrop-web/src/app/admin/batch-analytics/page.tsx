'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { Card } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  Area,
  AreaChart
} from 'recharts'
import {
  Package,
  TrendingUp,
  Clock,
  Zap,
  AlertCircle,
  Activity,
  Download,
  RefreshCw
} from 'lucide-react'
import { useAuth } from '@/contexts/AuthContext'
import { format, subDays } from 'date-fns'
import { toast } from 'sonner'

interface QueueMetrics {
  queue_depth: number
  active_workers: number
  pending_batches: number
  processing_batches: number
  throughput_per_minute: number
  average_wait_time: number
  success_rate: number
}

interface BatchMetrics {
  total_batches: number
  total_images: number
  successful_images: number
  failed_images: number
  average_processing_time: number
  total_points_used: number
  peak_hour: string
  popular_mode: string
}

interface UserBatchStats {
  user_id: string
  email: string
  total_batches: number
  total_images: number
  success_rate: number
  points_spent: number
}

export default function BatchAnalyticsPage() {
  const router = useRouter()
  const { user } = useAuth()
  
  const [timeRange, setTimeRange] = useState('7d')
  const [queueMetrics, setQueueMetrics] = useState<QueueMetrics | null>(null)
  const [batchMetrics, setBatchMetrics] = useState<BatchMetrics | null>(null)
  const [topUsers, setTopUsers] = useState<UserBatchStats[]>([])
  const [processingTrends, setProcessingTrends] = useState<Array<{ date: string; batches: number; images: number; successRate: number; avgTime: number }>>([])
  const [modeDistribution, setModeDistribution] = useState<Array<{ name: string; value: number; color: string }>>([])
  const [_isLoading, setIsLoading] = useState(true)
  const [autoRefresh, setAutoRefresh] = useState(false)

  useEffect(() => {
    // Check admin access
    if (user && user.role !== 'admin') {
      router.push('/dashboard')
      return
    }
    
    const fetchMetrics = async () => {
      await fetchAllMetrics()
    }
    
    fetchMetrics()
    
    // Auto-refresh every 30 seconds if enabled
    let interval: NodeJS.Timeout
    if (autoRefresh) {
      interval = setInterval(fetchMetrics, 30000)
    }
    
    return () => {
      if (interval) clearInterval(interval)
    }
  }, [user, timeRange, autoRefresh, router]) // eslint-disable-line react-hooks/exhaustive-deps

  const fetchAllMetrics = async () => {
    setIsLoading(true)
    try {
      // Fetch all metrics in parallel
      const [queue, batch, users, trends, modes] = await Promise.all([
        fetchQueueMetrics(),
        fetchBatchMetrics(),
        fetchTopUsers(),
        fetchProcessingTrends(),
        fetchModeDistribution()
      ])
      
      setQueueMetrics(queue)
      setBatchMetrics(batch)
      setTopUsers(users)
      setProcessingTrends(trends)
      setModeDistribution(modes)
    } catch (error) {
      console.error('Failed to fetch metrics:', error)
      toast.error('Failed to load analytics')
    } finally {
      setIsLoading(false)
    }
  }

  const fetchQueueMetrics = async (): Promise<QueueMetrics> => {
    // Mock data - replace with actual API call
    return {
      queue_depth: Math.floor(Math.random() * 100),
      active_workers: 8,
      pending_batches: Math.floor(Math.random() * 20),
      processing_batches: Math.floor(Math.random() * 10),
      throughput_per_minute: 45 + Math.random() * 20,
      average_wait_time: 2.5 + Math.random() * 2,
      success_rate: 95 + Math.random() * 4
    }
  }

  const fetchBatchMetrics = async (): Promise<BatchMetrics> => {
    // Mock data - replace with actual API call
    return {
      total_batches: 1247,
      total_images: 45678,
      successful_images: 43210,
      failed_images: 2468,
      average_processing_time: 3.2,
      total_points_used: 45678,
      peak_hour: '14:00',
      popular_mode: 'icon'
    }
  }

  const fetchTopUsers = async (): Promise<UserBatchStats[]> => {
    // Mock data - replace with actual API call
    return [
      {
        user_id: '1',
        email: 'john@example.com',
        total_batches: 234,
        total_images: 5678,
        success_rate: 98.5,
        points_spent: 5678
      },
      {
        user_id: '2',
        email: 'sarah@company.com',
        total_batches: 189,
        total_images: 4523,
        success_rate: 97.2,
        points_spent: 4523
      },
      {
        user_id: '3',
        email: 'mike@studio.com',
        total_batches: 156,
        total_images: 3890,
        success_rate: 96.8,
        points_spent: 3890
      }
    ]
  }

  const fetchProcessingTrends = async () => {
    // Generate mock trend data based on time range
    const days = timeRange === '7d' ? 7 : timeRange === '30d' ? 30 : 90
    const data = []
    
    for (let i = days - 1; i >= 0; i--) {
      const date = subDays(new Date(), i)
      data.push({
        date: format(date, 'MMM dd'),
        batches: Math.floor(Math.random() * 50 + 20),
        images: Math.floor(Math.random() * 1000 + 500),
        successRate: 90 + Math.random() * 10,
        avgTime: 2 + Math.random() * 3
      })
    }
    
    return data
  }

  const fetchModeDistribution = async () => {
    return [
      { name: 'Icon Extraction', value: 45, color: '#FF6B6B' },
      { name: 'Portrait Removal', value: 30, color: '#4ECDC4' },
      { name: 'Object Segmentation', value: 25, color: '#45B7D1' }
    ]
  }

  const exportData = () => {
    // Export analytics data as CSV
    const csvData = processingTrends.map(row => ({
      Date: row.date,
      Batches: row.batches,
      Images: row.images,
      'Success Rate': row.successRate,
      'Avg Time': row.avgTime
    }))
    
    const csv = [
      Object.keys(csvData[0]).join(','),
      ...csvData.map(row => Object.values(row).join(','))
    ].join('\n')
    
    const blob = new Blob([csv], { type: 'text/csv' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `batch-analytics-${format(new Date(), 'yyyy-MM-dd')}.csv`
    a.click()
    
    toast.success('Analytics exported successfully')
  }

  if (!user || user.role !== 'admin') {
    return null
  }

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <div className="flex justify-between items-start">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">Batch Processing Analytics</h1>
              <p className="text-gray-500 mt-2">Monitor and analyze batch processing performance</p>
            </div>
            
            <div className="flex gap-3">
              <Select value={timeRange} onValueChange={setTimeRange}>
                <SelectTrigger className="w-32">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="7d">Last 7 days</SelectItem>
                  <SelectItem value="30d">Last 30 days</SelectItem>
                  <SelectItem value="90d">Last 90 days</SelectItem>
                </SelectContent>
              </Select>
              
              <Button
                variant={autoRefresh ? 'default' : 'outline'}
                onClick={() => setAutoRefresh(!autoRefresh)}
              >
                <RefreshCw className={`w-4 h-4 mr-2 ${autoRefresh ? 'animate-spin' : ''}`} />
                Auto Refresh
              </Button>
              
              <Button variant="outline" onClick={exportData}>
                <Download className="w-4 h-4 mr-2" />
                Export
              </Button>
            </div>
          </div>
        </div>

        {/* Real-time Queue Metrics */}
        {queueMetrics && (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
            <Card className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-500">Queue Depth</p>
                  <p className="text-2xl font-bold">{queueMetrics.queue_depth}</p>
                  <p className="text-xs text-gray-400 mt-1">jobs waiting</p>
                </div>
                <div className="p-3 bg-blue-100 rounded-lg">
                  <Package className="w-6 h-6 text-blue-600" />
                </div>
              </div>
            </Card>

            <Card className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-500">Active Workers</p>
                  <p className="text-2xl font-bold">{queueMetrics.active_workers}</p>
                  <p className="text-xs text-gray-400 mt-1">processing now</p>
                </div>
                <div className="p-3 bg-green-100 rounded-lg">
                  <Activity className="w-6 h-6 text-green-600" />
                </div>
              </div>
            </Card>

            <Card className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-500">Throughput</p>
                  <p className="text-2xl font-bold">{queueMetrics.throughput_per_minute.toFixed(1)}</p>
                  <p className="text-xs text-gray-400 mt-1">images/minute</p>
                </div>
                <div className="p-3 bg-purple-100 rounded-lg">
                  <Zap className="w-6 h-6 text-purple-600" />
                </div>
              </div>
            </Card>

            <Card className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-500">Success Rate</p>
                  <p className="text-2xl font-bold">{queueMetrics.success_rate.toFixed(1)}%</p>
                  <p className="text-xs text-gray-400 mt-1">last hour</p>
                </div>
                <div className="p-3 bg-orange-100 rounded-lg">
                  <TrendingUp className="w-6 h-6 text-orange-600" />
                </div>
              </div>
            </Card>
          </div>
        )}

        {/* Main Analytics Tabs */}
        <Tabs defaultValue="overview" className="space-y-6">
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="performance">Performance</TabsTrigger>
            <TabsTrigger value="users">Top Users</TabsTrigger>
            <TabsTrigger value="errors">Error Analysis</TabsTrigger>
          </TabsList>

          {/* Overview Tab */}
          <TabsContent value="overview" className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Processing Trends */}
              <Card className="p-6">
                <h3 className="text-lg font-semibold mb-4">Processing Trends</h3>
                <ResponsiveContainer width="100%" height={300}>
                  <AreaChart data={processingTrends}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="date" />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Area
                      type="monotone"
                      dataKey="batches"
                      stackId="1"
                      stroke="#8884d8"
                      fill="#8884d8"
                      name="Batches"
                    />
                    <Area
                      type="monotone"
                      dataKey="images"
                      stackId="2"
                      stroke="#82ca9d"
                      fill="#82ca9d"
                      name="Images (÷10)"
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </Card>

              {/* Mode Distribution */}
              <Card className="p-6">
                <h3 className="text-lg font-semibold mb-4">Processing Mode Distribution</h3>
                <ResponsiveContainer width="100%" height={300}>
                  <PieChart>
                    <Pie
                      data={modeDistribution}
                      cx="50%"
                      cy="50%"
                      labelLine={false}
                      label={({ name, percent }) => `${name} ${((percent ?? 0) * 100).toFixed(0)}%`}
                      outerRadius={80}
                      fill="#8884d8"
                      dataKey="value"
                    >
                      {modeDistribution.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </Card>
            </div>

            {/* Summary Stats */}
            {batchMetrics && (
              <Card className="p-6">
                <h3 className="text-lg font-semibold mb-4">Period Summary</h3>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
                  <div>
                    <p className="text-sm text-gray-500">Total Batches</p>
                    <p className="text-2xl font-bold">{batchMetrics.total_batches.toLocaleString()}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-500">Total Images</p>
                    <p className="text-2xl font-bold">{batchMetrics.total_images.toLocaleString()}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-500">Success Rate</p>
                    <p className="text-2xl font-bold">
                      {((batchMetrics.successful_images / batchMetrics.total_images) * 100).toFixed(1)}%
                    </p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-500">Points Used</p>
                    <p className="text-2xl font-bold">{batchMetrics.total_points_used.toLocaleString()}</p>
                  </div>
                </div>
              </Card>
            )}
          </TabsContent>

          {/* Performance Tab */}
          <TabsContent value="performance" className="space-y-6">
            <Card className="p-6">
              <h3 className="text-lg font-semibold mb-4">Processing Time Analysis</h3>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={processingTrends}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Line
                    type="monotone"
                    dataKey="avgTime"
                    stroke="#8884d8"
                    name="Avg Processing Time (s)"
                  />
                  <Line
                    type="monotone"
                    dataKey="successRate"
                    stroke="#82ca9d"
                    name="Success Rate (%)"
                    yAxisId="right"
                  />
                  <YAxis yAxisId="right" orientation="right" />
                </LineChart>
              </ResponsiveContainer>
            </Card>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <Card className="p-6">
                <h3 className="text-lg font-semibold mb-4">Peak Usage Hours</h3>
                <div className="space-y-3">
                  {['14:00-15:00', '10:00-11:00', '16:00-17:00', '09:00-10:00'].map((hour, idx) => (
                    <div key={hour} className="flex items-center justify-between">
                      <span className="text-sm">{hour}</span>
                      <div className="flex items-center gap-2">
                        <div className="w-32 bg-gray-200 rounded-full h-2">
                          <div
                            className="bg-blue-600 h-2 rounded-full"
                            style={{ width: `${100 - idx * 20}%` }}
                          />
                        </div>
                        <span className="text-sm font-medium w-12">
                          {100 - idx * 20}%
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              </Card>

              <Card className="p-6">
                <h3 className="text-lg font-semibold mb-4">Processing Bottlenecks</h3>
                <div className="space-y-3">
                  <div className="flex items-center justify-between p-3 bg-red-50 rounded-lg">
                    <div className="flex items-center gap-3">
                      <AlertCircle className="w-5 h-5 text-red-600" />
                      <div>
                        <p className="font-medium">High Queue Depth</p>
                        <p className="text-sm text-gray-500">Consider scaling workers</p>
                      </div>
                    </div>
                    <Badge variant="destructive">Critical</Badge>
                  </div>
                  <div className="flex items-center justify-between p-3 bg-yellow-50 rounded-lg">
                    <div className="flex items-center gap-3">
                      <Clock className="w-5 h-5 text-yellow-600" />
                      <div>
                        <p className="font-medium">Slow Processing</p>
                        <p className="text-sm text-gray-500">Portrait mode taking longer</p>
                      </div>
                    </div>
                    <Badge variant="secondary">Warning</Badge>
                  </div>
                </div>
              </Card>
            </div>
          </TabsContent>

          {/* Top Users Tab */}
          <TabsContent value="users" className="space-y-6">
            <Card className="p-6">
              <h3 className="text-lg font-semibold mb-4">Top Batch Processing Users</h3>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="border-b">
                      <th className="text-left py-3 px-4">User</th>
                      <th className="text-right py-3 px-4">Batches</th>
                      <th className="text-right py-3 px-4">Images</th>
                      <th className="text-right py-3 px-4">Success Rate</th>
                      <th className="text-right py-3 px-4">Points Used</th>
                    </tr>
                  </thead>
                  <tbody>
                    {topUsers.map((user, idx) => (
                      <tr key={user.user_id} className="border-b hover:bg-gray-50">
                        <td className="py-3 px-4">
                          <div className="flex items-center gap-2">
                            <div className="w-8 h-8 bg-gray-200 rounded-full flex items-center justify-center">
                              {idx + 1}
                            </div>
                            <div>
                              <p className="font-medium">{user.email}</p>
                              <p className="text-xs text-gray-500">ID: {user.user_id}</p>
                            </div>
                          </div>
                        </td>
                        <td className="text-right py-3 px-4">{user.total_batches}</td>
                        <td className="text-right py-3 px-4">{user.total_images.toLocaleString()}</td>
                        <td className="text-right py-3 px-4">
                          <Badge variant={user.success_rate > 95 ? 'default' : 'secondary'}>
                            {user.success_rate}%
                          </Badge>
                        </td>
                        <td className="text-right py-3 px-4">{user.points_spent.toLocaleString()}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>

            <Card className="p-6">
              <h3 className="text-lg font-semibold mb-4">User Activity Heatmap</h3>
              <div className="grid grid-cols-7 gap-1">
                {Array.from({ length: 28 }, (_, i) => {
                  const intensity = Math.random()
                  return (
                    <div
                      key={i}
                      className="aspect-square rounded"
                      style={{
                        backgroundColor: `rgba(59, 130, 246, ${intensity})`,
                      }}
                      title={`Activity: ${Math.floor(intensity * 100)}%`}
                    />
                  )
                })}
              </div>
              <div className="flex items-center gap-2 mt-4 text-xs text-gray-500">
                <span>Less</span>
                <div className="flex gap-1">
                  {[0.2, 0.4, 0.6, 0.8, 1].map(opacity => (
                    <div
                      key={opacity}
                      className="w-4 h-4 rounded"
                      style={{ backgroundColor: `rgba(59, 130, 246, ${opacity})` }}
                    />
                  ))}
                </div>
                <span>More</span>
              </div>
            </Card>
          </TabsContent>

          {/* Error Analysis Tab */}
          <TabsContent value="errors" className="space-y-6">
            <Card className="p-6">
              <h3 className="text-lg font-semibold mb-4">Error Distribution</h3>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart
                  data={[
                    { type: 'Timeout', count: 45, percentage: 35 },
                    { type: 'Invalid Format', count: 30, percentage: 23 },
                    { type: 'Processing Failed', count: 25, percentage: 19 },
                    { type: 'Out of Memory', count: 20, percentage: 15 },
                    { type: 'Network Error', count: 10, percentage: 8 }
                  ]}
                >
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="type" />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="count" fill="#ef4444" />
                </BarChart>
              </ResponsiveContainer>
            </Card>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <Card className="p-6">
                <h3 className="text-lg font-semibold mb-4">Recent Failures</h3>
                <div className="space-y-3">
                  {[
                    { batch: 'batch_123', user: 'john@example.com', error: 'Timeout after 300s', time: '2 mins ago' },
                    { batch: 'batch_124', user: 'sarah@company.com', error: 'Invalid image format', time: '5 mins ago' },
                    { batch: 'batch_125', user: 'mike@studio.com', error: 'Processing failed', time: '12 mins ago' }
                  ].map(failure => (
                    <div key={failure.batch} className="flex items-center justify-between p-3 bg-red-50 rounded-lg">
                      <div>
                        <p className="font-medium text-sm">{failure.batch}</p>
                        <p className="text-xs text-gray-500">{failure.user}</p>
                        <p className="text-xs text-red-600 mt-1">{failure.error}</p>
                      </div>
                      <span className="text-xs text-gray-500">{failure.time}</span>
                    </div>
                  ))}
                </div>
              </Card>

              <Card className="p-6">
                <h3 className="text-lg font-semibold mb-4">Error Trends</h3>
                <ResponsiveContainer width="100%" height={200}>
                  <LineChart data={processingTrends.map(d => ({
                    ...d,
                    errors: Math.floor(Math.random() * 10)
                  }))}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="date" />
                    <YAxis />
                    <Tooltip />
                    <Line
                      type="monotone"
                      dataKey="errors"
                      stroke="#ef4444"
                      name="Errors"
                    />
                  </LineChart>
                </ResponsiveContainer>
              </Card>
            </div>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  )
}