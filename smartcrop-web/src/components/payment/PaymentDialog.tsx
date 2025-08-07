'use client'

import React, { useState, useEffect, useCallback } from 'react'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog'
import { PaymentFormWithBillingWrapper } from './PaymentFormWithBillingWrapper'
import { PaymentMethodSelector, PaymentMethod } from './PaymentMethodSelector'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { toast } from '@/lib/toast'
import { Loader2, CreditCard, ShieldCheck, ArrowRight } from 'lucide-react'
import { apiClient } from '@/lib/api'
import { Button } from '@/components/ui/button'

interface PaymentDialogProps {
  open: boolean
  onClose: () => void
  points: number
  price: number
  onSuccess?: () => void
}

export const PaymentDialog: React.FC<PaymentDialogProps> = ({
  open,
  onClose,
  points,
  price,
  onSuccess
}) => {
  const [clientSecret, setClientSecret] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [selectedMethod, setSelectedMethod] = useState<PaymentMethod>('card')
  const [activeTab, setActiveTab] = useState<'payment' | 'confirm'>('payment')

  const createPaymentIntent = useCallback(async () => {
    setLoading(true)
    try {
      const response = await apiClient.purchasePoints(points)
      setClientSecret(response.client_secret)
    } catch (error) {
      console.error('Failed to create payment intent:', error)
      toast.error('Failed to initialize payment. Please try again.')
      onClose()
    } finally {
      setLoading(false)
    }
  }, [points, onClose])

  useEffect(() => {
    if (open && points > 0) {
      createPaymentIntent()
    }
  }, [open, points, createPaymentIntent])

  const handlePaymentSuccess = () => {
    toast.success(`Payment successful! ${points} points have been added to your account.`)
    onSuccess?.()
    onClose()
  }

  const handlePaymentError = (error: string) => {
    toast.error(`Payment failed: ${error}`)
  }

  return (
    <Dialog open={open} onOpenChange={onClose}>
      <DialogContent className="sm:max-w-[640px] max-h-[90vh] p-0 overflow-hidden">
        <div className="bg-gradient-to-br from-primary/5 via-primary/3 to-transparent p-6 pb-4">
          <DialogHeader>
            <div className="flex items-center gap-3 mb-2">
              <div className="flex h-10 w-10 items-center justify-center rounded-full bg-primary/10">
                <CreditCard className="h-5 w-5 text-primary" />
              </div>
              <div>
                <DialogTitle className="text-xl">Purchase {points} Points</DialogTitle>
                <DialogDescription className="text-base">
                  Secure payment • ${price.toFixed(2)} USD
                </DialogDescription>
              </div>
            </div>
          </DialogHeader>
        </div>

        <div className="p-6 pt-2 overflow-y-auto max-h-[calc(90vh-8rem)]">
          {loading ? (
            <div className="flex flex-col items-center justify-center py-12 gap-4">
              <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
              <p className="text-sm text-muted-foreground">Initializing secure payment...</p>
            </div>
          ) : clientSecret ? (
            <Tabs value={activeTab} onValueChange={(v) => setActiveTab(v as 'payment' | 'confirm')} className="w-full">
              <TabsList className="grid w-full grid-cols-2 mb-6">
                <TabsTrigger value="payment" className="gap-2">
                  <span className="text-xs font-medium">1</span>
                  Payment Method
                </TabsTrigger>
                <TabsTrigger value="confirm" disabled={!selectedMethod} className="gap-2">
                  <span className="text-xs font-medium">2</span>
                  Complete Payment
                </TabsTrigger>
              </TabsList>

              <TabsContent value="payment" className="mt-0 space-y-4">
                <div className="space-y-2">
                  <h3 className="text-sm font-medium">Select payment method</h3>
                  <PaymentMethodSelector
                    selectedMethod={selectedMethod}
                    onMethodChange={setSelectedMethod}
                    availableMethods={['card']}
                  />
                </div>
                
                {selectedMethod && (
                  <div className="pt-4 border-t">
                    <Button
                      onClick={() => setActiveTab('confirm')}
                      className="w-full"
                      size="lg"
                    >
                      Continue to Payment
                      <ArrowRight className="ml-2 h-4 w-4" />
                    </Button>
                  </div>
                )}
              </TabsContent>

              <TabsContent value="confirm" className="mt-0">
                <div className="space-y-4">
                  <div className="flex items-center gap-2 p-3 rounded-lg bg-muted/30 border border-muted">
                    <ShieldCheck className="h-4 w-4 text-primary" />
                    <p className="text-sm text-muted-foreground">
                      Your payment is protected by 256-bit SSL encryption
                    </p>
                  </div>
                  
                  {selectedMethod === 'card' && (
                    <PaymentFormWithBillingWrapper
                      clientSecret={clientSecret}
                      amount={price * 100} // Convert to cents
                      onSuccess={handlePaymentSuccess}
                      onError={handlePaymentError}
                    />
                  )}
                </div>
              </TabsContent>
            </Tabs>
          ) : (
            <div className="text-center py-12 space-y-4">
              <div className="flex h-12 w-12 items-center justify-center rounded-full bg-destructive/10 mx-auto">
                <ShieldCheck className="h-6 w-6 text-destructive" />
              </div>
              <div className="space-y-2">
                <p className="text-sm font-medium">Unable to initialize payment</p>
                <p className="text-sm text-muted-foreground">Please try again or contact support if the issue persists.</p>
              </div>
              <Button onClick={onClose} variant="outline" size="sm">
                Close
              </Button>
            </div>
          )}
        </div>
      </DialogContent>
    </Dialog>
  )
}

export default PaymentDialog