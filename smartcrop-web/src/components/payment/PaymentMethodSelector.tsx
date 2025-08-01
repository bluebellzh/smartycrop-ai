'use client'

import React from 'react'
import { RadioGroup, RadioGroupItem } from '@/components/ui/radio-group'
import { Label } from '@/components/ui/label'
import { CreditCard, Banknote, Smartphone, Globe, Check } from 'lucide-react'
import { cn } from '@/lib/utils'

export type PaymentMethod = 'card' | 'bank' | 'apple_pay' | 'google_pay'

interface PaymentMethodOption {
  id: PaymentMethod
  name: string
  description: string
  icon: React.ReactNode
  available: boolean
}

interface PaymentMethodSelectorProps {
  selectedMethod: PaymentMethod
  onMethodChange: (method: PaymentMethod) => void
  availableMethods?: PaymentMethod[]
}

export const PaymentMethodSelector: React.FC<PaymentMethodSelectorProps> = ({
  selectedMethod,
  onMethodChange,
  availableMethods = ['card']
}) => {
  const paymentMethods: PaymentMethodOption[] = [
    {
      id: 'card',
      name: 'Credit or Debit Card',
      description: 'Pay with Visa, Mastercard, or American Express',
      icon: <CreditCard className="h-5 w-5" />,
      available: availableMethods.includes('card')
    },
    {
      id: 'bank',
      name: 'Bank Transfer',
      description: 'Direct debit from your bank account',
      icon: <Banknote className="h-5 w-5" />,
      available: availableMethods.includes('bank')
    },
    {
      id: 'apple_pay',
      name: 'Apple Pay',
      description: 'Fast and secure payment with Touch ID',
      icon: <Smartphone className="h-5 w-5" />,
      available: availableMethods.includes('apple_pay')
    },
    {
      id: 'google_pay',
      name: 'Google Pay',
      description: 'Quick checkout with Google Pay',
      icon: <Globe className="h-5 w-5" />,
      available: availableMethods.includes('google_pay')
    }
  ]

  return (
    <RadioGroup
      value={selectedMethod}
      onValueChange={(value) => onMethodChange(value as PaymentMethod)}
      className="grid gap-3"
    >
      {paymentMethods.map((method) => (
        <label
          key={method.id}
          htmlFor={method.id}
          className={cn(
            "relative flex cursor-pointer rounded-lg border bg-card p-4 shadow-sm transition-all hover:bg-accent/5",
            selectedMethod === method.id && "border-primary ring-2 ring-primary ring-offset-2",
            !method.available && "cursor-not-allowed opacity-60"
          )}
        >
          <RadioGroupItem
            value={method.id}
            id={method.id}
            disabled={!method.available}
            className="sr-only"
          />
          
          <div className="flex items-start gap-4 w-full">
            <div className={cn(
              "flex h-10 w-10 items-center justify-center rounded-lg",
              selectedMethod === method.id ? "bg-primary text-primary-foreground" : "bg-muted"
            )}>
              {method.icon}
            </div>
            
            <div className="flex-1">
              <div className="flex items-center gap-2">
                <span className="font-medium text-sm">{method.name}</span>
                {!method.available && (
                  <span className="inline-flex items-center rounded-full bg-muted px-2 py-1 text-xs">
                    Coming soon
                  </span>
                )}
              </div>
              <p className="mt-1 text-sm text-muted-foreground">
                {method.description}
              </p>
            </div>
            
            {selectedMethod === method.id && method.available && (
              <div className="flex h-5 w-5 items-center justify-center rounded-full bg-primary text-primary-foreground">
                <Check className="h-3 w-3" />
              </div>
            )}
          </div>
        </label>
      ))}
    </RadioGroup>
  )
}

export default PaymentMethodSelector