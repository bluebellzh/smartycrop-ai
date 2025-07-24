'use client'

import { useState } from 'react'
import { User, apiClient } from '@/lib/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { useAuth } from '@/contexts/AuthContext'
import { toast } from '@/lib/toast'
import { User2, Info } from 'lucide-react'

interface AccountSettingsProps {
  user: User
  onUpdate: () => void
}

export function AccountSettings({ user, onUpdate }: AccountSettingsProps) {
  const { logout } = useAuth()
  const [isEditing, setIsEditing] = useState(false)
  const [formData, setFormData] = useState({
    full_name: user.full_name || '',
    email: user.email,
  })
  const [isLoading, setIsLoading] = useState(false)

  const handleSave = async () => {
    setIsLoading(true)
    try {
      await apiClient.updateProfile({
        full_name: formData.full_name
      })
      
      toast.success('Profile updated successfully!')
      setIsEditing(false)
      onUpdate()
    } catch (error: any) {
      console.error('Failed to update profile:', error)
      toast.error(`Failed to update profile: ${error.message}`)
    } finally {
      setIsLoading(false)
    }
  }

  const handleDeleteAccount = async () => {
    const confirmed = confirm(
      'Are you sure you want to delete your account?\n\n' +
      'This action cannot be undone. All your data will be permanently deleted.'
    )
    
    if (!confirmed) return

    const doubleConfirm = confirm(
      'This is your final warning!\n\n' +
      'Type DELETE in the next prompt to confirm account deletion.'
    )
    
    if (!doubleConfirm) return

    const deleteConfirmation = prompt('Type DELETE to confirm:')
    if (deleteConfirmation !== 'DELETE') {
      toast.info('Account deletion cancelled.')
      return
    }

    try {
      // TODO: Implement API call to delete account
      toast.info('Account deletion functionality will be implemented with backend API')
      logout()
    } catch (error) {
      console.error('Failed to delete account:', error)
      toast.error('Failed to delete account. Please try again.')
    }
  }

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  return (
    <div className="space-y-6">
      {/* Profile Settings */}
      <Card>
        <CardHeader>
          <CardTitle className="text-xl flex items-center gap-2">
            <User2 className="h-5 w-5" />
            Profile Settings
          </CardTitle>
          <p className="text-gray-600">Manage your personal information</p>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <label htmlFor="full_name" className="block text-sm font-medium text-gray-700 mb-2">
                Full Name
              </label>
              <input
                type="text"
                id="full_name"
                value={formData.full_name}
                onChange={(e) => setFormData({ ...formData, full_name: e.target.value })}
                disabled={!isEditing}
                className={`
                  w-full px-3 py-2 border rounded-lg
                  ${isEditing 
                    ? 'border-gray-300 focus:ring-2 focus:ring-blue-500 focus:border-blue-500' 
                    : 'border-gray-200 bg-gray-50 text-gray-600'
                  }
                `}
                placeholder="Enter your full name"
              />
            </div>

            <div>
              <label htmlFor="email" className="block text-sm font-medium text-gray-700 mb-2">
                Email Address
              </label>
              <input
                type="email"
                id="email"
                value={formData.email}
                disabled
                className="w-full px-3 py-2 border border-gray-200 bg-gray-50 text-gray-600 rounded-lg"
              />
              <p className="text-xs text-gray-500 mt-1">
                Email cannot be changed. Contact support if needed.
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3 pt-4 border-t">
            {!isEditing ? (
              <Button
                onClick={() => setIsEditing(true)}
                className="bg-blue-600 hover:bg-blue-700"
              >
                Edit Profile
              </Button>
            ) : (
              <>
                <Button
                  onClick={handleSave}
                  disabled={isLoading}
                  className="bg-green-600 hover:bg-green-700"
                >
                  {isLoading ? (
                    <div className="flex items-center gap-2">
                      <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                      Saving...
                    </div>
                  ) : (
                    'Save Changes'
                  )}
                </Button>
                <Button
                  variant="outline"
                  onClick={() => {
                    setIsEditing(false)
                    setFormData({
                      full_name: user.full_name || '',
                      email: user.email,
                    })
                  }}
                  disabled={isLoading}
                >
                  Cancel
                </Button>
              </>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Account Information */}
      <Card>
        <CardHeader>
          <CardTitle className="text-xl flex items-center gap-2">
            <Info className="h-5 w-5" />
            Account Information
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <h4 className="font-medium text-gray-900 mb-2">Account Details</h4>
              <dl className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <dt className="text-gray-600">User ID:</dt>
                  <dd className="font-mono text-gray-900">{user.id}</dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-gray-600">Account Status:</dt>
                  <dd className="font-medium text-green-600">
                    {user.status === 'active' ? 'Active' : user.status}
                  </dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-gray-600">Email Verified:</dt>
                  <dd className={`font-medium ${user.email_verified ? 'text-green-600' : 'text-red-600'}`}>
                    {user.email_verified ? 'Yes' : 'No'}
                  </dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-gray-600">Authentication:</dt>
                  <dd className="font-medium text-gray-900 capitalize">{user.auth_provider}</dd>
                </div>
              </dl>
            </div>

            <div>
              <h4 className="font-medium text-gray-900 mb-2">Activity</h4>
              <dl className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <dt className="text-gray-600">Member Since:</dt>
                  <dd className="text-gray-900">{formatDate(user.created_at)}</dd>
                </div>
                {user.last_login_at && (
                  <div className="flex justify-between">
                    <dt className="text-gray-600">Last Login:</dt>
                    <dd className="text-gray-900">{formatDate(user.last_login_at)}</dd>
                  </div>
                )}
                <div className="flex justify-between">
                  <dt className="text-gray-600">Current Points:</dt>
                  <dd className="font-bold text-blue-600">{user.points_balance}</dd>
                </div>
              </dl>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Privacy & Security */}
      <Card>
        <CardHeader>
          <CardTitle className="text-xl flex items-center gap-2">
            🔒 Privacy & Security
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
            <h4 className="font-medium text-blue-900 mb-2">Data Privacy</h4>
            <p className="text-sm text-blue-800">
              We protect your privacy and only store necessary data to provide our services. 
              Your uploaded images are automatically deleted after processing.
            </p>
          </div>

          <div className="bg-green-50 border border-green-200 rounded-lg p-4">
            <h4 className="font-medium text-green-900 mb-2">Secure Processing</h4>
            <p className="text-sm text-green-800">
              All image processing happens on secure servers with end-to-end encryption. 
              Your data is never shared with third parties.
            </p>
          </div>
        </CardContent>
      </Card>

      {/* Danger Zone */}
      <Card className="border-red-200 bg-red-50">
        <CardHeader>
          <CardTitle className="text-xl text-red-800 flex items-center gap-2">
            ⚠️ Danger Zone
          </CardTitle>
          <p className="text-red-700">
            Irreversible and destructive actions
          </p>
        </CardHeader>
        <CardContent>
          <div className="bg-white rounded-lg p-4 border border-red-200">
            <h4 className="font-medium text-gray-900 mb-2">Delete Account</h4>
            <p className="text-sm text-gray-600 mb-4">
              Permanently delete your account and all associated data. This action cannot be undone.
            </p>
            <Button
              onClick={handleDeleteAccount}
              className="bg-red-600 hover:bg-red-700 text-white"
            >
              Delete My Account
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}