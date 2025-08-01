'use client'

import React from 'react'
import dynamic from 'next/dynamic'
import { Loader2 } from 'lucide-react'

// Dynamically import the PaymentForm to avoid SSR issues
const PaymentForm = dynamic(
  () => import('./PaymentForm').then(mod => mod.PaymentForm),
  {
    ssr: false,
    loading: () => (
      <div className="flex items-center justify-center py-12">
        <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
      </div>
    )
  }
)

export interface PaymentFormWrapperProps {
  clientSecret: string
  amount: number
  currency?: string
  onSuccess?: () => void
  onError?: (error: string) => void
}

export const PaymentFormWrapper: React.FC<PaymentFormWrapperProps> = (props) => {
  return <PaymentForm {...props} />
}

export default PaymentFormWrapper