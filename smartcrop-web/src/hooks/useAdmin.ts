'use client'

import { useState, useEffect, useCallback } from 'react'
import { useAuth } from '@/contexts/AuthContext'
import { apiClient, type AdminDashboardResponse, type AdminUserListResponse, type AdminUserDetailsResponse, type AdminSystemStatsResponse } from '@/lib/api'

export function useAdmin() {
  const { user } = useAuth()
  
  const isAdmin = user?.role === 'admin'
  
  return {
    isAdmin,
    user
  }
}

export function useAdminDashboard() {
  const [data, setData] = useState<AdminDashboardResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const { isAdmin } = useAdmin()

  const fetchDashboard = useCallback(async () => {
    if (!isAdmin) {
      setError('Admin access required')
      setLoading(false)
      return
    }

    try {
      setLoading(true)
      setError(null)
      const response = await apiClient.admin.getDashboard()
      setData(response)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch dashboard data')
    } finally {
      setLoading(false)
    }
  }, [isAdmin])

  useEffect(() => {
    fetchDashboard()
  }, [isAdmin, fetchDashboard])

  return {
    data,
    loading,
    error,
    refetch: fetchDashboard
  }
}

export function useAdminUsers() {
  const [users, setUsers] = useState<AdminUserListResponse[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const { isAdmin } = useAdmin()

  const fetchUsers = async (params?: {
    query?: string
    role?: 'user' | 'admin'
    status?: 'active' | 'suspended' | 'deleted'
    page?: number
    size?: number
  }) => {
    if (!isAdmin) {
      setError('Admin access required')
      return
    }

    try {
      setLoading(true)
      setError(null)
      const response = await apiClient.admin.getUsers(params)
      setUsers(response)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch users')
    } finally {
      setLoading(false)
    }
  }

  const updateUser = async (userId: string, updates: {
    role?: 'user' | 'admin'
    status?: 'active' | 'suspended' | 'deleted'
    points_balance?: number
    full_name?: string
  }) => {
    if (!isAdmin) {
      throw new Error('Admin access required')
    }

    try {
      await apiClient.admin.updateUser(userId, updates)
      // Refresh the users list
      await fetchUsers()
    } catch (err) {
      throw err
    }
  }

  const bulkAction = async (userIds: string[], action: 'suspend' | 'activate' | 'delete' | 'adjust_points', parameters?: { adjustment?: number }) => {
    if (!isAdmin) {
      throw new Error('Admin access required')
    }

    try {
      const response = await apiClient.admin.bulkUserAction({
        user_ids: userIds,
        action,
        parameters
      })
      // Refresh the users list
      await fetchUsers()
      return response
    } catch (err) {
      throw err
    }
  }

  return {
    users,
    loading,
    error,
    fetchUsers,
    updateUser,
    bulkAction
  }
}

export function useAdminUserDetails(userId: string | null) {
  const [user, setUser] = useState<AdminUserDetailsResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const { isAdmin } = useAdmin()

  const fetchUserDetails = useCallback(async () => {
    if (!isAdmin || !userId) {
      setError('Admin access required or no user ID provided')
      return
    }

    try {
      setLoading(true)
      setError(null)
      const response = await apiClient.admin.getUserDetails(userId)
      setUser(response)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch user details')
    } finally {
      setLoading(false)
    }
  }, [isAdmin, userId])

  useEffect(() => {
    if (userId) {
      fetchUserDetails()
    }
  }, [userId, fetchUserDetails])

  return {
    user,
    loading,
    error,
    refetch: fetchUserDetails
  }
}

export function useSystemStats() {
  const [stats, setStats] = useState<AdminSystemStatsResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const { isAdmin } = useAdmin()

  const fetchStats = useCallback(async () => {
    if (!isAdmin) {
      setError('Admin access required')
      return
    }

    try {
      setLoading(true)
      setError(null)
      const response = await apiClient.admin.getSystemStats()
      setStats(response)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch system stats')
    } finally {
      setLoading(false)
    }
  }, [isAdmin])

  useEffect(() => {
    fetchStats()
  }, [fetchStats])

  return {
    stats,
    loading,
    error,
    refetch: fetchStats
  }
}