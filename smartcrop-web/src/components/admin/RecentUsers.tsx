'use client'

import { Card } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { type AdminUserListResponse } from '@/lib/api'
import { Users, ExternalLink, Shield, User } from 'lucide-react'

interface RecentUsersProps {
  users: AdminUserListResponse[]
  onViewAll?: () => void
}

export function RecentUsers({ users, onViewAll }: RecentUsersProps) {
  const formatDate = (dateString: string) => {
    return new Intl.DateTimeFormat('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric'
    }).format(new Date(dateString))
  }

  const getStatusBadge = (status: string) => {
    const styles = {
      active: 'bg-green-100 text-green-800',
      suspended: 'bg-red-100 text-red-800',
      deleted: 'bg-gray-100 text-gray-800'
    }
    
    return (
      <span className={`px-2 py-1 text-xs font-medium rounded-full ${styles[status as keyof typeof styles] || styles.active}`}>
        {status}
      </span>
    )
  }

  const getRoleBadge = (role: string) => {
    return role === 'admin' ? (
      <div className="flex items-center text-red-600">
        <Shield className="h-3 w-3 mr-1" />
        <span className="text-xs font-medium">Admin</span>
      </div>
    ) : (
      <div className="flex items-center text-gray-600">
        <User className="h-3 w-3 mr-1" />
        <span className="text-xs font-medium">User</span>
      </div>
    )
  }

  return (
    <Card className="p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center">
          <Users className="h-5 w-5 mr-2 text-blue-600" />
          <h3 className="text-lg font-semibold">Recent Users</h3>
        </div>
        {onViewAll && (
          <Button onClick={onViewAll} variant="outline" size="sm">
            <ExternalLink className="h-4 w-4 mr-2" />
            View All
          </Button>
        )}
      </div>

      <div className="space-y-4">
        {users.length === 0 ? (
          <p className="text-gray-500 text-center py-8">No recent users found</p>
        ) : (
          users.map((user) => (
            <div key={user.id} className="flex items-center justify-between p-3 border rounded-lg hover:shadow-sm transition-shadow">
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-1">
                  <p className="text-sm font-medium text-gray-900 truncate">
                    {user.full_name || 'Unnamed User'}
                  </p>
                  {getRoleBadge(user.role)}
                </div>
                <p className="text-sm text-gray-500 truncate">{user.email}</p>
                <div className="flex items-center gap-4 mt-2 text-xs text-gray-500">
                  <span>Joined {formatDate(user.created_at)}</span>
                  <span>{user.total_extractions} extractions</span>
                  <span>{user.points_balance} points</span>
                </div>
              </div>
              <div className="flex items-center gap-2 ml-4">
                {getStatusBadge(user.status)}
                <div className="text-right">
                  <p className="text-xs text-gray-500">{user.auth_provider}</p>
                  {user.last_login_at && (
                    <p className="text-xs text-gray-400">
                      Last: {formatDate(user.last_login_at)}
                    </p>
                  )}
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </Card>
  )
}