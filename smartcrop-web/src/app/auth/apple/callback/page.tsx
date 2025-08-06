'use client'

import { useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { Loader2 } from 'lucide-react'
import { useAuth } from '@/contexts/AuthContext'

export default function AppleCallbackPage() {
  const router = useRouter()
  const { handleOAuthCallback } = useAuth()

  useEffect(() => {
    const handleAppleCallback = async () => {
      try {
        // Get the authorization data from URL fragments or query parameters
        const hashParams = new URLSearchParams(window.location.hash.substring(1))
        const queryParams = new URLSearchParams(window.location.search)
        
        const idToken = hashParams.get('id_token') || queryParams.get('id_token')
        const code = hashParams.get('code') || queryParams.get('code')
        const state = hashParams.get('state') || queryParams.get('state')
        const error = hashParams.get('error') || queryParams.get('error')

        // Check for Apple callback errors
        if (error) {
          console.error('Apple Sign In error from callback:', error)
          throw new Error(`Apple Sign In failed: ${error}`)
        }

        if (!idToken || !code) {
          throw new Error('Missing authorization data from Apple callback')
        }

        // Send to backend
        // NEXT_PUBLIC_API_URL already includes /api/v1
        const apiUrl = process.env.NEXT_PUBLIC_API_URL ? 
          `${process.env.NEXT_PUBLIC_API_URL}/auth/oauth/apple` : 
          '/api/v1/auth/oauth/apple'
        
        const response = await fetch(apiUrl, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            id_token: idToken,
            authorization_code: code,
            state: state
          }),
        })

        if (!response.ok) {
          throw new Error('Authentication failed')
        }

        const result = await response.json()
        
        // Use AuthContext to handle tokens and redirect logic consistently
        if (result.access_token) {
          await handleOAuthCallback(result.access_token, result.refresh_token)
        }
      } catch (error) {
        console.error('Apple Sign In callback error:', error)
        router.push('/login?error=apple_auth_failed')
      }
    }

    handleAppleCallback()
  }, [router, handleOAuthCallback])

  return (
    <div className="min-h-screen flex items-center justify-center">
      <div className="text-center">
        <Loader2 className="h-8 w-8 animate-spin mx-auto mb-4" />
        <p className="text-gray-600">Completing sign in...</p>
      </div>
    </div>
  )
}