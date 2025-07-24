'use client'

import { useState, useEffect } from 'react'
import { User } from '@/lib/api'
import { UserProfileCard } from './UserProfileCard'
import { PointsBalance } from './PointsBalance'
import { SubscriptionManagement } from './SubscriptionManagement'
import { UsageStats } from './UsageStats'
import { TransactionHistory } from './TransactionHistory'
import { AccountSettings } from './AccountSettings'
import { DashboardSkeleton } from './SkeletonLoader'
import { useAuth } from '@/contexts/AuthContext'
import { useRouter } from 'next/navigation'
import { Button } from '@/components/ui/button'

interface UserDashboardProps {
  user: User
}

export function UserDashboard({ user: initialUser }: UserDashboardProps) {
  const { user, refreshUser } = useAuth()
  const router = useRouter()
  const [activeTab, setActiveTab] = useState('overview')
  const [isRefreshing, setIsRefreshing] = useState(false)
  
  // Use the user from auth context if available, fallback to prop
  const currentUser = user || initialUser

  const handleUserUpdate = async () => {
    setIsRefreshing(true)
    try {
      await refreshUser()
    } catch (error) {
      console.error('Failed to refresh user data:', error)
    } finally {
      setIsRefreshing(false)
    }
  }

  if (!currentUser) {
    return <DashboardSkeleton />
  }

  const tabs = [
    { id: 'overview', label: 'Overview', icon: '🏠' },
    { id: 'usage', label: 'Usage Stats', icon: '📊' },
    { id: 'transactions', label: 'Transactions', icon: '💳' },
    { id: 'settings', label: 'Settings', icon: '⚙️' },
  ]

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50">
      {/* Header */}
      <div className="bg-white border-b border-slate-200 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-4">
              <Button
                variant="outline"
                onClick={() => router.push('/')}
                className="flex items-center gap-2 text-gray-600 hover:text-gray-900"
              >
                <span>←</span>
                <span className="hidden sm:inline">Back to Home</span>
              </Button>
              <div className="h-6 w-px bg-gray-300"></div>
              <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
              {isRefreshing && (
                <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-blue-600"></div>
              )}
            </div>
            
            {/* Tab Navigation */}
            <nav className="flex space-x-1">
              {tabs.map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`
                    px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200
                    ${activeTab === tab.id
                      ? 'bg-blue-100 text-blue-700 shadow-sm'
                      : 'text-gray-600 hover:text-gray-900 hover:bg-gray-50'
                    }
                  `}
                >
                  <span className="mr-2">{tab.icon}</span>
                  <span className="hidden sm:inline">{tab.label}</span>
                </button>
              ))}
            </nav>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {activeTab === 'overview' && (
          <div className="space-y-8 animate-in fade-in duration-500">
            {/* Profile Card */}
            <UserProfileCard 
              user={currentUser}
              onUpdate={handleUserUpdate}
            />

            {/* Points and Subscription Grid */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <PointsBalance 
                user={currentUser}
                onUpdate={handleUserUpdate}
              />
              <SubscriptionManagement 
                user={currentUser}
                onUpdate={handleUserUpdate}
              />
            </div>

            {/* Quick Stats */}
            <UsageStats user={currentUser} />
          </div>
        )}

        {activeTab === 'usage' && (
          <div className="animate-in fade-in duration-500">
            <UsageStats user={currentUser} detailed />
          </div>
        )}

        {activeTab === 'transactions' && (
          <div className="animate-in fade-in duration-500">
            <TransactionHistory user={currentUser} />
          </div>
        )}

        {activeTab === 'settings' && (
          <div className="animate-in fade-in duration-500">
            <AccountSettings 
              user={currentUser}
              onUpdate={handleUserUpdate}
            />
          </div>
        )}
      </div>
    </div>
  )
}