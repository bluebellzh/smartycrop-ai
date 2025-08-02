'use client'

import React from 'react'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog'
import { PaymentFormWithAddress } from './PaymentFormWithAddress'

interface PaymentModalProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  clientSecret: string
  amount: number
  currency?: string
  title?: string
  description?: string
  onSuccess?: () => void
  onError?: (error: string) => void
}

export function PaymentModal({
  open,
  onOpenChange,
  clientSecret,
  amount,
  currency = 'USD',
  title = 'Complete Your Purchase',
  description = 'Enter your payment details to complete the transaction',
  onSuccess,
  onError
}: PaymentModalProps) {
  const handleSuccess = () => {
    onSuccess?.()
    onOpenChange(false)
  }

  const handleError = (error: string) => {
    onError?.(error)
  }

  // Don't render the payment form until we have a valid clientSecret
  // This prevents the Stripe Elements from being initialized with an empty clientSecret
  if (!open || !clientSecret) {
    return null
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-lg max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle>{title}</DialogTitle>
          <DialogDescription>{description}</DialogDescription>
        </DialogHeader>
        <PaymentFormWithAddress
          key={clientSecret} // Force remount when clientSecret changes
          clientSecret={clientSecret}
          amount={amount}
          currency={currency}
          onSuccess={handleSuccess}
          onError={handleError}
        />
      </DialogContent>
    </Dialog>
  )
}

export default PaymentModal