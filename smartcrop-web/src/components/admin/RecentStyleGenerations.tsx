'use client'

import { Card } from '@/components/ui/card'
import { Palette, Clock, CheckCircle, XCircle, Loader, User } from 'lucide-react'

interface StyleJob {
  id: string
  user_email: string
  style_name: string
  status: string
  created_at: string
  processing_time?: number
  points_charged: number
}

interface RecentStyleGenerationsProps {
  styleJobs: StyleJob[]
}

export function RecentStyleGenerations({ styleJobs }: RecentStyleGenerationsProps) {
  const formatDate = (dateString: string) => {
    return new Intl.DateTimeFormat('en-US', {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    }).format(new Date(dateString))
  }

  const getStatusIcon = (status: string) => {
    switch (status.toLowerCase()) {
      case 'completed':
        return <CheckCircle className="h-4 w-4 text-green-600" />
      case 'failed':
        return <XCircle className="h-4 w-4 text-red-600" />
      case 'processing':
        return <Loader className="h-4 w-4 text-blue-600 animate-spin" />
      case 'pending':
        return <Clock className="h-4 w-4 text-yellow-600" />
      default:
        return <Clock className="h-4 w-4 text-gray-600" />
    }
  }

  const getStatusBadge = (status: string) => {
    const styles = {
      completed: 'bg-green-100 text-green-800',
      failed: 'bg-red-100 text-red-800',
      processing: 'bg-blue-100 text-blue-800',
      pending: 'bg-yellow-100 text-yellow-800',
      cancelled: 'bg-gray-100 text-gray-800'
    }
    
    return (
      <span className={`px-2 py-1 text-xs font-medium rounded-full ${styles[status.toLowerCase() as keyof typeof styles] || styles.pending}`}>
        {status}
      </span>
    )
  }

  return (
    <Card className="p-6">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center">
          <Palette className="h-5 w-5 mr-2 text-indigo-600" />
          <h3 className="text-lg font-semibold">Recent Style Generations</h3>
        </div>
        <button className="flex items-center gap-2 px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 transition-colors">
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
          </svg>
          View All
        </button>
      </div>

      <div className="space-y-3 max-h-[400px] overflow-y-auto pr-2 custom-scrollbar">
        {styleJobs.length === 0 ? (
          <p className="text-gray-500 text-center py-8">No recent style generations found</p>
        ) : (
          styleJobs.map((job) => (
            <div key={job.id} className="flex items-center justify-between p-3 border rounded-lg hover:shadow-sm transition-shadow">
              <div className="flex items-center gap-3">
                {getStatusIcon(job.status)}
                <div>
                  <div className="flex items-center gap-2">
                    {job.user_email === 'anonymous' ? (
                      <div className="flex items-center gap-1 text-sm">
                        <span className="font-medium text-gray-900">Anonymous User</span>
                        <User className="h-3 w-3 text-gray-400" />
                      </div>
                    ) : (
                      <p className="text-sm font-medium text-gray-900">{job.user_email}</p>
                    )}
                  </div>
                  <div className="flex items-center gap-3 text-xs text-gray-500 mt-1">
                    <span>{formatDate(job.created_at)}</span>
                    {job.processing_time && (
                      <span>{job.processing_time.toFixed(1)}s</span>
                    )}
                    <span className="text-indigo-600 font-medium">{job.style_name}</span>
                    <span className="text-purple-600">{job.points_charged} pts</span>
                    <span className="font-mono text-gray-400">
                      {job.id.substring(0, 8)}...
                    </span>
                  </div>
                </div>
              </div>
              <div>
                {getStatusBadge(job.status)}
              </div>
            </div>
          ))
        )}
      </div>
    </Card>
  )
}