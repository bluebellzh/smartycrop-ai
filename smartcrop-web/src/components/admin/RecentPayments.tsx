'use client'

import { Card } from '@/components/ui/card'
import { type Payment } from '@/lib/api'
import { CreditCard, DollarSign, CheckCircle, Clock, XCircle } from 'lucide-react'

interface RecentPaymentsProps {
  payments: Payment[]
}

export function RecentPayments({ payments }: RecentPaymentsProps) {
  const formatDate = (dateString: string) => {
    return new Intl.DateTimeFormat('en-US', {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    }).format(new Date(dateString))
  }

  const formatCurrency = (amount: string, currency: string) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: currency.toUpperCase()
    }).format(parseFloat(amount))
  }

  const getStatusIcon = (status: string) => {
    switch (status.toLowerCase()) {
      case 'succeeded':
      case 'completed':
        return <CheckCircle className="h-4 w-4 text-green-600" />
      case 'failed':
        return <XCircle className="h-4 w-4 text-red-600" />
      case 'pending':
      case 'processing':
        return <Clock className="h-4 w-4 text-yellow-600" />
      default:
        return <Clock className="h-4 w-4 text-gray-600" />
    }
  }

  const getStatusBadge = (status: string) => {
    const styles = {
      succeeded: 'bg-green-100 text-green-800',
      completed: 'bg-green-100 text-green-800',
      failed: 'bg-red-100 text-red-800',
      pending: 'bg-yellow-100 text-yellow-800',
      processing: 'bg-blue-100 text-blue-800',
      cancelled: 'bg-gray-100 text-gray-800',
      refunded: 'bg-gray-100 text-gray-800'
    }
    
    return (
      <span className={`px-2 py-1 text-xs font-medium rounded-full ${styles[status.toLowerCase() as keyof typeof styles] || styles.pending}`}>
        {status}
      </span>
    )
  }

  const getProductTypeLabel = (type: string) => {
    if (type.includes('points')) {
      const match = type.match(/points_(\d+)/)
      return match ? `${match[1]} Points` : 'Points'
    }
    if (type.includes('subscription')) {
      return type.includes('monthly') ? 'Monthly Plan' : 'Annual Plan'
    }
    return type.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())
  }

  const totalRevenue = payments
    .filter(p => p.status === 'succeeded' || (p.status as string) === 'completed')
    .reduce((sum, payment) => sum + parseFloat(payment.amount), 0)

  return (
    <Card className="p-6">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center">
          <CreditCard className="h-5 w-5 mr-2 text-purple-600" />
          <h3 className="text-lg font-semibold">Recent Payments</h3>
        </div>
        <div className="flex items-center gap-4">
          <div className="flex items-center text-green-600">
            <DollarSign className="h-4 w-4 mr-1" />
            <span className="font-semibold">
              {formatCurrency(totalRevenue.toString(), 'USD')}
            </span>
            <span className="text-sm text-gray-500 ml-1">recent total</span>
          </div>
          <button className="flex items-center gap-2 px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 transition-colors">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
            </svg>
            View All
          </button>
        </div>
      </div>

      <div className="space-y-3 max-h-[400px] overflow-y-auto pr-2 custom-scrollbar">
        {payments.length === 0 ? (
          <p className="text-gray-500 text-center py-8">No recent payments found</p>
        ) : (
          payments.map((payment) => (
            <div key={payment.id} className="flex items-center justify-between p-3 border rounded-lg hover:shadow-sm transition-shadow">
              <div className="flex items-center gap-3 flex-1 min-w-0">
                {getStatusIcon(payment.status)}
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1">
                    <p className="text-sm font-medium text-gray-900">
                      {getProductTypeLabel(payment.product_type)}
                    </p>
                    <span className="text-sm font-semibold text-green-600">
                      {formatCurrency(payment.amount, payment.currency)}
                    </span>
                  </div>
                  <div className="flex items-center gap-4 text-xs text-gray-500">
                    <span>{formatDate(payment.created_at)}</span>
                    {payment.completed_at && payment.completed_at !== payment.created_at && (
                      <span>Completed {formatDate(payment.completed_at)}</span>
                    )}
                    <span className="truncate font-mono text-gray-400">
                      {payment.id.substring(0, 8)}...
                    </span>
                  </div>
                </div>
              </div>
              <div className="flex items-center gap-2 ml-4">
                {getStatusBadge(payment.status)}
                <div className="text-right">
                  <p className="text-xs text-gray-500 capitalize">{payment.type}</p>
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </Card>
  )
}