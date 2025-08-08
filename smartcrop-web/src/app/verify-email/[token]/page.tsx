'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import { motion } from 'framer-motion'
import { Card } from '@/components/ui/card'
import { CheckCircle, XCircle, Loader } from 'lucide-react'
import { apiClient } from '@/lib/api'
import { toast } from '@/lib/toast'
import { fetchPricingConfig } from '@/lib/pricing-api'

export default function VerifyEmailTokenPage({ params }: { params: Promise<{ token: string }> }) {
  const router = useRouter()
  const [status, setStatus] = useState<'loading' | 'success' | 'error'>('loading')
  const [errorMessage, setErrorMessage] = useState('')
  const [freePoints, setFreePoints] = useState(10) // fallback value
  const [token, setToken] = useState<string | null>(null)

  useEffect(() => {
    const initializeComponent = async () => {
      const resolvedParams = await params
      setToken(resolvedParams.token)
    }
    
    const loadPricingConfig = async () => {
      try {
        const config = await fetchPricingConfig()
        setFreePoints(config.free_points_signup)
      } catch (error) {
        if (process.env.NODE_ENV === 'development') {
          console.error('Failed to load pricing config:', error)
        }
        // Keep fallback value
      }
    }
    
    initializeComponent()
    loadPricingConfig()
  }, [params])

  useEffect(() => {
    if (!token) return
    
    const verifyEmail = async () => {
      try {
        const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/auth/verify-email/${token}`, {
          method: 'POST',
        })
        
        if (response.ok) {
          const data = await response.json()
          
          // Set tokens
          apiClient.setToken(data.access_token)
          if (data.refresh_token) {
            localStorage.setItem('refresh_token', data.refresh_token)
          }
          
          setStatus('success')
          toast.success(`Email verified successfully! You have received ${freePoints} free credits.`)
          
          // Redirect to extract page after 2 seconds
          setTimeout(() => {
            router.push('/extract')
          }, 2000)
        } else {
          const error = await response.json()
          setStatus('error')
          setErrorMessage(error.detail || 'Invalid or expired verification token')
        }
      } catch {
        setStatus('error')
        setErrorMessage('Failed to verify email. Please try again.')
      }
    }

    verifyEmail()
  }, [token, router, freePoints])

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 flex items-center justify-center p-4">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="w-full max-w-md"
      >
        <Card className="p-8">
          <div className="text-center">
            {status === 'loading' && (
              <>
                <motion.div
                  animate={{ rotate: 360 }}
                  transition={{ repeat: Infinity, duration: 1, ease: "linear" }}
                  className="mx-auto mb-6 w-16 h-16 flex items-center justify-center"
                >
                  <Loader className="h-8 w-8 text-blue-600" />
                </motion.div>
                <h1 className="text-2xl font-bold text-gray-900 mb-2">
                  Verifying your email...
                </h1>
                <p className="text-gray-600">
                  Please wait while we verify your email address.
                </p>
              </>
            )}

            {status === 'success' && (
              <>
                <div className="mx-auto mb-6 w-16 h-16 bg-green-100 rounded-full flex items-center justify-center">
                  <CheckCircle className="h-8 w-8 text-green-600" />
                </div>
                <h1 className="text-2xl font-bold text-gray-900 mb-2">
                  Email Verified!
                </h1>
                <p className="text-gray-600 mb-4">
                  Your email has been successfully verified.
                </p>
                <p className="text-sm text-gray-500">
                  You&apos;ve received {freePoints} free credits. Redirecting to dashboard...
                </p>
              </>
            )}

            {status === 'error' && (
              <>
                <div className="mx-auto mb-6 w-16 h-16 bg-red-100 rounded-full flex items-center justify-center">
                  <XCircle className="h-8 w-8 text-red-600" />
                </div>
                <h1 className="text-2xl font-bold text-gray-900 mb-2">
                  Verification Failed
                </h1>
                <p className="text-gray-600 mb-6">
                  {errorMessage}
                </p>
                <div className="space-y-3">
                  <button
                    onClick={() => router.push('/login')}
                    className="w-full px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
                  >
                    Go to Login
                  </button>
                  <p className="text-sm text-gray-500">
                    You can request a new verification email after logging in.
                  </p>
                </div>
              </>
            )}
          </div>
        </Card>
      </motion.div>
    </div>
  )
}