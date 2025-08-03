/**
 * Configuration helpers for handling different environments
 */

/**
 * Get the API base URL for direct backend calls (OAuth redirects, etc)
 * This is different from the API client baseURL which might use proxy
 */
export function getBackendUrl(): string {
  // In production, use the configured API URL
  if (process.env.NEXT_PUBLIC_API_URL) {
    return process.env.NEXT_PUBLIC_API_URL
  }
  
  // In development with Docker, use the direct backend URL
  if (typeof window !== 'undefined' && window.location.hostname === 'localhost') {
    return 'http://localhost:8000'
  }
  
  // For other development environments (like ngrok), construct from current origin
  if (typeof window !== 'undefined') {
    // Replace the port with 8000 for backend
    const url = new URL(window.location.origin)
    url.port = '8000'
    return url.toString().replace(/\/$/, '') // Remove trailing slash
  }
  
  // Fallback
  return 'http://localhost:8000'
}

/**
 * Check if we should use the API proxy
 */
export function useApiProxy(): boolean {
  return !process.env.NEXT_PUBLIC_API_URL
}