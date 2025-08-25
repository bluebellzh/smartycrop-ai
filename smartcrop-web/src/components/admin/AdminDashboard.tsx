'use client'

import { useAdminDashboard } from '@/hooks/useAdmin'
import { Card } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { StatsCards } from './StatsCards'
import { RecentUsers } from './RecentUsers'
import { RecentExtractions } from './RecentExtractions'
import { RecentStyleGenerations } from './RecentStyleGenerations'
import { RecentPayments } from './RecentPayments'
import { SystemHealth } from './SystemHealth'
import { RefreshCw, Users, Activity } from 'lucide-react'

interface AdminDashboardProps {
  onNavigate?: (view: 'users' | 'stats' | 'settings') => void
}

export function AdminDashboard({ onNavigate }: AdminDashboardProps) {
  const { data, loading, error, refetch } = useAdminDashboard()

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-3xl font-bold">Admin Dashboard</h1>
          <div className="animate-spin">
            <RefreshCw className="h-6 w-6" />
          </div>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {[...Array(4)].map((_, i) => (
            <Card key={i} className="h-32 animate-pulse bg-gray-100" />
          ))}
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-3xl font-bold">Admin Dashboard</h1>
          <Button onClick={refetch} variant="outline" size="sm">
            <RefreshCw className="h-4 w-4 mr-2" />
            Retry
          </Button>
        </div>
        <Card className="p-6">
          <div className="text-center">
            <p className="text-red-600 mb-4">{error}</p>
            <Button onClick={refetch}>Try Again</Button>
          </div>
        </Card>
      </div>
    )
  }

  if (!data) {
    return null
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold">Admin Dashboard</h1>
        <div className="flex gap-2">
          <Button onClick={refetch} variant="outline" size="sm">
            <RefreshCw className="h-4 w-4 mr-2" />
            Refresh
          </Button>
          <Button onClick={() => onNavigate?.('users')} variant="outline" size="sm">
            <Users className="h-4 w-4 mr-2" />
            Manage Users
          </Button>
          <Button onClick={() => onNavigate?.('stats')} variant="outline" size="sm">
            <Activity className="h-4 w-4 mr-2" />
            View Stats
          </Button>
        </div>
      </div>

      {/* Stats Overview */}
      <StatsCards stats={data.stats} />

      {/* System Health */}
      <SystemHealth health={data.system_health} />

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Users */}
        <RecentUsers 
          users={data.recent_users} 
          onViewAll={() => onNavigate?.('users')}
        />

        {/* Recent Extractions */}
        <RecentExtractions 
          extractions={data.recent_extractions}
        />
      </div>

      {/* Second Row Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Style Generations */}
        <RecentStyleGenerations 
          styleJobs={data.recent_style_jobs || []}
        />

        {/* Recent Payments */}
        <RecentPayments 
          payments={data.recent_payments}
        />
      </div>
    </div>
  )
}