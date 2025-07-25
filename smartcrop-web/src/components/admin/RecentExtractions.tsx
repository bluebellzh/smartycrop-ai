'use client'

import { Card } from '@/components/ui/card'
import { Activity, Clock, CheckCircle, XCircle, AlertCircle, Droplet } from 'lucide-react'

interface RecentExtractionsProps {
  extractions: Array<{
    id: string
    user_email: string
    status: string
    created_at: string
    processing_time?: number
    is_watermarked: boolean
  }>
}

export function RecentExtractions({ extractions }: RecentExtractionsProps) {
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
        return <Clock className="h-4 w-4 text-blue-600 animate-pulse" />
      default:
        return <AlertCircle className="h-4 w-4 text-yellow-600" />
    }
  }

  const getStatusBadge = (status: string) => {
    const styles = {
      completed: 'bg-green-100 text-green-800',
      failed: 'bg-red-100 text-red-800',
      processing: 'bg-blue-100 text-blue-800',
      pending: 'bg-yellow-100 text-yellow-800'
    }
    
    return (
      <span className={`px-2 py-1 text-xs font-medium rounded-full ${styles[status.toLowerCase() as keyof typeof styles] || styles.pending}`}>
        {status}
      </span>
    )
  }

  const formatProcessingTime = (time?: number) => {
    if (!time) return null
    return time < 1 ? `${Math.round(time * 1000)}ms` : `${time.toFixed(1)}s`
  }

  return (
    <Card className="p-6">
      <div className="flex items-center mb-6">
        <Activity className="h-5 w-5 mr-2 text-green-600" />
        <h3 className="text-lg font-semibold">Recent Extractions</h3>
      </div>

      <div className="space-y-3">
        {extractions.length === 0 ? (
          <p className="text-gray-500 text-center py-8">No recent extractions found</p>
        ) : (
          extractions.map((extraction) => (
            <div key={extraction.id} className="flex items-center justify-between p-3 border rounded-lg hover:shadow-sm transition-shadow">
              <div className="flex items-center gap-3 flex-1 min-w-0">
                {getStatusIcon(extraction.status)}
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1">
                    <p className="text-sm font-medium text-gray-900 truncate">
                      {extraction.user_email === 'anonymous' ? 'Anonymous User' : extraction.user_email}
                    </p>
                    {extraction.is_watermarked && (
                      <div className="flex items-center text-blue-600" title="Watermarked">
                        <Droplet className="h-3 w-3" />
                      </div>
                    )}
                  </div>
                  <div className="flex items-center gap-4 text-xs text-gray-500">
                    <span>{formatDate(extraction.created_at)}</span>
                    {extraction.processing_time && (
                      <span>{formatProcessingTime(extraction.processing_time)}</span>
                    )}
                    <span className="truncate font-mono text-gray-400">
                      {extraction.id.substring(0, 8)}...
                    </span>
                  </div>
                </div>
              </div>
              <div className="ml-4">
                {getStatusBadge(extraction.status)}
              </div>
            </div>
          ))
        )}
      </div>
    </Card>
  )
}