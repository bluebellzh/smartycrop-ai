'use client'

import { useState, useEffect } from 'react'
import { useAdminUserDetails } from '@/hooks/useAdmin'
import { apiClient } from '@/lib/api'
import { Dialog, DialogContent, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import { Card } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import { 
  User, Mail, Activity, CreditCard, 
  Shield, Edit, Save, X, Key 
} from 'lucide-react'

interface UserDetailsModalProps {
  userId: string
  isOpen: boolean
  onClose: () => void
  onUserUpdated: () => void
}

export function UserDetailsModal({ userId, isOpen, onClose, onUserUpdated }: UserDetailsModalProps) {
  const { user, loading, error } = useAdminUserDetails(userId)
  const [isEditing, setIsEditing] = useState(false)
  const [editForm, setEditForm] = useState({
    full_name: '',
    role: 'user' as 'user' | 'admin',
    status: 'active' as 'active' | 'suspended' | 'deleted',
    points_balance: 0
  })
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    if (user) {
      setEditForm({
        full_name: user.full_name || '',
        role: user.role,
        status: user.status,
        points_balance: user.points_balance
      })
    }
  }, [user])

  const handleSave = async () => {
    if (!user) return
    
    setSaving(true)
    try {
      await apiClient.admin.updateUser(user.id, editForm)
      setIsEditing(false)
      onUserUpdated()
    } catch (error) {
      console.error('Failed to update user:', error)
      alert('Failed to update user. Please try again.')
    } finally {
      setSaving(false)
    }
  }

  const formatDate = (dateString: string) => {
    return new Intl.DateTimeFormat('en-US', {
      year: 'numeric',
      month: 'long', 
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    }).format(new Date(dateString))
  }

  const getStatusBadge = (status: string) => {
    const variants = {
      active: 'default',
      suspended: 'destructive',
      deleted: 'secondary'
    } as const
    
    return (
      <Badge variant={variants[status as keyof typeof variants] || 'default'}>
        {status}
      </Badge>
    )
  }

  if (loading) {
    return (
      <Dialog open={isOpen} onOpenChange={onClose}>
        <DialogContent className="max-w-4xl max-h-[80vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>Loading User Details...</DialogTitle>
          </DialogHeader>
          <div className="space-y-4">
            <div className="animate-pulse">
              <div className="h-8 bg-gray-200 rounded mb-4"></div>
              <div className="space-y-2">
                <div className="h-4 bg-gray-200 rounded"></div>
                <div className="h-4 bg-gray-200 rounded w-3/4"></div>
              </div>
            </div>
          </div>
        </DialogContent>
      </Dialog>
    )
  }

  if (error || !user) {
    return (
      <Dialog open={isOpen} onOpenChange={onClose}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Error</DialogTitle>
          </DialogHeader>
          <div className="text-center py-8">
            <p className="text-red-600 mb-4">{error || 'User not found'}</p>
            <Button onClick={onClose}>Close</Button>
          </div>
        </DialogContent>
      </Dialog>
    )
  }

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent className="max-w-4xl max-h-[80vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            <User className="h-5 w-5" />
            User Details: {user.full_name || user.email}
            <div className="ml-auto flex items-center gap-2">
              {getStatusBadge(user.status)}
              {user.role === 'admin' && (
                <Badge variant="outline" className="text-red-600">
                  <Shield className="h-3 w-3 mr-1" />
                  Admin
                </Badge>
              )}
            </div>
          </DialogTitle>
        </DialogHeader>

        <div className="space-y-6">
          {/* Basic Information */}
          <Card className="p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold">Basic Information</h3>
              {!isEditing ? (
                <Button onClick={() => setIsEditing(true)} variant="outline" size="sm">
                  <Edit className="h-4 w-4 mr-2" />
                  Edit
                </Button>
              ) : (
                <div className="flex gap-2">
                  <Button onClick={handleSave} disabled={saving} size="sm">
                    <Save className="h-4 w-4 mr-2" />
                    {saving ? 'Saving...' : 'Save'}
                  </Button>
                  <Button onClick={() => setIsEditing(false)} variant="outline" size="sm">
                    <X className="h-4 w-4 mr-2" />
                    Cancel
                  </Button>
                </div>
              )}
            </div>

            <div className="grid grid-cols-2 gap-6">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Full Name
                </label>
                {isEditing ? (
                  <Input
                    value={editForm.full_name}
                    onChange={(e) => setEditForm({ ...editForm, full_name: e.target.value })}
                    placeholder="Enter full name"
                  />
                ) : (
                  <p className="text-sm text-gray-900">{user.full_name || 'Not set'}</p>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Email
                </label>
                <div className="flex items-center gap-2">
                  <Mail className="h-4 w-4 text-gray-400" />
                  <p className="text-sm text-gray-900">{user.email}</p>
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Role
                </label>
                {isEditing ? (
                  <select
                    value={editForm.role}
                    onChange={(e) => setEditForm({ ...editForm, role: e.target.value as 'user' | 'admin' })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm"
                  >
                    <option value="user">User</option>
                    <option value="admin">Admin</option>
                  </select>
                ) : (
                  <p className="text-sm text-gray-900 capitalize">{user.role}</p>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Status
                </label>
                {isEditing ? (
                  <select
                    value={editForm.status}
                    onChange={(e) => setEditForm({ ...editForm, status: e.target.value as 'active' | 'suspended' | 'deleted' })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm"
                  >
                    <option value="active">Active</option>
                    <option value="suspended">Suspended</option>
                    <option value="deleted">Deleted</option>
                  </select>
                ) : (
                  <p className="text-sm text-gray-900 capitalize">{user.status}</p>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Points Balance
                </label>
                {isEditing ? (
                  <Input
                    type="number"
                    value={editForm.points_balance}
                    onChange={(e) => setEditForm({ ...editForm, points_balance: parseInt(e.target.value) || 0 })}
                    min="0"
                  />
                ) : (
                  <div className="flex items-center gap-2">
                    <CreditCard className="h-4 w-4 text-gray-400" />
                    <p className="text-sm text-gray-900">{user.points_balance} points</p>
                  </div>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Auth Provider
                </label>
                <p className="text-sm text-gray-900 capitalize">{user.auth_provider}</p>
              </div>
            </div>

            <div className="mt-6 pt-6 border-t grid grid-cols-3 gap-6 text-sm text-gray-600">
              <div>
                <p className="font-medium">Joined</p>
                <p>{formatDate(user.created_at)}</p>
              </div>
              {user.last_login_at && (
                <div>
                  <p className="font-medium">Last Login</p>
                  <p>{formatDate(user.last_login_at)}</p>
                </div>
              )}
              <div>
                <p className="font-medium">API Keys</p>
                <p>{user.api_keys_count} active</p>
              </div>
            </div>
          </Card>

          {/* Activity Summary */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <Card className="p-4">
              <div className="flex items-center gap-2 mb-2">
                <Activity className="h-4 w-4 text-blue-600" />
                <h4 className="font-semibold">Extractions</h4>
              </div>
              <p className="text-2xl font-bold">{user.total_extractions}</p>
              <p className="text-sm text-gray-500">Total extractions</p>
            </Card>

            <Card className="p-4">
              <div className="flex items-center gap-2 mb-2">
                <CreditCard className="h-4 w-4 text-purple-600" />
                <h4 className="font-semibold">Points Used</h4>
              </div>
              <p className="text-2xl font-bold">{user.total_points_used}</p>
              <p className="text-sm text-gray-500">Total points spent</p>
            </Card>

            <Card className="p-4">
              <div className="flex items-center gap-2 mb-2">
                <Key className="h-4 w-4 text-gray-600" />
                <h4 className="font-semibold">API Keys</h4>
              </div>
              <p className="text-2xl font-bold">{user.api_keys_count}</p>
              <p className="text-sm text-gray-500">Active keys</p>
            </Card>
          </div>

          {/* Recent Activity */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Recent Extractions */}
            <Card className="p-6">
              <h4 className="font-semibold mb-4">Recent Extractions</h4>
              <div className="space-y-3">
                {user.recent_extractions.length === 0 ? (
                  <p className="text-gray-500 text-sm">No recent extractions</p>
                ) : (
                  user.recent_extractions.map((extraction) => (
                    <div key={extraction.id} className="flex items-center justify-between p-2 border rounded">
                      <div>
                        <p className="text-sm font-medium">{extraction.status}</p>
                        <p className="text-xs text-gray-500">
                          {formatDate(extraction.created_at)}
                        </p>
                      </div>
                      <div className="text-right">
                        {extraction.processing_time && (
                          <p className="text-xs text-gray-500">
                            {extraction.processing_time.toFixed(1)}s
                          </p>
                        )}
                        {extraction.is_watermarked && (
                          <Badge variant="outline" className="text-xs">
                            Watermarked
                          </Badge>
                        )}
                      </div>
                    </div>
                  ))
                )}
              </div>
            </Card>

            {/* Recent Transactions */}
            <Card className="p-6">
              <h4 className="font-semibold mb-4">Recent Transactions</h4>
              <div className="space-y-3">
                {user.recent_transactions.length === 0 ? (
                  <p className="text-gray-500 text-sm">No recent transactions</p>
                ) : (
                  user.recent_transactions.map((transaction) => (
                    <div key={transaction.id} className="flex items-center justify-between p-2 border rounded">
                      <div>
                        <p className="text-sm font-medium capitalize">{transaction.type}</p>
                        <p className="text-xs text-gray-500">
                          {formatDate(transaction.created_at)}
                        </p>
                        {transaction.description && (
                          <p className="text-xs text-gray-500">{transaction.description}</p>
                        )}
                      </div>
                      <div className="text-right">
                        <p className={`text-sm font-medium ${transaction.amount > 0 ? 'text-green-600' : 'text-red-600'}`}>
                          {transaction.amount > 0 ? '+' : ''}{transaction.amount}
                        </p>
                        <p className="text-xs text-gray-500">
                          Balance: {transaction.balance_after}
                        </p>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </Card>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  )
}