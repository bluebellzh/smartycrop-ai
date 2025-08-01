'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { motion } from 'framer-motion'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import { CheckCircle, XCircle, ArrowLeft, Download } from 'lucide-react'
import { apiClient, type ExtractionJob } from '@/lib/api'
import { SmartyCropLogo } from '@/components/shared/SmartyCropLogo'

interface JobStatus extends ExtractionJob {
  result?: {
    extracted_icons?: string[]
    removed_background?: string
    result_url?: string
  }
}

export default function ProcessingPage({ params }: { params: Promise<{ jobId: string }> }) {
  const router = useRouter()
  const [jobStatus, setJobStatus] = useState<JobStatus | null>(null)
  const [error, setError] = useState<string>('')
  const [isPolling, setIsPolling] = useState(true)
  const [jobId, setJobId] = useState<string>('')

  // Get jobId from params
  useEffect(() => {
    params.then(p => setJobId(p.jobId))
  }, [params])

  useEffect(() => {
    if (!jobId) return

    const pollStatus = async () => {
      try {
        const status = await apiClient.getExtractionStatus(jobId)
        setJobStatus({
          ...status,
          job_id: status.job_id || status.jobId || jobId
        } as JobStatus)

        if (status.status === 'completed' || status.status === 'failed') {
          setIsPolling(false)
          
          if (status.status === 'completed') {
            // Fetch results
            const results = await apiClient.getExtractionResults(jobId)
            setJobStatus(prev => ({ ...prev!, result: results }))
          }
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to fetch status')
        setIsPolling(false)
      }
    }

    if (isPolling) {
      pollStatus()
      const interval = setInterval(pollStatus, 2000) // Poll every 2 seconds
      return () => clearInterval(interval)
    }
  }, [jobId, isPolling])

  const handleDownload = () => {
    if (jobStatus?.result) {
      // Handle download based on result type
      const urls = jobStatus.result.extracted_icons || 
                  [jobStatus.result.removed_background || jobStatus.result.result_url]
      
      urls.forEach((url, index) => {
        if (url) {
          const link = document.createElement('a')
          link.href = url
          link.download = `result_${index + 1}.png`
          link.click()
        }
      })
    }
  }

  const getStatusIcon = () => {
    switch (jobStatus?.status) {
      case 'completed':
        return <CheckCircle className="h-16 w-16 text-green-500" />
      case 'failed':
        return <XCircle className="h-16 w-16 text-red-500" />
      default:
        return (
          <motion.div
            animate={{ rotate: 360 }}
            transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
          >
            <SmartyCropLogo size={64} className="text-indigo-600" />
          </motion.div>
        )
    }
  }

  const getStatusMessage = () => {
    switch (jobStatus?.status) {
      case 'pending':
        return 'Preparing your image...'
      case 'processing':
        return 'AI is processing your image...'
      case 'completed':
        return 'Processing complete!'
      case 'failed':
        return 'Processing failed'
      default:
        return 'Loading...'
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 p-4 flex items-center justify-center">
      <div className="max-w-2xl w-full">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <Card className="p-8">
            <div className="text-center space-y-6">
              {/* Status Icon */}
              <motion.div
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
                transition={{ duration: 0.5 }}
                className="flex justify-center"
              >
                {getStatusIcon()}
              </motion.div>

              {/* Status Message */}
              <div>
                <h2 className="text-2xl font-bold text-gray-900 mb-2">
                  {getStatusMessage()}
                </h2>
                {jobStatus?.message && (
                  <p className="text-gray-600">{jobStatus.message}</p>
                )}
              </div>

              {/* Progress Bar */}
              {jobStatus?.status === 'processing' && (
                <div className="w-full bg-gray-200 rounded-full h-2 overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${jobStatus.progress || 50}%` }}
                    transition={{ duration: 0.5 }}
                    className="h-full bg-gradient-to-r from-indigo-600 to-purple-600"
                  />
                </div>
              )}

              {/* Error Message */}
              {error && (
                <motion.p
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="text-red-600"
                >
                  {error}
                </motion.p>
              )}

              {/* Result Preview */}
              {jobStatus?.status === 'completed' && jobStatus.result && (
                <motion.div
                  initial={{ opacity: 0, scale: 0.8 }}
                  animate={{ opacity: 1, scale: 1 }}
                  transition={{ delay: 0.2 }}
                  className="mt-6"
                >
                  <div className="bg-gray-100 rounded-lg p-4 mb-4">
                    {/* Preview would go here based on result type */}
                    <p className="text-sm text-gray-600">
                      Your image has been processed successfully!
                    </p>
                  </div>
                </motion.div>
              )}

              {/* Action Buttons */}
              <div className="flex gap-4 justify-center">
                {jobStatus?.status === 'completed' && (
                  <Button
                    onClick={handleDownload}
                    className="bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700"
                  >
                    <Download className="mr-2 h-4 w-4" />
                    Download Results
                  </Button>
                )}
                
                <Button
                  variant="outline"
                  onClick={() => router.push('/extract')}
                >
                  <ArrowLeft className="mr-2 h-4 w-4" />
                  Process Another
                </Button>
              </div>

              {/* Job Info */}
              <div className="text-xs text-gray-500">
                Job ID: {jobId}
              </div>
            </div>
          </Card>
        </motion.div>
      </div>
    </div>
  )
}