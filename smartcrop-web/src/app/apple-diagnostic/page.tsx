'use client'

import { useState } from 'react'

export default function AppleDiagnosticPage() {
  const [redirectUrl, setRedirectUrl] = useState('')
  
  const testUrls = [
    'https://7622b69e1bad.ngrok-free.app/auth/apple/callback',
    'https://app.smartycrop.com/auth/apple/callback',
    'http://localhost:3000/auth/apple/callback',
  ]
  
  const generateAuthUrl = (url: string) => {
    const params = new URLSearchParams({
      response_type: 'code id_token',
      response_mode: 'form_post',
      client_id: 'com.smartycrop',
      redirect_uri: url,
      scope: 'name email',
      state: 'test-' + Date.now(),
    })
    
    return `https://appleid.apple.com/auth/authorize?${params.toString()}`
  }
  
  const testDirectUrl = (url: string) => {
    const authUrl = generateAuthUrl(url)
    window.open(authUrl, '_blank')
  }
  
  return (
    <div className="min-h-screen p-8 bg-gray-50">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold mb-8">Apple Sign In Diagnostic</h1>
        
        <div className="bg-white rounded-lg shadow p-6 mb-6">
          <h2 className="text-xl font-semibold mb-4">Current Configuration</h2>
          <div className="space-y-2 font-mono text-sm bg-gray-100 p-4 rounded">
            <div>Client ID: com.smartycrop</div>
            <div>Team ID: 958GKVK52E</div>
            <div>Key ID: A5T62YG5Z7</div>
            <div className="mt-4">
              <div className="font-bold">Environment Variables:</div>
              <div>NEXT_PUBLIC_APPLE_CLIENT_ID: {process.env.NEXT_PUBLIC_APPLE_CLIENT_ID || 'not set'}</div>
              <div>NEXT_PUBLIC_APPLE_REDIRECT_URI: {process.env.NEXT_PUBLIC_APPLE_REDIRECT_URI || 'not set'}</div>
              <div className="break-all">NEXT_PUBLIC_API_URL: {process.env.NEXT_PUBLIC_API_URL || 'not set'}</div>
            </div>
          </div>
        </div>
        
        <div className="bg-white rounded-lg shadow p-6 mb-6">
          <h2 className="text-xl font-semibold mb-4">Test Different Redirect URLs</h2>
          <p className="text-sm text-gray-600 mb-4">
            Click each URL to test if it's accepted by Apple. The one that works should be added to your Apple Developer Console.
          </p>
          <div className="space-y-3">
            {testUrls.map((url) => (
              <div key={url} className="flex items-center gap-4">
                <button
                  onClick={() => testDirectUrl(url)}
                  className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600"
                >
                  Test
                </button>
                <code className="text-sm bg-gray-100 px-2 py-1 rounded flex-1">
                  {url}
                </code>
              </div>
            ))}
          </div>
        </div>
        
        <div className="bg-white rounded-lg shadow p-6 mb-6">
          <h2 className="text-xl font-semibold mb-4">Custom Redirect URL Test</h2>
          <div className="space-y-4">
            <input
              type="text"
              value={redirectUrl}
              onChange={(e) => setRedirectUrl(e.target.value)}
              placeholder="Enter custom redirect URL"
              className="w-full px-4 py-2 border rounded"
            />
            <button
              onClick={() => redirectUrl && testDirectUrl(redirectUrl)}
              disabled={!redirectUrl}
              className="px-4 py-2 bg-green-500 text-white rounded hover:bg-green-600 disabled:opacity-50"
            >
              Test Custom URL
            </button>
          </div>
        </div>
        
        <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6">
          <h3 className="font-semibold text-yellow-800 mb-2">Important Notes:</h3>
          <ul className="list-disc list-inside space-y-1 text-sm text-yellow-700">
            <li>Apple requires HTTPS URLs (except for localhost in some cases)</li>
            <li>The redirect URL must exactly match what's configured in Apple Developer Console</li>
            <li>Make sure to save changes in Apple Developer Console after adding URLs</li>
            <li>It may take a few minutes for changes to propagate</li>
          </ul>
        </div>
        
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-6 mt-6">
          <h3 className="font-semibold text-blue-800 mb-2">What to do in Apple Developer Console:</h3>
          <ol className="list-decimal list-inside space-y-2 text-sm text-blue-700">
            <li>Go to <a href="https://developer.apple.com/account/resources/identifiers/list/serviceId" target="_blank" className="underline">developer.apple.com</a></li>
            <li>Click on your Service ID (com.smartycropai)</li>
            <li>Click "Configure" next to "Sign in with Apple"</li>
            <li>Add the working redirect URL from above</li>
            <li>Click "Save" and then "Continue"</li>
            <li>Click "Save" again to confirm changes</li>
          </ol>
        </div>
      </div>
    </div>
  )
}