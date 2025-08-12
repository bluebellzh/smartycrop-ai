'use client'

import { createContext, useContext, useState, useEffect, useCallback, ReactNode } from 'react'
import { useRouter } from 'next/navigation'
import { apiClient, type User } from '@/lib/api'

interface AuthContextType {
  user: User | null
  isLoading: boolean
  login: (email: string, password: string) => Promise<void>
  register: (email: string, password: string, fullName: string) => Promise<void>
  logout: () => void
  refreshUser: () => Promise<void>
  handleOAuthCallback: (accessToken: string, refreshToken: string) => Promise<void>
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const router = useRouter()

  // Handle token expiration
  const handleTokenExpired = useCallback(() => {
    if (process.env.NODE_ENV === 'development') {
      console.log('Token expired, clearing auth state')
    }
    setUser(null)
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    apiClient.setToken(null)
    
    // Instead of immediately redirecting, let the components handle the UI state
    // This allows for better user experience (showing login prompt instead of hard redirect)
  }, [])

  // Check for existing session on mount
  useEffect(() => {
    // Set the token expired callback
    apiClient.setTokenExpiredCallback(handleTokenExpired)
    
    const checkAuth = async () => {
      const token = localStorage.getItem('access_token')
      
      if (token) {
        try {
          apiClient.setToken(token)
          const userData = await apiClient.getCurrentUser()
          setUser(userData)
        } catch (error) {
          // Invalid token or network error, clear auth state
          localStorage.removeItem('access_token')
          localStorage.removeItem('refresh_token')
          apiClient.setToken(null)
          // Don't log errors for expected scenarios like expired tokens
          if (error instanceof Error && !error.message.includes('Authentication required')) {
            if (process.env.NODE_ENV === 'development') {
              console.error('Auth check failed:', error.message)
            }
          }
        }
      }
      setIsLoading(false)
    }

    checkAuth()
  }, [router, handleTokenExpired])

  // Reload user data after OAuth login
  useEffect(() => {
    const handleOAuthCallback = async () => {
      if (window.location.pathname.includes('/auth/') && user === null && !isLoading) {
        const token = localStorage.getItem('access_token')
        if (token) {
          try {
            apiClient.setToken(token)
            const userData = await apiClient.getCurrentUser()
            setUser(userData)
          } catch (error) {
            if (process.env.NODE_ENV === 'development') {
              console.error('Failed to load user after OAuth:', error)
            }
          }
        }
      }
    }

    handleOAuthCallback()
  }, [user, isLoading])

  const login = async (email: string, password: string) => {
    const response = await apiClient.login(email, password)
    setUser(response.user)
    localStorage.setItem('refresh_token', response.refresh_token)
    
    // Check if email is verified
    if (!response.user.email_verified) {
      // Store email for verification page
      sessionStorage.setItem('verification_email', response.user.email)
      router.push('/verify-email')
    } else {
      // Check if there's a redirect URL in the query parameters
      const urlParams = new URLSearchParams(window.location.search)
      const redirectUrl = urlParams.get('redirect')
      
      if (redirectUrl && redirectUrl.startsWith('/')) {
        // Redirect to the specified URL if it's a safe internal path
        router.push(redirectUrl)
      } else {
        // Default redirect to extract page
        router.push('/extract')
      }
    }
  }

  const register = async (email: string, password: string, fullName: string) => {
    if (process.env.NODE_ENV === 'development') {
      console.log('AuthContext: Starting registration...')
    }
    const response = await apiClient.register(email, password, fullName)
    if (process.env.NODE_ENV === 'development') {
      console.log('AuthContext: Registration response:', response)
    }
    setUser(response.user)
    localStorage.setItem('refresh_token', response.refresh_token)
    
    // Email verification is always required for new registrations
    sessionStorage.setItem('verification_email', response.user.email)
    if (process.env.NODE_ENV === 'development') {
      console.log('AuthContext: Redirecting to /verify-email')
    }
    router.push('/verify-email')
  }

  const logout = () => {
    apiClient.logout()
    setUser(null)
    localStorage.removeItem('refresh_token')
  }

  const refreshUser = async () => {
    if (!user) return
    try {
      const userData = await apiClient.getCurrentUser()
      setUser(userData)
    } catch (error) {
      if (process.env.NODE_ENV === 'development') {
        console.error('Failed to refresh user:', error)
      }
    }
  }

  const handleOAuthCallback = async (accessToken: string, refreshToken: string) => {
    // Store tokens
    localStorage.setItem('access_token', accessToken)
    localStorage.setItem('refresh_token', refreshToken)
    apiClient.setToken(accessToken)
    
    try {
      // Fetch user data
      const userData = await apiClient.getCurrentUser()
      setUser(userData)
      
      // Check if email is verified
      if (!userData.email_verified) {
        sessionStorage.setItem('verification_email', userData.email)
        router.push('/verify-email')
      } else {
        router.push('/extract')
      }
    } catch (error) {
      if (process.env.NODE_ENV === 'development') {
        console.error('Failed to load user after OAuth:', error)
      }
      // Clear tokens on error
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      apiClient.setToken(null)
      throw error
    }
  }

  return (
    <AuthContext.Provider value={{ user, isLoading, login, register, logout, refreshUser, handleOAuthCallback }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}