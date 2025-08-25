'use client'

import { useState, useEffect } from 'react'
import { User, PointsTransaction, Payment, apiClient } from '@/lib/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { CreditCard, ArrowUp, ArrowDown, Crown, Gift, DollarSign, History } from 'lucide-react'

interface TransactionHistoryProps {
  user: User
}

export function TransactionHistory({ user }: TransactionHistoryProps) {
  const [transactions, setTransactions] = useState<PointsTransaction[]>([])
  const [payments, setPayments] = useState<Payment[]>([])
  const [totalSpent, setTotalSpent] = useState(0)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetchData = async () => {
    try {
      setLoading(true)
      setError(null)
      
      // Ensure we have the latest token from storage
      apiClient.refreshTokenFromStorage()
      
      // Force sync with localStorage
      const storedToken = localStorage.getItem('access_token')
      if (storedToken && storedToken !== apiClient.getToken()) {
        apiClient.setToken(storedToken)
      }
      
      // Check if user is authenticated
      const token = apiClient.getToken()
      if (!token) {
        setError('Please log in to view your transaction history.')
        setLoading(false)
        return
      }
      
      // Fetch both transactions and payments in parallel
      const [transactionsRes, paymentsRes] = await Promise.all([
        apiClient.getPointsHistory(),
        apiClient.getPaymentHistory()
      ])
      
      setTransactions(transactionsRes.transactions || [])
      setPayments(paymentsRes.payments || [])
      setTotalSpent(paymentsRes.total_spent || 0)
    } catch (error: unknown) {
      console.error('Failed to fetch transaction history:', error)
      
      // Provide more helpful error messages
      let errorMessage = 'Failed to load transaction history'
      const errorObj = error as Error
      
      if (errorObj.message?.includes('Network error') || errorObj.message?.includes('Failed to fetch')) {
        errorMessage = 'Unable to connect to the server. Please ensure the backend API is running.'
      } else if (errorObj.message?.includes('Authentication required') || errorObj.message?.includes('401') || errorObj.message?.includes('Unauthorized')) {
        errorMessage = 'Please log in to view your transaction history.'
      } else if (errorObj.message?.includes('403') || errorObj.message?.includes('Forbidden')) {
        errorMessage = 'You do not have permission to view this data.'
      } else if (errorObj.message) {
        errorMessage = errorObj.message
      }
      
      setError(errorMessage)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    // Ensure we have a user before fetching
    if (user) {
      // Small delay to ensure auth context has loaded
      const timer = setTimeout(() => {
        fetchData()
      }, 200)  // Increased delay slightly
      
      return () => clearTimeout(timer)
    }
  }, [user])
  

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  const formatCurrency = (amount: number, currency = 'USD') => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency
    }).format(amount)
  }

  const getTransactionIcon = (type: string, amount: number) => {
    if (type === 'purchase') return CreditCard
    if (type === 'subscription') return Crown
    if (type === 'bonus') return Gift
    return amount > 0 ? ArrowUp : ArrowDown
  }

  const getTransactionColor = (amount: number) => {
    return amount > 0 ? 'text-green-600' : 'text-red-600'
  }

  const getTypeColor = (type: string) => {
    switch (type) {
      case 'purchase':
        return 'bg-blue-100 text-blue-800'
      case 'subscription':
        return 'bg-purple-100 text-purple-800'
      case 'usage':
        return 'bg-red-100 text-red-800'
      case 'bonus':
        return 'bg-green-100 text-green-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  // Calculate summary stats
  // Note: totalSpent is now set from the API response which properly calculates it
  
  const totalPointsUsed = transactions
    .filter(t => t.amount < 0)
    .reduce((sum, t) => sum + Math.abs(t.amount), 0)

  const totalPointsEarned = transactions
    .filter(t => t.amount > 0)
    .reduce((sum, t) => sum + t.amount, 0)

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {[1, 2, 3].map((i) => (
            <Card key={i} className="bg-gradient-to-br from-gray-50 to-gray-100">
              <CardContent className="p-4">
                <div className="animate-pulse">
                  <div className="h-4 bg-gray-200 rounded w-20 mb-2"></div>
                  <div className="h-8 bg-gray-200 rounded w-24"></div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
        <Card>
          <CardHeader>
            <div className="animate-pulse h-6 bg-gray-200 rounded w-48"></div>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {[1, 2, 3, 4, 5].map((i) => (
                <div key={i} className="animate-pulse h-16 bg-gray-100 rounded-lg"></div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  if (error) {
    return (
      <div className="text-center py-12">
        <div className="max-w-md mx-auto">
          <div className="bg-red-50 rounded-lg p-6 border border-red-200">
            <span className="text-6xl block mb-4">😕</span>
            <h3 className="text-lg font-medium text-gray-900 mb-2">Failed to load transactions</h3>
            <p className="text-gray-700 text-sm mb-4">{error}</p>
            
            {error.toLowerCase().includes('log in') && (
              <div className="bg-blue-50 border border-blue-200 rounded p-3 mb-4">
                <p className="text-sm text-blue-800">
                  You need to be logged in to view your transaction history.
                </p>
                <button
                  onClick={() => window.location.href = '/login'}
                  className="mt-2 text-sm text-blue-700 underline hover:text-blue-800"
                >
                  Go to Login Page
                </button>
              </div>
            )}
            
            {(error.toLowerCase().includes('server') || error.toLowerCase().includes('backend') || error.toLowerCase().includes('connect')) && !error.toLowerCase().includes('log in') && (
              <div className="bg-yellow-50 border border-yellow-200 rounded p-3 mb-4 text-left">
                <p className="text-sm text-yellow-800 font-medium mb-1">Backend Server Not Running?</p>
                <p className="text-xs text-yellow-700">
                  Make sure the API server is running on {process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}
                </p>
                <pre className="text-xs bg-yellow-100 p-2 rounded mt-2 overflow-x-auto">
                  <code>cd api && uvicorn app.main:app --reload</code>
                </pre>
              </div>
            )}
            
            <div className="flex gap-3 justify-center">
              <button
                onClick={() => {
                  setError(null)
                  fetchData()
                }}
                className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors text-sm font-medium"
              >
                Try Again
              </button>
              <button
                onClick={() => window.location.reload()}
                className="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition-colors text-sm font-medium"
              >
                Refresh Page
              </button>
            </div>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card className="bg-gradient-to-br from-blue-50 to-blue-100 border-blue-200">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-blue-900">Total Spent</p>
                <p className="text-2xl font-bold text-blue-700">
                  {formatCurrency(totalSpent)}
                </p>
              </div>
              <div className="h-10 w-10 rounded-lg bg-blue-200 flex items-center justify-center">
                <DollarSign className="h-5 w-5 text-blue-700" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="bg-gradient-to-br from-green-50 to-green-100 border-green-200">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-green-900">Points Earned</p>
                <p className="text-2xl font-bold text-green-700">{totalPointsEarned}</p>
              </div>
              <div className="h-10 w-10 rounded-lg bg-green-200 flex items-center justify-center">
                <ArrowUp className="h-5 w-5 text-green-700" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="bg-gradient-to-br from-red-50 to-red-100 border-red-200">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-red-900">Points Used</p>
                <p className="text-2xl font-bold text-red-700">{totalPointsUsed}</p>
              </div>
              <div className="h-10 w-10 rounded-lg bg-red-200 flex items-center justify-center">
                <ArrowDown className="h-5 w-5 text-red-700" />
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Transaction List */}
      <Card>
        <CardHeader>
          <CardTitle className="text-xl flex items-center gap-2">
            <History className="h-5 w-5" />
            Transaction History
          </CardTitle>
          <p className="text-gray-600">Your complete points and payment history</p>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {transactions.map((transaction) => (
              <div
                key={transaction.id}
                className="flex items-center justify-between p-4 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors"
              >
                <div className="flex items-center gap-4">
                  <div className="h-10 w-10 rounded-lg bg-gray-100 flex items-center justify-center">
                    {(() => {
                      const Icon = getTransactionIcon(transaction.type, transaction.amount)
                      return <Icon className="h-5 w-5 text-gray-600" />
                    })()}
                  </div>
                  <div>
                    <div className="flex items-center gap-2 mb-1">
                      <p className="font-medium text-gray-900">
                        {transaction.description}
                      </p>
                      <span className={`px-2 py-1 rounded-full text-xs font-medium ${getTypeColor(transaction.type)}`}>
                        {transaction.type}
                      </span>
                    </div>
                    <p className="text-sm text-gray-600">
                      {formatDate(transaction.created_at)}
                    </p>
                    {transaction.payment_amount && (
                      <p className="text-sm text-blue-600">
                        Payment: {formatCurrency(transaction.payment_amount, transaction.currency)}
                      </p>
                    )}
                  </div>
                </div>
                
                <div className="text-right">
                  <p className={`text-lg font-bold ${getTransactionColor(transaction.amount)}`}>
                    {transaction.amount > 0 ? '+' : ''}{transaction.amount}
                  </p>
                  <p className="text-sm text-gray-600">
                    Balance: {transaction.balance_after}
                  </p>
                </div>
              </div>
            ))}
          </div>

          {transactions.length === 0 && (
            <div className="text-center py-12">
              <span className="text-6xl">📝</span>
              <h3 className="text-lg font-medium text-gray-900 mt-4">No transactions yet</h3>
              <p className="text-gray-600">Your transaction history will appear here</p>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Payment History */}
      {payments.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="text-xl flex items-center gap-2">
              <CreditCard className="h-5 w-5 mr-2" />
              Payment History
            </CardTitle>
            <p className="text-gray-600">Your payment transactions</p>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {payments.map((payment) => (
                <div
                  key={payment.id}
                  className="flex items-center justify-between p-4 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors"
                >
                  <div className="flex items-center gap-4">
                    <span className="text-2xl">
                      {payment.type === 'subscription' ? 
                        <Crown className="h-4 w-4" /> : 
                        <CreditCard className="h-4 w-4" />
                      }
                    </span>
                    <div>
                      <div className="flex items-center gap-2 mb-1">
                        <p className="font-medium text-gray-900">
                          {payment.product_type}
                        </p>
                        <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                          payment.status === 'succeeded' ? 'bg-green-100 text-green-800' :
                          payment.status === 'pending' ? 'bg-yellow-100 text-yellow-800' :
                          payment.status === 'failed' ? 'bg-red-100 text-red-800' :
                          payment.status === 'cancelled' ? 'bg-gray-100 text-gray-800' :
                          'bg-gray-100 text-gray-800'
                        }`}>
                          {payment.status}
                        </span>
                      </div>
                      <p className="text-sm text-gray-600">
                        {formatDate(payment.created_at)}
                      </p>
                    </div>
                  </div>
                  
                  <div className="text-right">
                    <p className="text-lg font-bold text-gray-900">
                      {formatCurrency(parseFloat(payment.amount), payment.currency)}
                    </p>
                    {payment.completed_at && (
                      <p className="text-sm text-gray-600">
                        Completed: {formatDate(payment.completed_at)}
                      </p>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}