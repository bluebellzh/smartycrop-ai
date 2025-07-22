import { useEffect, useState } from 'react'
import { Loader2, CheckCircle2, XCircle, Clock } from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/Card'
import { Button } from './ui/Button'
import type { ExtractionJob } from '@/types'

interface ProcessingStatusProps {
  job: ExtractionJob
  onComplete: () => void
  onError: () => void
}

export function ProcessingStatus({ job, onComplete, onError }: ProcessingStatusProps) {
  const [timeElapsed, setTimeElapsed] = useState(0)

  useEffect(() => {
    const interval = setInterval(() => {
      setTimeElapsed(prev => prev + 1)
    }, 1000)

    return () => clearInterval(interval)
  }, [])

  useEffect(() => {
    console.log('ProcessingStatus job status:', job.status, job)
    const status = job.status?.toLowerCase()
    if (status === 'completed' || job.status === 'COMPLETED') {
      console.log('Job completed, calling onComplete')
      onComplete()
    } else if (status === 'failed' || job.status === 'FAILED') {
      console.log('Job failed, calling onError')
      onError()
    }
  }, [job.status, onComplete, onError])

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  const getStatusIcon = () => {
    const status = job.status?.toLowerCase()
    switch (status) {
      case 'pending':
        return <Clock className="h-12 w-12 text-muted-foreground animate-pulse" />
      case 'processing':
        return <Loader2 className="h-12 w-12 text-primary animate-spin" />
      case 'completed':
        return <CheckCircle2 className="h-12 w-12 text-green-500" />
      case 'failed':
        return <XCircle className="h-12 w-12 text-destructive" />
      default:
        return <Loader2 className="h-12 w-12 text-primary animate-spin" />
    }
  }

  const getStatusMessage = () => {
    const status = job.status?.toLowerCase()
    switch (status) {
      case 'pending':
        return 'Your job is queued for processing...'
      case 'processing':
        return 'Extracting icons from your image...'
      case 'completed':
        return 'Icons extracted successfully!'
      case 'failed':
        return 'Failed to extract icons'
      default:
        return 'Processing...'
    }
  }

  const getStatusDescription = () => {
    const status = job.status?.toLowerCase()
    switch (status) {
      case 'pending':
        return 'Your request has been received and will be processed shortly.'
      case 'processing':
        return 'Our AI is analyzing your image and extracting individual icons.'
      case 'completed':
        return 'All icons have been extracted and are ready for download.'
      case 'failed':
        return job.error || 'An error occurred during processing. Please try again.'
      default:
        return 'Please wait while we process your request.'
    }
  }

  return (
    <div className="max-w-2xl mx-auto">
      <Card>
        <CardHeader className="text-center">
          <div className="mx-auto mb-4">{getStatusIcon()}</div>
          <CardTitle className="text-2xl">{getStatusMessage()}</CardTitle>
          <CardDescription className="text-base">
            {getStatusDescription()}
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-6">
            {/* Progress bar */}
            {(job.status === 'processing' || job.status === 'PROCESSING') && job.progress !== undefined && (
              <div className="space-y-2 animate-in fade-in slide-in-from-bottom-2 duration-500">
                <div className="flex justify-between text-sm text-muted-foreground">
                  <span>Progress</span>
                  <span className="font-medium">{Math.round(job.progress)}%</span>
                </div>
                <div className="h-2 bg-muted rounded-full overflow-hidden">
                  <div
                    className="h-full bg-primary transition-all duration-500 ease-out relative overflow-hidden"
                    style={{ width: `${job.progress}%` }}
                  >
                    <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/20 to-transparent animate-shimmer" />
                  </div>
                </div>
              </div>
            )}

            {/* Processing steps */}
            {(job.status === 'processing' || job.status === 'PROCESSING') && (
              <div className="space-y-3">
                <div className="flex items-center gap-3">
                  <div className={cn(
                    "h-2 w-2 rounded-full",
                    (job.progress ?? 0) > 0 ? "bg-primary" : "bg-muted-foreground/30"
                  )} />
                  <span className={cn(
                    "text-sm",
                    (job.progress ?? 0) > 0 ? "text-foreground" : "text-muted-foreground"
                  )}>
                    Analyzing image structure
                  </span>
                </div>
                <div className="flex items-center gap-3">
                  <div className={cn(
                    "h-2 w-2 rounded-full",
                    (job.progress ?? 0) > 33 ? "bg-primary" : "bg-muted-foreground/30"
                  )} />
                  <span className={cn(
                    "text-sm",
                    (job.progress ?? 0) > 33 ? "text-foreground" : "text-muted-foreground"
                  )}>
                    Applying grid configuration
                  </span>
                </div>
                <div className="flex items-center gap-3">
                  <div className={cn(
                    "h-2 w-2 rounded-full",
                    (job.progress ?? 0) > 66 ? "bg-primary" : "bg-muted-foreground/30"
                  )} />
                  <span className={cn(
                    "text-sm",
                    (job.progress ?? 0) > 66 ? "text-foreground" : "text-muted-foreground"
                  )}>
                    Extracting individual icons
                  </span>
                </div>
                <div className="flex items-center gap-3">
                  <div className={cn(
                    "h-2 w-2 rounded-full",
                    (job.progress ?? 0) > 90 ? "bg-primary" : "bg-muted-foreground/30"
                  )} />
                  <span className={cn(
                    "text-sm",
                    (job.progress ?? 0) > 90 ? "text-foreground" : "text-muted-foreground"
                  )}>
                    Preparing downloads
                  </span>
                </div>
              </div>
            )}

            {/* Time and metadata */}
            <div className="flex items-center justify-between text-sm text-muted-foreground pt-4 border-t">
              <span>Job ID: {job.jobId}</span>
              <span>Time elapsed: {formatTime(timeElapsed)}</span>
            </div>

            {/* Error retry button */}
            {(job.status === 'failed' || job.status === 'FAILED') && (
              <Button 
                onClick={() => window.location.reload()} 
                className="w-full"
                variant="destructive"
              >
                Try Again
              </Button>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Estimated completion time */}
      {(job.status === 'processing' || job.status === 'PROCESSING') && job.estimatedCompletion && (
        <div className="mt-4 text-center text-sm text-muted-foreground">
          Estimated completion: {new Date(job.estimatedCompletion).toLocaleTimeString()}
        </div>
      )}
    </div>
  )
}

function cn(...classes: string[]) {
  return classes.filter(Boolean).join(' ')
}