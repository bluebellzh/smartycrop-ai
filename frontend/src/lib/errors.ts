// Error handling utilities and custom error types

export class APIError extends Error {
  public readonly code: string
  public readonly status: number
  public readonly detail?: string
  public readonly requestId?: string

  constructor(
    message: string,
    code: string = 'UNKNOWN_ERROR',
    status: number = 500,
    detail?: string,
    requestId?: string
  ) {
    super(message)
    this.name = 'APIError'
    this.code = code
    this.status = status
    this.detail = detail
    this.requestId = requestId
  }
}

export class NetworkError extends Error {
  constructor(message: string = 'Network connection failed') {
    super(message)
    this.name = 'NetworkError'
  }
}

export class ValidationError extends Error {
  public readonly field?: string

  constructor(message: string, field?: string) {
    super(message)
    this.name = 'ValidationError'
    this.field = field
  }
}

export class FileProcessingError extends Error {
  public readonly fileName?: string
  public readonly fileSize?: number

  constructor(message: string, fileName?: string, fileSize?: number) {
    super(message)
    this.name = 'FileProcessingError'
    this.fileName = fileName
    this.fileSize = fileSize
  }
}

// Error parsing utility
export function parseErrorResponse(error: any): APIError {
  if (error.response) {
    // Server responded with error status
    const { status, data } = error.response
    const message = data?.error || data?.message || 'Server error'
    const code = data?.error_code || 'SERVER_ERROR'
    const detail = data?.detail
    const requestId = data?.request_id || error.response.headers?.['x-request-id']

    return new APIError(message, code, status, detail, requestId)
  } else if (error.request) {
    // Network error
    return new APIError('Unable to connect to the server. Please check your internet connection.', 'NETWORK_ERROR', 0)
  } else {
    // Other error
    return new APIError(error.message || 'An unexpected error occurred')
  }
}

// User-friendly error messages
export function getErrorMessage(error: unknown): string {
  if (error instanceof APIError) {
    switch (error.code) {
      case 'UNAUTHORIZED':
        return 'Authentication failed. Please check your API key.'
      case 'FORBIDDEN':
        return 'You do not have permission to perform this action.'
      case 'NOT_FOUND':
        return 'The requested resource was not found.'
      case 'RATE_LIMIT_EXCEEDED':
        return 'Too many requests. Please try again later.'
      case 'INVALID_IMAGE':
        return 'The uploaded image is not valid or corrupted.'
      case 'INVALID_GRID':
        return 'The grid configuration is invalid.'
      case 'FILE_TOO_LARGE':
        return 'The file is too large. Please upload a smaller file.'
      case 'UNSUPPORTED_FORMAT':
        return 'This file format is not supported. Please use PNG, JPEG, GIF, or WebP.'
      case 'PROCESSING_ERROR':
        return 'Failed to process the image. Please try again.'
      case 'STORAGE_ERROR':
        return 'Failed to save the results. Please try again.'
      default:
        return error.message
    }
  } else if (error instanceof NetworkError) {
    return error.message
  } else if (error instanceof ValidationError) {
    return error.message
  } else if (error instanceof FileProcessingError) {
    return error.message
  } else if (error instanceof Error) {
    return error.message
  } else {
    return 'An unexpected error occurred. Please try again.'
  }
}

// Error reporting utility
export function reportError(error: unknown, context?: Record<string, any>) {
  const errorInfo = {
    message: error instanceof Error ? error.message : String(error),
    stack: error instanceof Error ? error.stack : undefined,
    context,
    timestamp: new Date().toISOString(),
    url: window.location.href,
    userAgent: navigator.userAgent
  }

  console.error('Error reported:', errorInfo)

  // In production, send to error reporting service
  if (process.env.NODE_ENV === 'production') {
    // Example: Sentry.captureException(error, { extra: context })
    // Example: LogRocket.captureException(error)
  }
}