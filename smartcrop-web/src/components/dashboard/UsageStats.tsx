'use client'

import { User } from '@/lib/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'

interface UsageStatsProps {
  user: User
  detailed?: boolean
}

export function UsageStats({ user, detailed = false }: UsageStatsProps) {
  // Mock usage data - in real app this would come from API
  const stats = {
    total_extractions: 127,
    points_used: 45,
    extractions_this_month: 23,
    points_used_this_month: 18,
    watermarked_extractions: 104,
    favorite_mode: 'Portrait Removal',
    success_rate: 96.8,
    avg_processing_time: 2.3,
  }

  const StatCard = ({ title, value, subtitle, icon }: {
    title: string
    value: string | number
    subtitle?: string
    icon: string
  }) => (
    <div className="bg-white/80 rounded-lg p-4 border border-gray-200 hover:shadow-md transition-shadow">
      <div className="flex items-center justify-between mb-2">
        <span className="text-sm font-medium text-gray-700">{title}</span>
        <span className="text-xl">{icon}</span>
      </div>
      <div className="text-2xl font-bold text-gray-900">{value}</div>
      {subtitle && (
        <div className="text-xs text-gray-600 mt-1">{subtitle}</div>
      )}
    </div>
  )

  if (!detailed) {
    // Quick stats for overview
    return (
      <Card className="bg-gradient-to-br from-green-50 to-emerald-50 border-green-200 shadow-lg">
        <CardHeader>
          <CardTitle className="text-xl text-green-900 flex items-center gap-2">
            📊 Quick Stats
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <StatCard
              title="Total Extractions"
              value={stats.total_extractions}
              icon="🎯"
            />
            <StatCard
              title="Points Used"
              value={stats.points_used}
              icon="💎"
            />
            <StatCard
              title="This Month"
              value={stats.extractions_this_month}
              subtitle="extractions"
              icon="📅"
            />
            <StatCard
              title="Success Rate"
              value={`${stats.success_rate}%`}
              icon="✅"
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
            📊 Detailed Usage Statistics
          </CardTitle>
          <p className="text-green-700">Your SmartCrop AI usage overview</p>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <StatCard
              title="Total Extractions"
              value={stats.total_extractions}
              subtitle="All time"
              icon="🎯"
            />
            <StatCard
              title="Points Used"
              value={stats.points_used}
              subtitle="Total spent"
              icon="💎"
            />
            <StatCard
              title="This Month"
              value={stats.extractions_this_month}
              subtitle="extractions"
              icon="📅"
            />
            <StatCard
              title="Points This Month"
              value={stats.points_used_this_month}
              subtitle="spent"
              icon="💳"
            />
            <StatCard
              title="Watermarked"
              value={stats.watermarked_extractions}
              subtitle="free extractions"
              icon="🏷️"
            />
            <StatCard
              title="Success Rate"
              value={`${stats.success_rate}%`}
              subtitle="successful extractions"
              icon="✅"
            />
            <StatCard
              title="Avg Processing"
              value={`${stats.avg_processing_time}s`}
              subtitle="per extraction"
              icon="⚡"
            />
            <StatCard
              title="Favorite Mode"
              value={stats.favorite_mode}
              subtitle="most used"
              icon="⭐"
            />
          </div>
        </CardContent>
      </Card>

      {/* Usage Trends */}
      <Card>
        <CardHeader>
          <CardTitle className="text-xl flex items-center gap-2">
            📈 Usage Trends
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <div className="bg-gray-50 rounded-lg p-4">
              <h4 class="font-medium text-gray-900 mb-2">Mode Preferences</h4>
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