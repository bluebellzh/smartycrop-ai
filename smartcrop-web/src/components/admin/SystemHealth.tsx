'use client'

import { Card } from '@/components/ui/card'
import { CheckCircle, AlertCircle, XCircle, Database, Server, HardDrive } from 'lucide-react'

interface SystemHealthProps {
  health: {
    database: string
    redis: string
    storage: string
    last_check: string
  }
}

export function SystemHealth({ health }: SystemHealthProps) {
  const getHealthIcon = (status: string) => {
    switch (status.toLowerCase()) {
      case 'healthy':
        return <CheckCircle className="h-4 w-4 text-green-600" />
      case 'warning':
        return <AlertCircle className="h-4 w-4 text-yellow-600" />
      case 'error':
      case 'unhealthy':
        return <XCircle className="h-4 w-4 text-red-600" />
      default:
        return <AlertCircle className="h-4 w-4 text-gray-600" />
    }
  }

  const getHealthBadge = (status: string) => {
    const styles = {
      healthy: 'bg-green-100 text-green-800',
      warning: 'bg-yellow-100 text-yellow-800',
      error: 'bg-red-100 text-red-800',
      unhealthy: 'bg-red-100 text-red-800'
    }
    
    return (
      <span className={`px-2 py-1 text-xs font-medium rounded-full ${styles[status.toLowerCase() as keyof typeof styles] || 'bg-gray-100 text-gray-800'}`}>
        {status}
      </span>
    )
  }

  const formatLastCheck = (dateString: string) => {
    const date = new Date(dateString)
    const now = new Date()
    const diffMs = now.getTime() - date.getTime()
    const diffMins = Math.floor(diffMs / (1000 * 60))
    
    if (diffMins < 1) return 'Just now'
    if (diffMins < 60) return `${diffMins} minutes ago`
    if (diffMins < 1440) return `${Math.floor(diffMins / 60)} hours ago`
    return date.toLocaleDateString()
  }

  const services = [
    {
      name: 'Database',
      status: health.database,
      icon: Database,
      description: 'PostgreSQL connection'
    },
    {
      name: 'Redis',
      status: health.redis,
      icon: Server,
      description: 'Cache and sessions'
    },
    {
      name: 'Storage',
      status: health.storage,
      icon: HardDrive,
      description: 'File storage system'
    }
  ]

  const overallHealthy = services.every(service => service.status.toLowerCase() === 'healthy')

  return (
    <Card className="p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center">
          {overallHealthy ? (
            <CheckCircle className="h-5 w-5 mr-2 text-green-600" />
          ) : (
            <AlertCircle className="h-5 w-5 mr-2 text-yellow-600" />
          )}
          <h3 className="text-lg font-semibold">System Health</h3>
        </div>
        <div className="text-sm text-gray-500">
          Last check: {formatLastCheck(health.last_check)}
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {services.map((service) => (
          <div key={service.name} className="flex items-center justify-between p-3 border rounded-lg">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-full bg-gray-100">
                <service.icon className="h-4 w-4 text-gray-600" />
              </div>
              <div>
                <p className="text-sm font-medium text-gray-900">{service.name}</p>
                <p className="text-xs text-gray-500">{service.description}</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              {getHealthIcon(service.status)}
              {getHealthBadge(service.status)}
            </div>
          </div>
        ))}
      </div>

      {!overallHealthy && (
        <div className="mt-4 p-3 bg-yellow-50 border border-yellow-200 rounded-lg">
          <p className="text-sm text-yellow-800">
            ⚠️ Some services are experiencing issues. Check system logs for details.
          </p>
        </div>
      )}
    </Card>
  )
}