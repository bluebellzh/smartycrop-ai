'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import { EmailVerificationPending } from '@/components/auth/EmailVerificationPending'

export default function VerifyEmailPage() {
  const router = useRouter()
  const [email, setEmail] = useState<string>('')
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    // Get email from session storage
    const verificationEmail = sessionStorage.getItem('verification_email')
    
    if (!verificationEmail) {
      // No email in session, redirect to login
      router.push('/login')
      return
    }
    
    setEmail(verificationEmail)
    setIsLoading(false)
  }, [router])

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading...</p>
        </div>
      </div>
    )
  }

  return <EmailVerificationPending email={email} />
}