'use client'

import { useEffect, useState } from 'react'

export default function TestApplePage() {
  const [logs, setLogs] = useState<string[]>([])
  const [appleReady, setAppleReady] = useState(false)

  const addLog = (message: string) => {
    setLogs(prev => [...prev, `${new Date().toISOString()}: ${message}`])
    console.log(message)
  }

  useEffect(() => {
    addLog('Loading Apple Sign In SDK...')
    
    const script = document.createElement('script')
    script.src = 'https://appleid.cdn-apple.com/appleauth/static/jsapi/appleid/1/en_US/appleid.auth.js'
    script.async = true
    
    script.onload = () => {
      addLog('Apple SDK loaded')
      const AppleID = (window as any).AppleID
      
      if (AppleID) {
        try {
          const clientId = process.env.NEXT_PUBLIC_APPLE_CLIENT_ID || 'com.smartycropai'
          const redirectURI = process.env.NEXT_PUBLIC_APPLE_REDIRECT_URI || 'https://9ca6490c821e.ngrok-free.app/auth/apple/callback'
          
          addLog(`Initializing with clientId: ${clientId}`)
          addLog(`Redirect URI: ${redirectURI}`)
          
          AppleID.auth.init({
            clientId: clientId,
            scope: 'name email',
            redirectURI: redirectURI,
            state: 'test-state-' + Date.now(),
            usePopup: true,
          })
          
          addLog('Apple Sign In initialized successfully')
          setAppleReady(true)
        } catch (error) {
          addLog(`Error initializing: ${error}`)
        }
      } else {
        addLog('AppleID object not found')
      }
    }
    
    script.onerror = () => {
      addLog('Failed to load Apple SDK')
    }
    
    document.body.appendChild(script)
    
    return () => {
      if (script.parentNode) {
        document.body.removeChild(script)
      }
    }
  }, [])

  const handleSignIn = async () => {
    addLog('Starting sign in...')
    
    try {
      const AppleID = (window as any).AppleID
      if (!AppleID) {
        throw new Error('AppleID not available')
      }
      
      const data = await AppleID.auth.signIn()
      addLog(`Sign in success: ${JSON.stringify(data, null, 2)}`)
      
      // Send to backend
      // Use proxy endpoint when NEXT_PUBLIC_API_URL is empty
      const apiUrl = process.env.NEXT_PUBLIC_API_URL ? 
        `${process.env.NEXT_PUBLIC_API_URL}/api/v1/auth/oauth/apple` : 
        '/api/auth/oauth/apple'
      
      const response = await fetch(apiUrl, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          id_token: data.authorization.id_token,
          authorization_code: data.authorization.code,
          state: data.authorization.state,
        }),
      })
      
      const result = await response.json()
      addLog(`Backend response: ${JSON.stringify(result, null, 2)}`)
      
    } catch (error: any) {
      addLog(`Error: ${error.message || error}`)
      if (error.error) {
        addLog(`Apple Error: ${error.error}`)
      }
    }
  }

  return (
    <div className="min-h-screen p-8 bg-gray-50">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-2xl font-bold mb-6">Apple Sign In Test</h1>
        
        <div className="bg-white rounded-lg shadow p-6 mb-6">
          <h2 className="text-lg font-semibold mb-4">Configuration</h2>
          <div className="space-y-2 font-mono text-sm">
            <div>Client ID: {process.env.NEXT_PUBLIC_APPLE_CLIENT_ID || 'com.smartycropai'}</div>
            <div>API URL: {process.env.NEXT_PUBLIC_API_URL}</div>
            <div>Redirect URI: {process.env.NEXT_PUBLIC_APPLE_REDIRECT_URI || 'https://9ca6490c821e.ngrok-free.app/auth/apple/callback'}</div>
          </div>
        </div>
        
        <div className="bg-white rounded-lg shadow p-6 mb-6">
          <h2 className="text-lg font-semibold mb-4">Actions</h2>
          <button
            onClick={handleSignIn}
            disabled={!appleReady}
            className="px-6 py-3 bg-black text-white rounded-lg disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {appleReady ? 'Sign in with Apple' : 'Loading...'}
          </button>
        </div>
        
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold mb-4">Logs</h2>
          <div className="space-y-1 font-mono text-xs">
            {logs.map((log, i) => (
              <div key={i} className="text-gray-600">{log}</div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}