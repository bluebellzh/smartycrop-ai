'use client'

import { useEffect, useState, useCallback } from 'react'
import { AlertCircle, Loader2 } from 'lucide-react'

interface ConnectionStatusProps {
  apiUrl?: string
}

export function ConnectionStatus({ apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000' }: ConnectionStatusProps) {
  const [status, setStatus] = useState<'checking' | 'connected' | 'disconnected'>('checking')
  const [error, setError] = useState<string | null>(null)

  const checkConnection = useCallback(async () => {
    try {
      setStatus('checking')
      setError(null)
      
      const response = await fetch(`${apiUrl}/api/v1/health`, {
        method: 'GET',
        mode: 'cors',
      })
      
      if (response.ok) {
        setStatus('connected')
      } else {
        setStatus('disconnected')
        setError(`Server responded with status: ${response.status}`)
      }
    } catch (err) {
      setStatus('disconnected')
      if (err instanceof TypeError && err.message === 'Failed to fetch') {
        setError('Cannot connect to backend server. Please ensure the API server is running.')
      } else {
        setError(err instanceof Error ? err.message : 'Unknown error')
      }
    }
  }, [apiUrl])

  useEffect(() => {
    checkConnection()
    // Check connection every 30 seconds
    const interval = setInterval(checkConnection, 30000)
    return () => clearInterval(interval)
  }, [checkConnection])

  if (status === 'connected') {
    return null // Don't show anything when connected
  }

  return (
    <div className={`fixed bottom-4 right-4 p-4 rounded-lg shadow-lg max-w-sm ${
      status === 'checking' ? 'bg-blue-50 border border-blue-200' : 'bg-red-50 border border-red-200'
    }`}>
      <div className="flex items-start space-x-3">
        {status === 'checking' ? (
          <Loader2 className="h-5 w-5 text-blue-600 animate-spin mt-0.5" />
        ) : (
          <AlertCircle className="h-5 w-5 text-red-600 mt-0.5" />
        )}
        <div className="flex-1">
          <p className={`font-medium ${status === 'checking' ? 'text-blue-900' : 'text-red-900'}`}>
            {status === 'checking' ? 'Checking connection...' : 'Connection Error'}
          </p>
          {error && (
            <p className="text-sm text-red-700 mt-1">{error}</p>
          )}
          {status === 'disconnected' && (
            <button
              onClick={checkConnection}
              className="mt-2 text-sm text-red-700 underline hover:text-red-800"
            >
              Retry connection
            </button>
          )}
        </div>
      </div>
    </div>
  )
}