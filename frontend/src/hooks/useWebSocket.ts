import { useEffect, useRef, useCallback, useState } from 'react'
import { config } from '@/lib/config'
import toast from 'react-hot-toast'

export interface WebSocketMessage {
  type: 'progress' | 'status_change' | 'job_complete' | 'error' | 'auth_success' | 'auth_error'
  job_id?: string
  progress?: number
  status?: string
  message?: string
  old_status?: string
  new_status?: string
  result_url?: string
  icons_extracted?: number
  error?: string
  error_code?: string
  detail?: string
  timestamp?: string
}

export interface UseWebSocketOptions {
  onProgress?: (jobId: string, progress: number, message?: string) => void
  onStatusChange?: (jobId: string, oldStatus: string, newStatus: string) => void
  onJobComplete?: (jobId: string, resultUrl: string, iconsExtracted?: number) => void
  onError?: (jobId: string, error: string, errorCode?: string) => void
}

export function useWebSocket(options: UseWebSocketOptions = {}) {
  const [isConnected, setIsConnected] = useState(false)
  const [isConnecting, setIsConnecting] = useState(false)
  const wsRef = useRef<WebSocket | null>(null)
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null)
  const subscribedJobsRef = useRef<Set<string>>(new Set())
  const reconnectAttemptsRef = useRef(0)
  const maxReconnectAttempts = 5

  const connect = useCallback(() => {
    // Check if WebSocket is disabled
    if (import.meta.env.VITE_DISABLE_WEBSOCKET === 'true') {
      console.log('WebSocket disabled for lite version')
      return
    }

    if (wsRef.current?.readyState === WebSocket.OPEN) {
      return
    }

    if (!config.wsBaseUrl) {
      console.log('WebSocket URL not configured, skipping WebSocket connection')
      return
    }

    setIsConnecting(true)
    
    try {
      let wsUrl = config.wsBaseUrl.replace(/^http/, 'ws')
      
      // Add API key as query parameter if available
      if (config.apiKey) {
        const url = new URL(wsUrl)
        url.searchParams.append('token', config.apiKey)
        wsUrl = url.toString()
      }
      
      wsRef.current = new WebSocket(wsUrl)

      wsRef.current.onopen = () => {
        console.log('WebSocket connected')
        setIsConnected(true)
        setIsConnecting(false)
        reconnectAttemptsRef.current = 0

        // Authenticate if API key is available
        if (config.apiKey) {
          wsRef.current?.send(JSON.stringify({
            type: 'auth',
            api_key: config.apiKey
          }))
        }

        // Re-subscribe to any jobs that were subscribed before disconnect
        subscribedJobsRef.current.forEach(jobId => {
          wsRef.current?.send(JSON.stringify({
            type: 'subscribe',
            job_id: jobId
          }))
        })
      }

      wsRef.current.onmessage = (event) => {
        try {
          const message: WebSocketMessage = JSON.parse(event.data)
          
          switch (message.type) {
            case 'progress':
              if (message.job_id && message.progress !== undefined) {
                options.onProgress?.(message.job_id, message.progress, message.message)
              }
              break

            case 'status_change':
              if (message.job_id && message.old_status && message.new_status) {
                options.onStatusChange?.(message.job_id, message.old_status, message.new_status)
              }
              break

            case 'job_complete':
              if (message.job_id && message.result_url) {
                options.onJobComplete?.(message.job_id, message.result_url, message.icons_extracted)
                // Auto-unsubscribe from completed jobs
                unsubscribeFromJob(message.job_id)
              }
              break

            case 'error':
              if (message.job_id && message.error) {
                options.onError?.(message.job_id, message.error, message.error_code)
              }
              break

            case 'auth_success':
              console.log('WebSocket authentication successful')
              break

            case 'auth_error':
              console.error('WebSocket authentication failed:', message.detail)
              toast.error('WebSocket authentication failed')
              break

            default:
              console.log('Unknown WebSocket message type:', message.type)
          }
        } catch (error) {
          console.error('Failed to parse WebSocket message:', error)
        }
      }

      wsRef.current.onclose = (event) => {
        console.log('WebSocket disconnected:', event.code, event.reason)
        setIsConnected(false)
        setIsConnecting(false)

        // Attempt to reconnect unless it was a clean close
        if (event.code !== 1000 && reconnectAttemptsRef.current < maxReconnectAttempts) {
          const delay = Math.min(1000 * Math.pow(2, reconnectAttemptsRef.current), 10000)
          console.log(`Attempting to reconnect in ${delay}ms (attempt ${reconnectAttemptsRef.current + 1}/${maxReconnectAttempts})`)
          
          reconnectTimeoutRef.current = setTimeout(() => {
            reconnectAttemptsRef.current++
            connect()
          }, delay)
        } else if (reconnectAttemptsRef.current >= maxReconnectAttempts) {
          toast.error('WebSocket connection failed after multiple attempts')
        }
      }

      wsRef.current.onerror = (error) => {
        console.error('WebSocket error:', error)
        setIsConnecting(false)
      }

    } catch (error) {
      console.error('Failed to create WebSocket connection:', error)
      setIsConnecting(false)
    }
  }, [options, config.apiKey, config.wsBaseUrl, config.isDevelopment])

  const disconnect = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current)
      reconnectTimeoutRef.current = null
    }

    if (wsRef.current) {
      wsRef.current.close(1000, 'Client disconnect')
      wsRef.current = null
    }

    setIsConnected(false)
    setIsConnecting(false)
    subscribedJobsRef.current.clear()
  }, [])

  const subscribeToJob = useCallback((jobId: string) => {
    // Don't do anything if WebSocket is disabled
    if (import.meta.env.VITE_DISABLE_WEBSOCKET === 'true') {
      return
    }

    if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) {
      // Store the subscription for when connection is established
      subscribedJobsRef.current.add(jobId)
      if (!isConnected && !isConnecting) {
        connect()
      }
      return
    }

    subscribedJobsRef.current.add(jobId)
    wsRef.current.send(JSON.stringify({
      type: 'subscribe',
      job_id: jobId
    }))
  }, [isConnected, isConnecting, connect])

  const unsubscribeFromJob = useCallback((jobId: string) => {
    subscribedJobsRef.current.delete(jobId)
    
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({
        type: 'unsubscribe',
        job_id: jobId
      }))
    }
  }, [])

  // Auto-connect on mount (unless disabled)
  useEffect(() => {
    if (import.meta.env.VITE_DISABLE_WEBSOCKET !== 'true') {
      connect()
    }
    return disconnect
  }, [connect, disconnect])

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      disconnect()
    }
  }, [disconnect])

  return {
    isConnected: import.meta.env.VITE_DISABLE_WEBSOCKET === 'true' ? false : isConnected,
    isConnecting: import.meta.env.VITE_DISABLE_WEBSOCKET === 'true' ? false : isConnecting,
    connect,
    disconnect,
    subscribeToJob,
    unsubscribeFromJob
  }
}