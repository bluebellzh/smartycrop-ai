'use client'

import { useState } from 'react'
import { useAdmin } from '@/hooks/useAdmin'
import { AdminDashboard } from './AdminDashboard'
import { UserManagement } from './UserManagement'
import { Card } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { 
  LayoutDashboard, Users, BarChart3, Settings,
  Shield, AlertTriangle 
} from 'lucide-react'

type AdminView = 'dashboard' | 'users' | 'stats' | 'settings'

export function AdminPanel() {
  const { isAdmin, user } = useAdmin()
  const [currentView, setCurrentView] = useState<AdminView>('dashboard')

  if (!user) {
    return (
      <Card className="p-8 text-center">
        <AlertTriangle className="h-12 w-12 text-yellow-500 mx-auto mb-4" />
        <h2 className="text-xl font-semibold mb-2">Authentication Required</h2>
        <p className="text-gray-600">Please log in to access the admin panel.</p>
      </Card>
    )
  }

  if (!isAdmin) {
    return (
      <Card className="p-8 text-center">
        <Shield className="h-12 w-12 text-red-500 mx-auto mb-4" />
        <h2 className="text-xl font-semibold mb-2">Access Denied</h2>
        <p className="text-gray-600">
          You need admin privileges to access this panel.
        </p>
        <p className="text-sm text-gray-500 mt-2">
          Current role: <span className="font-medium capitalize">{user.role}</span>
        </p>
      </Card>
    )
  }

  const navigationItems = [
    {
      id: 'dashboard' as AdminView,
      label: 'Dashboard',
      icon: LayoutDashboard,
      description: 'Overview and system stats'
    },
    {
      id: 'users' as AdminView,
      label: 'User Management',
      icon: Users,
      description: 'Manage users and permissions'
    },
    {
      id: 'stats' as AdminView,
      label: 'Analytics',
      icon: BarChart3,
      description: 'Detailed system analytics'
    },
    {
      id: 'settings' as AdminView,
      label: 'Settings',
      icon: Settings,
      description: 'System configuration'
    }
  ]

  const renderCurrentView = () => {
    switch (currentView) {
      case 'dashboard':
        return <AdminDashboard onNavigate={setCurrentView} />
      case 'users':
        return <UserManagement />
      case 'stats':
        return (
          <Card className="p-8 text-center">
            <BarChart3 className="h-12 w-12 text-blue-500 mx-auto mb-4" />
            <h2 className="text-xl font-semibold mb-2">Analytics</h2>
            <p className="text-gray-600">Detailed analytics view coming soon...</p>
          </Card>
        )
      case 'settings':
        return (
          <Card className="p-8 text-center">
            <Settings className="h-12 w-12 text-gray-500 mx-auto mb-4" />
            <h2 className="text-xl font-semibold mb-2">Settings</h2>
            <p className="text-gray-600">System settings panel coming soon...</p>
          </Card>
        )
      default:
        return <AdminDashboard onNavigate={setCurrentView} />
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center">
              <Shield className="h-8 w-8 text-red-600 mr-3" />
              <div>
                <h1 className="text-xl font-bold text-gray-900">Admin Panel</h1>
                <p className="text-sm text-gray-500">IconExtractor Management</p>
              </div>
            </div>
            <div className="flex items-center gap-4">
              <div className="text-right">
                <p className="text-sm font-medium text-gray-900">{user.full_name || user.email}</p>
                <p className="text-xs text-gray-500">Administrator</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex gap-8">
          {/* Sidebar Navigation */}
          <div className="w-64 flex-shrink-0">
            <Card className="p-4">
              <nav className="space-y-2">
                {navigationItems.map((item) => (
                  <Button
                    key={item.id}
                    onClick={() => setCurrentView(item.id)}
                    variant={currentView === item.id ? 'default' : 'ghost'}
                    className="w-full justify-start"
                  >
                    <item.icon className="h-4 w-4 mr-3" />
                    <div className="text-left">
                      <div className="font-medium">{item.label}</div>
                      <div className="text-xs text-gray-500">{item.description}</div>
                    </div>
                  </Button>
                ))}
              </nav>
            </Card>
          </div>

          {/* Main Content */}
          <div className="flex-1">
            {renderCurrentView()}
          </div>
        </div>
      </div>
    </div>
  )
}