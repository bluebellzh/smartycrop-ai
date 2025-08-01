'use client'

import React from 'react'
import dynamic from 'next/dynamic'
import { Loader2 } from 'lucide-react'

// Dynamically import the PaymentFormWithBilling to avoid SSR issues
const PaymentFormWithBilling = dynamic(
  () => import('./PaymentFormWithBilling').then(mod => mod.PaymentFormWithBilling),
  {
    ssr: false,
    loading: () => (
      <div className="flex items-center justify-center py-12">
        <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
      </div>
    )
  }
)

export interface PaymentFormWithBillingWrapperProps {
  clientSecret: string
  amount: number
  currency?: string
  onSuccess?: () => void
  onError?: (error: string) => void
}

export const PaymentFormWithBillingWrapper: React.FC<PaymentFormWithBillingWrapperProps> = (props) => {
  return <PaymentFormWithBilling {...props} />
}

export default PaymentFormWithBillingWrapper