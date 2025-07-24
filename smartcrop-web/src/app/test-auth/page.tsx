'use client'

import { useState, useEffect } from 'react'
import { Button } from '@/components/ui/button'
import { apiClient } from '@/lib/api'
import { useAuth } from '@/contexts/AuthContext'

export default function TestAuthPage() {
  const { user } = useAuth()
  const [tokenInfo, setTokenInfo] = useState<any>(null)
  const [testResults, setTestResults] = useState<string[]>([])

  useEffect(() => {
    checkToken()
  }, [])

  const checkToken = () => {
    const token = localStorage.getItem('access_token')
    const refreshToken = localStorage.getItem('refresh_token')
    
    setTokenInfo({
      hasToken: !!token,
      tokenLength: token?.length || 0,
      tokenPreview: token ? `${token.substring(0, 30)}...` : 'none',
      hasRefreshToken: !!refreshToken,
      user: user
    })
  }

  const addResult = (result: string) => {
    setTestResults(prev => [...prev, `${new Date().toISOString()}: ${result}`])
  }

  const testGetUser = async () => {
    try {
      addResult('Testing GET /users/me...')
      const userData = await apiClient.getCurrentUser()
      addResult(`✅ Success! User: ${userData.email}`)
    } catch (error: any) {
      addResult(`❌ Failed: ${error.message}`)
    }
  }

  const testPurchasePoints = async () => {
    try {
      addResult('Testing POST /users/me/purchase-points...')
      const paymentIntent = await apiClient.purchasePoints(10)
      addResult(`✅ Success! Payment Intent: ${paymentIntent.payment_intent_id}`)
    } catch (error: any) {
      addResult(`❌ Failed: ${error.message}`)
    }
  }

  const testCompletePayment = async () => {
    try {
      addResult('Creating payment intent first...')
      const paymentIntent = await apiClient.purchasePoints(10)
      addResult(`Payment intent created: ${paymentIntent.payment_intent_id}`)
      
      addResult('Testing POST /users/me/complete-payment...')
      const result = await apiClient.completePayment(paymentIntent.payment_intent_id)
      addResult(`✅ Success! ${result.message}`)
    } catch (error: any) {
      addResult(`❌ Failed: ${error.message}`)
    }
  }

  const refreshTokenFromStorage = () => {
    apiClient.refreshTokenFromStorage()
    checkToken()
    addResult('Token refreshed from localStorage')
  }

  return (
    <div className="min-h-screen bg-gray-100 p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold mb-8">Authentication Debug</h1>
        
        <div className="bg-white rounded-lg shadow-lg p-8 mb-6">
          <h2 className="text-xl font-semibold mb-4">Token Status</h2>
          <pre className="bg-gray-100 p-4 rounded text-sm overflow-auto">
            {JSON.stringify(tokenInfo, null, 2)}
          </pre>
        </div>

        <div className="bg-white rounded-lg shadow-lg p-8 mb-6">
          <h2 className="text-xl font-semibold mb-4">Test API Endpoints</h2>
          
          <div className="grid grid-cols-2 gap-4">
            <Button onClick={checkToken} variant="outline">
              Check Token Status
            </Button>
            
            <Button onClick={refreshTokenFromStorage} variant="outline">
              Refresh Token from Storage
            </Button>
            
            <Button onClick={testGetUser} className="bg-blue-600 hover:bg-blue-700">
              Test Get User
            </Button>
            
            <Button onClick={testPurchasePoints} className="bg-green-600 hover:bg-green-700">
              Test Purchase Points
            </Button>
            
            <Button onClick={testCompletePayment} className="bg-purple-600 hover:bg-purple-700">
              Test Complete Payment Flow
            </Button>
            
            <Button 
              onClick={() => setTestResults([])} 
              variant="outline"
              className="text-red-600 border-red-600 hover:bg-red-50"
            >
              Clear Results
            </Button>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-lg p-8">
          <h2 className="text-xl font-semibold mb-4">Test Results</h2>
          <div className="bg-gray-100 rounded p-4 max-h-96 overflow-y-auto">
            {testResults.length === 0 ? (
              <p className="text-gray-500">No tests run yet. Check the console for detailed logs.</p>
            ) : (
              <div className="space-y-2">
                {testResults.map((result, index) => (
                  <div key={index} className="text-sm font-mono">
                    {result}
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        <div className="mt-6 text-sm text-gray-600">
          <p>💡 Open DevTools Console (F12) to see detailed request logs</p>
        </div>
      </div>
    </div>
  )
}