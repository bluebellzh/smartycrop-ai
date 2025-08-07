'use client'

import { useState } from 'react'
import { User, apiClient } from '@/lib/api'
import { Card, CardContent, CardHeader } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { toast } from '@/lib/toast'
import Image from 'next/image'

interface UserProfileCardProps {
  user: User
  onUpdate: () => void
}

export function UserProfileCard({ user, onUpdate }: UserProfileCardProps) {
  const [isEditing, setIsEditing] = useState(false)
  const [formData, setFormData] = useState({
    full_name: user.full_name || '',
  })

  const getProviderColor = (provider: string) => {
    switch (provider) {
      case 'google':
        return 'bg-red-100 text-red-800'
      case 'facebook':
        return 'bg-blue-100 text-blue-800'
      case 'apple':
        return 'bg-gray-100 text-gray-800'
      default:
        return 'bg-purple-100 text-purple-800'
    }
  }

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    })
  }

  return (
    <Card className="overflow-hidden bg-gradient-to-r from-white to-slate-50 border-slate-200 shadow-lg">
      <CardHeader className="pb-4">
        <div className="flex items-start justify-between">
          <div className="flex items-center space-x-4">
            {user.avatar_url ? (
              <Image
                src={user.avatar_url}
                alt={user.full_name || user.email}
                width={80}
                height={80}
                className="h-20 w-20 rounded-full object-cover ring-4 ring-white shadow-lg"
              />
            ) : (
              <div className="h-20 w-20 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center ring-4 ring-white shadow-lg">
                <span className="text-2xl font-bold text-white">
                  {(user.full_name || user.email)[0].toUpperCase()}
                </span>
              </div>
            )}
            
            <div className="space-y-2">
              <div>
                <h2 className="text-2xl font-bold text-gray-900">
                  {user.full_name || 'Anonymous User'}
                </h2>
                <p className="text-gray-600">{user.email}</p>
              </div>
              
              <div className="flex flex-wrap gap-2">
                <span className={`px-3 py-1 rounded-full text-xs font-medium ${getProviderColor(user.auth_provider)}`}>
                  {user.auth_provider}
                </span>
                {user.email_verified ? (
                  <span className="px-3 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800">
                    ✓ Verified
                  </span>
                ) : (
                  <span className="px-3 py-1 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800">
                    ⚠️ Unverified Email
                  </span>
                )}
                {user.role === 'admin' && (
                  <span className="px-3 py-1 rounded-full text-xs font-medium bg-purple-100 text-purple-800">
                    Admin
                  </span>
                )}
              </div>
            </div>
          </div>

          <Button
            variant="outline"
            size="sm"
            onClick={() => setIsEditing(!isEditing)}
            className="hover:bg-blue-50 hover:border-blue-300"
          >
            {isEditing ? 'Cancel' : 'Edit'}
          </Button>
        </div>
      </CardHeader>

      <CardContent>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 text-sm">
          <div className="space-y-1">
            <p className="font-medium text-gray-900">Member Since</p>
            <p className="text-gray-600">{formatDate(user.created_at)}</p>
          </div>
          
          {user.last_login_at && (
            <div className="space-y-1">
              <p className="font-medium text-gray-900">Last Login</p>
              <p className="text-gray-600">{formatDate(user.last_login_at)}</p>
            </div>
          )}
          
          <div className="space-y-1">
            <p className="font-medium text-gray-900">Points Balance</p>
            <p className="text-2xl font-bold text-blue-600">{user.points_balance}</p>
          </div>
        </div>

        {isEditing && (
          <div className="mt-6 pt-6 border-t border-gray-200">
            <div className="max-w-md space-y-4">
              <div>
                <label htmlFor="full_name" className="block text-sm font-medium text-gray-700 mb-1">
                  Full Name
                </label>
                <input
                  type="text"
                  id="full_name"
                  value={formData.full_name}
                  onChange={(e) => setFormData({ ...formData, full_name: e.target.value })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  placeholder="Enter your full name"
                />
              </div>
              
              <div className="flex gap-2">
                <Button
                  onClick={async () => {
                    try {
                      await apiClient.updateProfile({
                        full_name: formData.full_name
                      })
                      toast.success('Profile updated successfully!')
                      setIsEditing(false)
                      onUpdate()
                    } catch (error: unknown) {
                      toast.error(`Failed to update profile: ${(error as Error).message}`)
                    }
                  }}
                  className="bg-blue-600 hover:bg-blue-700"
                >
                  Save Changes
                </Button>
                <Button
                  variant="outline"
                  onClick={() => {
                    setIsEditing(false)
                    setFormData({ full_name: user.full_name || '' })
                  }}
                >
                  Cancel
                </Button>
              </div>
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  )
}