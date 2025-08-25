'use client'

import { Card } from '@/components/ui/card'
import { type AdminSystemStatsResponse } from '@/lib/api'
import { Users, Activity, CreditCard, DollarSign, TrendingUp, Calendar, Key } from 'lucide-react'

interface StatsCardsProps {
  stats: AdminSystemStatsResponse
}

export function StatsCards({ stats }: StatsCardsProps) {
  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(amount)
  }

  const formatNumber = (num: number) => {
    return new Intl.NumberFormat('en-US').format(num)
  }

  // const calculateGrowthPercentage = (current: number, growth: number) => {
  //   if (current === 0) return 0
  //   return Math.round((growth / current) * 100)
  // }

  const statCards = [
    {
      title: 'Total Users',
      value: formatNumber(stats.total_users),
      subtitle: `${formatNumber(stats.active_users)} active`,
      growth: stats.users_growth_7d,
      growthLabel: 'new this week',
      icon: Users,
      color: 'text-blue-600'
    },
    {
      title: 'Extractions',
      value: formatNumber(stats.total_extractions),
      subtitle: `${formatNumber(stats.extractions_today)} today`,
      growth: stats.extractions_growth_7d,
      growthLabel: 'this week',
      icon: Activity,
      color: 'text-green-600'
    },
    {
      title: 'Style Generations',
      value: formatNumber(stats.total_style_generations),
      subtitle: `${formatNumber(stats.style_generations_today)} today`,
      growth: stats.style_generations_growth_7d,
      growthLabel: 'this week',
      icon: Activity,
      color: 'text-indigo-600'
    },
    {
      title: 'Revenue',
      value: formatCurrency(stats.revenue_total),
      subtitle: formatCurrency(stats.revenue_this_month) + ' this month',
      growth: stats.revenue_growth_7d,
      growthLabel: 'this week',
      icon: DollarSign,
      color: 'text-emerald-600'
    },
    {
      title: 'Points Used',
      value: formatNumber(stats.total_points_used),
      subtitle: `${formatNumber(stats.points_used_today)} today`,
      growth: 0, // We don't have points growth data
      growthLabel: '',
      icon: CreditCard,
      color: 'text-purple-600'
    }
  ]

  const secondaryStats = [
    {
      title: 'Admin Users',
      value: formatNumber(stats.admin_users),
      icon: Users,
      color: 'text-red-600'
    },
    {
      title: 'Active Subscriptions',
      value: formatNumber(stats.active_subscriptions),
      icon: Calendar,
      color: 'text-indigo-600'
    },
    {
      title: 'Active API Keys',
      value: formatNumber(stats.api_keys_active),
      icon: Key,
      color: 'text-gray-600'
    }
  ]

  return (
    <div className="space-y-6">
      {/* Primary Stats */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5 gap-6">
        {statCards.map((stat) => (
          <Card key={stat.title} className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">{stat.title}</p>
                <p className="text-2xl font-bold">{stat.value}</p>
                <p className="text-sm text-gray-500">{stat.subtitle}</p>
                {stat.growth > 0 && (
                  <div className="flex items-center mt-2 text-sm text-green-600">
                    <TrendingUp className="h-4 w-4 mr-1" />
                    +{formatNumber(stat.growth)} {stat.growthLabel}
                  </div>
                )}
              </div>
              <div className={`p-3 rounded-full bg-gray-100 ${stat.color}`}>
                <stat.icon className="h-6 w-6" />
              </div>
            </div>
          </Card>
        ))}
      </div>

      {/* Secondary Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {secondaryStats.map((stat) => (
          <Card key={stat.title} className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">{stat.title}</p>
                <p className="text-xl font-bold">{stat.value}</p>
              </div>
              <div className={`p-2 rounded-full bg-gray-100 ${stat.color}`}>
                <stat.icon className="h-5 w-5" />
              </div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  )
}