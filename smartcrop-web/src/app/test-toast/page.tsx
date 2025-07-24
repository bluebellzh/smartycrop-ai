'use client'

import { Button } from '@/components/ui/button'
import { toast } from '@/lib/toast'

export default function TestToastPage() {
  return (
    <div className="min-h-screen bg-gray-100 p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold mb-8">Toast Notification Demo</h1>
        
        <div className="bg-white rounded-lg shadow-lg p-8">
          <h2 className="text-xl font-semibold mb-4">Click to test different toast types:</h2>
          
          <div className="grid grid-cols-2 gap-4">
            <Button
              onClick={() => toast.success('Successfully saved your changes!')}
              className="bg-green-600 hover:bg-green-700"
            >
              Success Toast
            </Button>
            
            <Button
              onClick={() => toast.error('Failed to save. Please try again.')}
              className="bg-red-600 hover:bg-red-700"
            >
              Error Toast
            </Button>
            
            <Button
              onClick={() => toast.warning('Your session will expire in 5 minutes.')}
              className="bg-yellow-600 hover:bg-yellow-700"
            >
              Warning Toast
            </Button>
            
            <Button
              onClick={() => toast.info('New features are now available!')}
              className="bg-blue-600 hover:bg-blue-700"
            >
              Info Toast
            </Button>
            
            <Button
              onClick={() => {
                toast.success('First notification')
                setTimeout(() => toast.info('Second notification'), 500)
                setTimeout(() => toast.warning('Third notification'), 1000)
              }}
              className="bg-purple-600 hover:bg-purple-700 col-span-2"
            >
              Multiple Toasts
            </Button>
          </div>
        </div>
      </div>
    </div>
  )
}