'use client'

import { useEffect, Suspense } from 'react'
import { useRouter, useSearchParams } from 'next/navigation'
import { useAuth } from '@/contexts/AuthContext'
import { apiClient } from '@/lib/api'

function AuthCallbackContent() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const { refreshUser } = useAuth()

  useEffect(() => {
    const handleCallback = async () => {
      const accessToken = searchParams.get('access_token')
      const refreshToken = searchParams.get('refresh_token')
      const error = searchParams.get('error')

      if (error) {
        if (process.env.NODE_ENV === 'development') {
          console.error('OAuth error:', error)
        }
        router.push('/login?error=oauth_failed')
        return
      }

      if (accessToken && refreshToken) {
        // Store tokens
        localStorage.setItem('access_token', accessToken)
        localStorage.setItem('refresh_token', refreshToken)
        apiClient.setToken(accessToken)

        // Refresh user data
        try {
          await refreshUser()
          // Redirect to dashboard page
          router.push('/dashboard')
        } catch (error) {
          if (process.env.NODE_ENV === 'development') {
            console.error('Failed to get user data:', error)
          }
          router.push('/login?error=auth_failed')
        }
      } else {
        router.push('/login?error=missing_tokens')
      }
    }

    // Only run once when the component mounts
    if (searchParams) {
      handleCallback()
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []) // Remove dependencies to prevent re-runs

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 flex items-center justify-center">
      <div className="text-center">
        <h2 className="text-2xl font-semibold mb-4">Completing sign in...</h2>
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600 mx-auto"></div>
      </div>
    </div>
  )
}

export default function AuthCallbackPage() {
  return (
    <Suspense fallback={
      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-2xl font-semibold mb-4">Loading...</h2>
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600 mx-auto"></div>
        </div>
      </div>
    }>
      <AuthCallbackContent />
    </Suspense>
  )
}