'use client'

import { useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { Loader2 } from 'lucide-react'

export default function AppleCallbackPage() {
  const router = useRouter()

  useEffect(() => {
    const handleAppleCallback = async () => {
      try {
        // Get the authorization data from the URL fragment
        const hashParams = new URLSearchParams(window.location.hash.substring(1))
        const idToken = hashParams.get('id_token')
        const code = hashParams.get('code')
        const state = hashParams.get('state')

        if (!idToken || !code) {
          throw new Error('Missing authorization data')
        }

        // Send to backend
        // Use proxy endpoint when NEXT_PUBLIC_API_URL is empty
        const apiUrl = process.env.NEXT_PUBLIC_API_URL ? 
          `${process.env.NEXT_PUBLIC_API_URL}/api/v1/auth/oauth/apple` : 
          '/api/auth/oauth/apple'
        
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
        
        // Store tokens
        if (result.access_token) {
          localStorage.setItem('access_token', result.access_token)
          localStorage.setItem('refresh_token', result.refresh_token)
          router.push('/extract')
        }
      } catch (error) {
        console.error('Apple Sign In callback error:', error)
        router.push('/login?error=apple_auth_failed')
      }
    }

    handleAppleCallback()
  }, [router])

  return (
    <div className="min-h-screen flex items-center justify-center">
      <div className="text-center">
        <Loader2 className="h-8 w-8 animate-spin mx-auto mb-4" />
        <p className="text-gray-600">Completing sign in...</p>
      </div>
    </div>
  )
}