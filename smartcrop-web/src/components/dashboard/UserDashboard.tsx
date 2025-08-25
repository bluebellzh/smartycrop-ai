'use client'

import { useState, useEffect } from 'react'
import { User } from '@/lib/api'
import { UserProfileCard } from './UserProfileCard'
import { PointsBalance } from './PointsBalance'
import { SubscriptionManagement } from './SubscriptionManagement'
import { UsageStats } from './UsageStats'
import { TransactionHistory } from './TransactionHistory'
import { AccountSettings } from './AccountSettings'
import { UserGallery } from './UserGallery'
import { DashboardSkeleton } from './SkeletonLoader'
import { useAuth } from '@/contexts/AuthContext'
import { useRouter } from 'next/navigation'
import { Button } from '@/components/ui/button'
import { ArrowLeft, Home, BarChart3, CreditCard, Settings, Images } from 'lucide-react'
import { fetchPricingConfig } from '@/lib/pricing-api'

interface UserDashboardProps {
  user: User
}

export function UserDashboard({ user: initialUser }: UserDashboardProps) {
  const { user, refreshUser } = useAuth()
  const router = useRouter()
  const [activeTab, setActiveTab] = useState('overview')
  const [isRefreshing, setIsRefreshing] = useState(false)
  const [freeCredits, setFreeCredits] = useState(10)
  
  // Use the user from auth context if available, fallback to prop
  const currentUser = user || initialUser
  
  // Fetch free credits configuration
  useEffect(() => {
    const fetchCredits = async () => {
      try {
        const config = await fetchPricingConfig()
        setFreeCredits(config.free_points_signup)
      } catch (error) {
        console.error('Failed to fetch pricing config:', error)
      }
    }
    fetchCredits()
  }, [])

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
    { id: 'overview', label: 'Overview', icon: Home },
    { id: 'gallery', label: 'Gallery', icon: Images },
    { id: 'usage', label: 'Usage Stats', icon: BarChart3 },
    { id: 'transactions', label: 'Transactions', icon: CreditCard },
    { id: 'settings', label: 'Settings', icon: Settings },
  ]

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50">
      {/* Header */}
      <div className="bg-white border-b border-slate-200 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="pt-4">
            <Button
              variant="ghost"
              onClick={() => router.push('/')}
              className="mb-4"
            >
              <ArrowLeft className="mr-2 h-4 w-4" />
              Back to Home
            </Button>
          </div>
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-4">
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
                    flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200
                    ${activeTab === tab.id
                      ? 'bg-blue-100 text-blue-700 shadow-sm'
                      : 'text-gray-600 hover:text-gray-900 hover:bg-gray-50'
                    }
                  `}
                >
                  <tab.icon className="h-4 w-4" />
                  <span className="hidden sm:inline">{tab.label}</span>
                </button>
              ))}
            </nav>
          </div>
        </div>
      </div>

      {/* Unverified Email Banner */}
      {!currentUser.email_verified && (
        <div className="bg-yellow-50 border-b border-yellow-200">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center">
                <div className="flex-shrink-0">
                  <svg className="h-5 w-5 text-yellow-400" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                  </svg>
                </div>
                <div className="ml-3">
                  <p className="text-sm text-yellow-700">
                    <span className="font-medium">Email not verified!</span> Please check your email and click the verification link to receive your {freeCredits} free credits.
                  </p>
                </div>
              </div>
              <div className="ml-3">
                <Button
                  size="sm"
                  variant="outline"
                  onClick={() => router.push('/verify-email')}
                  className="text-yellow-700 hover:bg-yellow-100 border-yellow-300"
                >
                  Resend Email
                </Button>
              </div>
            </div>
          </div>
        </div>
      )}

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

        {activeTab === 'gallery' && (
          <div className="animate-in fade-in duration-500">
            <UserGallery />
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