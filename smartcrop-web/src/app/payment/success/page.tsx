'use client'

import { useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { Card } from '@/components/ui/card'
import { CheckCircle } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { useAuth } from '@/contexts/AuthContext'

export default function PaymentSuccessPage() {
  const router = useRouter()
  const { refreshUser } = useAuth()

  useEffect(() => {
    // Refresh user data to get updated points balance
    const updateUserData = async () => {
      // Wait a bit for webhook to process
      await new Promise(resolve => setTimeout(resolve, 2000))
      
      try {
        await refreshUser()
      } catch (error) {
        console.error('Failed to refresh user data:', error)
      }
      
      // Redirect to dashboard after updating
      setTimeout(() => {
        router.push('/dashboard')
      }, 1000)
    }
    
    updateUserData()
  }, [refreshUser, router])

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 px-4">
      <Card className="max-w-md w-full p-8 text-center">
        <div className="mb-6">
          <CheckCircle className="h-16 w-16 text-green-600 mx-auto" />
        </div>
        <h1 className="text-2xl font-bold text-gray-900 mb-2">
          Payment Successful!
        </h1>
        <p className="text-gray-600 mb-6">
          Your payment has been processed successfully. You will be redirected to your dashboard shortly.
        </p>
        <Button
          onClick={() => router.push('/dashboard')}
          className="w-full"
        >
          Go to Dashboard
        </Button>
      </Card>
    </div>
  )
}