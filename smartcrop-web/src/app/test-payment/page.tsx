'use client'

import { useState } from 'react'
import { PaymentDialog } from '@/components/payment/PaymentDialog'
import { Button } from '@/components/ui/button'

export default function TestPaymentPage() {
  const [showDialog, setShowDialog] = useState(false)

  const handleSuccess = () => {
    console.log('Payment successful!')
    setShowDialog(false)
  }

  return (
    <div className="min-h-screen bg-background p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold mb-8">Payment Test Page</h1>
        
        <div className="space-y-4">
          <Button onClick={() => setShowDialog(true)}>
            Test Payment Dialog
          </Button>
          
          <p className="text-muted-foreground">
            Click the button above to test the payment dialog with Stripe integration.
          </p>
        </div>

        <PaymentDialog
          open={showDialog}
          onClose={() => setShowDialog(false)}
          points={100}
          price={79.99}
          onSuccess={handleSuccess}
        />
      </div>
    </div>
  )
}