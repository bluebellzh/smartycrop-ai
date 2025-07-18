// Environment configuration for the Icon Extractor frontend

export interface AppConfig {
  apiBaseUrl: string
  wsBaseUrl: string
  apiKey?: string
  isDevelopment: boolean
  isProduction: boolean
  maxFileSize: number
  supportedFormats: string[]
}

// Get environment variable with fallback
function getEnvVar(key: string, fallback: string = ''): string {
  if (typeof window !== 'undefined') {
    // Client-side - use window.__ENV__ or import.meta.env
    return (window as any).__ENV__?.[key] || import.meta.env[key as keyof ImportMetaEnv] || fallback
  }
  return import.meta.env[key as keyof ImportMetaEnv] || fallback
}

// Configuration based on environment
export const config: AppConfig = {
  apiBaseUrl: getEnvVar('VITE_API_BASE_URL', 'http://localhost:8000/api/v1'),
  wsBaseUrl: getEnvVar('VITE_WS_BASE_URL', ''),  // No default - empty means disabled
  apiKey: getEnvVar('VITE_API_KEY'),
  isDevelopment: getEnvVar('VITE_NODE_ENV', 'development') === 'development',
  isProduction: getEnvVar('VITE_NODE_ENV', 'development') === 'production',
  maxFileSize: parseInt(getEnvVar('VITE_MAX_FILE_SIZE', '52428800')), // 50MB default
  supportedFormats: getEnvVar('VITE_SUPPORTED_FORMATS', 'png,jpg,jpeg,gif,webp').split(',')
}

// Validation
if (config.isProduction && !config.apiKey) {
  console.warn('API key not configured for production environment')
}

// Export for debugging in development
if (config.isDevelopment) {
  console.log('App config:', config)
}