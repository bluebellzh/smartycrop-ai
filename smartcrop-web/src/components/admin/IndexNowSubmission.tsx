'use client'

import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import { Send, CheckCircle, XCircle, Loader2 } from 'lucide-react'

export function IndexNowSubmission() {
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [status, setStatus] = useState<'idle' | 'success' | 'error'>('idle')
  const [message, setMessage] = useState('')

  const handleSubmitAll = async () => {
    setIsSubmitting(true)
    setStatus('idle')
    setMessage('')

    try {
      const response = await fetch('/api/indexnow', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ submitAll: true }),
      })

      const data = await response.json()

      if (data.success) {
        setStatus('success')
        setMessage(data.message)
      } else {
        setStatus('error')
        setMessage(data.error || 'Failed to submit URLs')
      }
    } catch (error) {
      setStatus('error')
      setMessage('Failed to submit URLs to IndexNow')
    } finally {
      setIsSubmitting(false)
    }
  }

  const handleSubmitUrl = async (url: string) => {
    setIsSubmitting(true)
    setStatus('idle')
    setMessage('')

    try {
      const response = await fetch('/api/indexnow', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ urls: url }),
      })

      const data = await response.json()

      if (data.success) {
        setStatus('success')
        setMessage(data.message)
      } else {
        setStatus('error')
        setMessage(data.error || 'Failed to submit URL')
      }
    } catch (error) {
      setStatus('error')
      setMessage('Failed to submit URL to IndexNow')
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <Card className="p-6">
      <div className="space-y-4">
        <div>
          <h3 className="text-lg font-semibold mb-2">IndexNow Submission</h3>
          <p className="text-sm text-gray-600 mb-4">
            Submit URLs to search engines for immediate indexing
          </p>
        </div>

        <div className="flex flex-col space-y-4">
          <Button
            onClick={handleSubmitAll}
            disabled={isSubmitting}
            className="w-full"
          >
            {isSubmitting ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                Submitting...
              </>
            ) : (
              <>
                <Send className="mr-2 h-4 w-4" />
                Submit All Pages to IndexNow
              </>
            )}
          </Button>

          {status === 'success' && (
            <div className="flex items-center text-green-600">
              <CheckCircle className="mr-2 h-4 w-4" />
              <span className="text-sm">{message}</span>
            </div>
          )}

          {status === 'error' && (
            <div className="flex items-center text-red-600">
              <XCircle className="mr-2 h-4 w-4" />
              <span className="text-sm">{message}</span>
            </div>
          )}
        </div>

        <div className="pt-4 border-t">
          <div className="text-xs text-gray-500 space-y-1">
            <p>IndexNow Status: ✅ Configured</p>
            <p>Key File: /c2f78283b00543b89e7a26a9e2e6a0f9.txt</p>
            <p>Endpoints: Bing, Yandex, IndexNow.org</p>
          </div>
        </div>
      </div>
    </Card>
  )
}