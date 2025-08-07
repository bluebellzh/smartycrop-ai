'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { motion } from 'framer-motion'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import { Mail, CheckCircle, RefreshCw, Clock, ArrowLeft } from 'lucide-react'
import { toast } from '@/lib/toast'
import { apiClient } from '@/lib/api'
import { fetchPricingConfig } from '@/lib/pricing-api'

interface EmailVerificationPendingProps {
  email: string
}

export function EmailVerificationPending({ email }: EmailVerificationPendingProps) {
  const router = useRouter()
  const [isResending, setIsResending] = useState(false)
  const [resendCooldown, setResendCooldown] = useState(0)
  const [isChecking, setIsChecking] = useState(false)
  const [isVerified, setIsVerified] = useState(false)
  const [, setFreePoints] = useState(5) // fallback value

  // Fetch pricing configuration on mount
  useEffect(() => {
    const loadPricingConfig = async () => {
      try {
        const config = await fetchPricingConfig()
        setFreePoints(config.free_points_signup)
      } catch (error) {
        console.error('Failed to load pricing config:', error)
        // Keep fallback value
      }
    }
    
    loadPricingConfig()
  }, [])

  // Check verification status every 5 seconds
  useEffect(() => {
    const checkVerificationStatus = async () => {
      try {
        setIsChecking(true)
        const response = await apiClient.checkVerificationStatus()
        
        if (response.email_verified) {
          setIsVerified(true)
          toast.success("Email Verified! Your email has been verified successfully. Redirecting to extract page...")
          
          // Wait 2 seconds before redirecting
          setTimeout(() => {
            router.push('/extract')
          }, 2000)
        }
      } catch (error) {
        console.error('Failed to check verification status:', error)
      } finally {
        setIsChecking(false)
      }
    }

    // Check immediately on mount
    checkVerificationStatus()

    // Set up polling interval
    const interval = setInterval(() => {
      if (!isVerified) {
        checkVerificationStatus()
      }
    }, 5000) // Check every 5 seconds

    return () => clearInterval(interval)
  }, [router, isVerified])

  // Handle resend cooldown
  useEffect(() => {
    if (resendCooldown > 0) {
      const timer = setTimeout(() => {
        setResendCooldown(resendCooldown - 1)
      }, 1000)
      return () => clearTimeout(timer)
    }
  }, [resendCooldown])

  const handleResendEmail = async () => {
    if (resendCooldown > 0) return

    setIsResending(true)
    try {
      await apiClient.resendVerificationEmail(email)
      toast.success("Email Sent! A new verification email has been sent to your inbox.")
      setResendCooldown(60) // 60 second cooldown
    } catch (error: unknown) {
      toast.error((error as Error).message || "Failed to resend verification email")
    } finally {
      setIsResending(false)
    }
  }

  const handleLogout = () => {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    apiClient.setToken(null)
    router.push('/login')
  }

  if (isVerified) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 flex items-center justify-center p-4">
        <motion.div
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          className="text-center"
        >
          <div className="mb-6">
            <div className="mx-auto w-20 h-20 bg-green-100 rounded-full flex items-center justify-center">
              <CheckCircle className="h-10 w-10 text-green-600" />
            </div>
          </div>
          <h2 className="text-2xl font-bold text-gray-900 mb-2">Email Verified!</h2>
          <p className="text-gray-600">Redirecting to extract page...</p>
        </motion.div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 flex items-center justify-center p-4">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="w-full max-w-md"
      >
        <Button
          variant="ghost"
          onClick={handleLogout}
          className="mb-4"
        >
          <ArrowLeft className="mr-2 h-4 w-4" />
          Back to Login
        </Button>

        <Card className="p-8">
          <div className="text-center">
            <div className="mx-auto mb-6">
              <div className="relative">
                <div className="p-4 bg-blue-50 rounded-full inline-block">
                  <Mail className="h-12 w-12 text-blue-600" />
                </div>
                {isChecking && (
                  <motion.div
                    animate={{ rotate: 360 }}
                    transition={{ repeat: Infinity, duration: 2, ease: "linear" }}
                    className="absolute -bottom-1 -right-1 p-1 bg-white rounded-full"
                  >
                    <RefreshCw className="h-4 w-4 text-blue-600" />
                  </motion.div>
                )}
              </div>
            </div>

            <h1 className="text-2xl font-bold text-gray-900 mb-2">
              Verify your email
            </h1>
            
            <p className="text-gray-600 mb-6">
              We&apos;ve sent a verification email to:
            </p>
            
            <div className="bg-gray-50 rounded-lg px-4 py-2 mb-6">
              <p className="font-medium text-gray-900">{email}</p>
            </div>

            <p className="text-sm text-gray-600 mb-8">
              Click the link in the email to verify your account and receive your <strong>5 free credits</strong>.
            </p>

            <div className="space-y-4">
              <Button
                onClick={handleResendEmail}
                disabled={isResending || resendCooldown > 0}
                className="w-full"
                variant="outline"
              >
                {isResending ? (
                  <>
                    <RefreshCw className="mr-2 h-4 w-4 animate-spin" />
                    Sending...
                  </>
                ) : resendCooldown > 0 ? (
                  <>
                    <Clock className="mr-2 h-4 w-4" />
                    Resend in {resendCooldown}s
                  </>
                ) : (
                  <>
                    <Mail className="mr-2 h-4 w-4" />
                    Resend verification email
                  </>
                )}
              </Button>

              <div className="text-center">
                <p className="text-sm text-gray-500">
                  Didn&apos;t receive the email? Check your spam folder or try resending.
                </p>
              </div>
            </div>

            <div className="mt-8 pt-6 border-t border-gray-200">
              <div className="flex items-center justify-center space-x-2 text-sm text-gray-500">
                <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse" />
                <span>Checking verification status automatically</span>
              </div>
            </div>
          </div>
        </Card>
      </motion.div>
    </div>
  )
}
