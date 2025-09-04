const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || ''

export interface User {
  id: string
  email: string
  full_name?: string
  avatar_url?: string
  email_verified: boolean
  auth_provider: string
  status: string
  role: string
  points_balance: number
  created_at: string
  last_login_at?: string
}

export interface PointsTransaction {
  id: string
  type: 'purchase' | 'usage' | 'bonus' | 'subscription' | 'refund'
  amount: number
  balance_after: number
  description?: string
  created_at: string
  payment_amount?: number
  currency?: string
}

export interface UsageStats {
  total_extractions: number
  points_used: number
  extractions_this_month: number
  points_used_this_month: number
  watermarked_extractions: number
  // Style generation statistics
  total_style_generations: number
  style_generations_this_month: number
  completed_styles: number
  failed_styles: number
  daily_usage?: Array<{
    date: string
    extractions: number
    points_used: number
  }>
}

export interface Payment {
  id: string
  type: 'points' | 'subscription'
  amount: string
  currency: string
  status: 'pending' | 'processing' | 'succeeded' | 'failed' | 'cancelled' | 'refunded'
  product_type: string
  created_at: string
  completed_at?: string
}

export interface Subscription {
  id: string
  plan_id: string
  status: 'active' | 'cancelled' | 'expired' | 'past_due'
  points_per_period: number
  points_remaining: number
  current_period_start: string
  current_period_end: string
  cancelled_at?: string
}

export interface PaymentIntentResponse {
  payment_intent_id: string
  client_secret: string
  amount: number
  currency: string
  status: string
}

interface AuthResponse {
  access_token: string
  refresh_token: string
  user: User
}

export interface ExtractionJob {
  job_id?: string
  jobId?: string
  status: string
  progress?: number
  message?: string
}

// Admin Types
export interface AdminUserListResponse {
  id: string
  email: string
  full_name?: string
  role: 'user' | 'admin'
  status: 'active' | 'suspended' | 'deleted'
  auth_provider: string
  points_balance: number
  created_at: string
  last_login_at?: string
  total_extractions: number
  total_points_used: number
}

export interface AdminUserDetailsResponse extends AdminUserListResponse {
  subscription?: Subscription
  recent_extractions: Array<{
    id: string
    status: string
    created_at: string
    processing_time?: number
    is_watermarked: boolean
  }>
  recent_transactions: Array<{
    id: string
    type: string
    amount: number
    balance_after: number
    created_at: string
    description?: string
  }>
  api_keys_count: number
}

export interface AdminUserUpdateRequest {
  role?: 'user' | 'admin'
  status?: 'active' | 'suspended' | 'deleted'
  points_balance?: number
  full_name?: string
}

export interface AdminUserSearchParams {
  query?: string
  role?: 'user' | 'admin'
  status?: 'active' | 'suspended' | 'deleted'
  auth_provider?: string
  page?: number
  size?: number
}

export interface AdminSystemStatsResponse {
  total_users: number
  active_users: number
  admin_users: number
  total_extractions: number
  extractions_today: number
  total_style_generations: number
  style_generations_today: number
  total_points_used: number
  points_used_today: number
  revenue_total: number
  revenue_this_month: number
  active_subscriptions: number
  api_keys_active: number
  users_growth_7d: number
  extractions_growth_7d: number
  style_generations_growth_7d: number
  revenue_growth_7d: number
}

export interface AdminDashboardResponse {
  stats: AdminSystemStatsResponse
  recent_users: AdminUserListResponse[]
  recent_extractions: Array<{
    id: string
    user_email: string
    status: string
    created_at: string
    processing_time?: number
    is_watermarked: boolean
  }>
  recent_style_jobs?: Array<{
    id: string
    user_email: string
    style_name: string
    status: string
    created_at: string
    processing_time?: number
    points_charged: number
  }>
  recent_payments: Payment[]
  system_health: {
    database: string
    redis: string
    storage: string
    last_check: string
  }
}

export interface AdminBulkActionRequest {
  user_ids: string[]
  action: 'suspend' | 'activate' | 'delete' | 'adjust_points'
  parameters?: { adjustment?: number; [key: string]: unknown }
}

// Error response interfaces
interface ErrorResponse {
  detail?: string
  message?: string
}

interface RateLimitError extends Error {
  isRateLimit?: boolean
  retryAfter?: number | null
}

// Admin settings interfaces
interface AdminSettings {
  smtp_host?: string
  smtp_port?: number
  smtp_username?: string
  smtp_password?: string
  smtp_use_tls?: boolean
  from_email?: string
  [key: string]: unknown
}

// API Background config
interface ApiBackgroundConfig {
  background_type: string
  color?: string
  gradient?: {
    start_color?: string
    end_color?: string
    direction?: string
  }
  pattern?: {
    pattern_type?: string
    color?: string
    size?: number
  }
}

export interface AdminBulkActionResponse {
  success_count: number
  failure_count: number
  results: Array<{
    user_id: string
    success: boolean
    action?: string
    error?: string
    new_balance?: number
  }>
}

export interface PublicConfig {
  signup_bonus_credits: number
  anonymous_free_limit: number
  watermark_enabled: boolean
  features: {
    enable_ai_models: boolean
    enable_webhooks: boolean
    enable_batch_processing: boolean
    enable_svg_export: boolean
    enable_sprite_sheets: boolean
  }
}

// Style Gallery Types
export interface Style {
  id: string
  code: string
  name: string
  description?: string
  gradient?: string
  icon?: string
  preview_image_url?: string
  generation_cost: number
  hd_download_cost: number
  is_active: boolean
  display_order: number
  templates?: StyleTemplate[]
}

export interface StyleTemplate {
  id: string
  code: string
  name: string
  description?: string
  default_model: string
  default_prompt: string
  preview_image_url: string
  thumbnail_image_url: string
  is_active: boolean
  display_order: number
  usage_count?: number
}

export interface AIModel {
  id: string
  code: string
  model_id: string
  name: string
  provider: string
  supports_styles: string[]
  is_premium: boolean
  is_active: boolean
  default_parameters?: Record<string, unknown>
}

export interface StyleJob {
  id: string
  user_id: string
  style_id: string
  template_id?: string
  template?: string  // template code returned from API
  model_id: string
  model?: string     // model code returned from API
  style?: string     // style code returned from API
  status: 'pending' | 'processing' | 'completed' | 'failed'
  original_url?: string
  result_url?: string
  original_file_key?: string
  processed_file_key?: string
  preview_file_key?: string
  final_prompt?: string
  model_parameters?: Record<string, unknown>
  processing_time_ms?: number
  points_charged?: number
  processing_steps?: Array<{
    name: string
    status: 'pending' | 'processing' | 'completed'
    progress: number
  }>
  current_step?: string
  step_progress?: number
  hd_points_charged?: number
  created_at: string
  completed_at?: string
  error_message?: string
}

export interface StyleGenerationRequest {
  style_code: string
  model_code?: string
  template_code?: string
  custom_prompt?: string
  model_parameters?: Record<string, unknown>
}

export interface StyleGenerationResponse {
  job_id: string
  status: string
  message?: string
  estimated_time?: number
}

export class APIClient {
  private baseURL: string
  private token: string | null = null
  private onTokenExpired?: () => void

  constructor() {
    this.baseURL = API_BASE_URL
    // Load token from localStorage if available
    if (typeof window !== 'undefined') {
      this.token = localStorage.getItem('access_token')
    }
  }

  setToken(token: string | null) {
    this.token = token
    if (typeof window !== 'undefined') {
      if (token) {
        localStorage.setItem('access_token', token)
      } else {
        localStorage.removeItem('access_token')
      }
    }
  }

  setTokenExpiredCallback(callback: () => void) {
    this.onTokenExpired = callback
  }

  getToken(): string | null {
    return this.token
  }

  refreshTokenFromStorage() {
    if (typeof window !== 'undefined') {
      const storedToken = localStorage.getItem('access_token')
      this.token = storedToken
    }
  }

  async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = this.baseURL ? `${this.baseURL}${endpoint}` : `/api/v1${endpoint}`
    
    // Refresh token from storage before each request
    if (typeof window !== 'undefined' && !this.token) {
      const storedToken = localStorage.getItem('access_token')
      if (storedToken) {
        this.token = storedToken
      }
    }
    
    const headers: Record<string, string> = {
      ...(options.headers as Record<string, string> || {}),
    }
    
    // Only set Content-Type for non-FormData requests
    if (!(options.body instanceof FormData)) {
      headers['Content-Type'] = 'application/json'
    }

    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`
    }


    let response: Response
    try {
      response = await fetch(url, {
        ...options,
        headers,
        // Don't include credentials when using direct API calls with bearer tokens
      })
    } catch (error) {
      // Only log fetch errors in development and if not a common network error
      if (process.env.NODE_ENV === 'development' && 
          !(error instanceof TypeError && error.message === 'Failed to fetch')) {
        // Errors logged to dev console only
      }
      
      // Check if it's a network error (e.g., server not running)
      if (error instanceof TypeError && error.message === 'Failed to fetch') {
        // This could be CORS or actual network failure
        // Create a more specific error
        const netError = new Error('Unable to connect to server') as Error & { isNetworkError?: boolean }
        netError.isNetworkError = true
        throw netError
      }
      
      throw new Error(`Network error: ${error instanceof Error ? error.message : String(error)}`)
    }

    if (!response.ok) {
      // Try to get error details from response
      let errorDetail = ''
      try {
        const errorData = await response.json()
        errorDetail = errorData.detail || errorData.message || ''
      } catch {
        // Response might not be JSON
        try {
          errorDetail = await response.text()
        } catch {
          errorDetail = 'Unknown error'
        }
      }
      
      // Only log errors for non-401 responses or when in development
      if (response.status !== 401 && process.env.NODE_ENV === 'development') {
        // API errors logged to dev console only
      }
      
      // Handle 401 Unauthorized - token expired
      if (response.status === 401) {
        // Skip token expiration handling for auth endpoints (login, register)
        const isAuthEndpoint = endpoint === '/auth/login' || endpoint === '/auth/register'
        
        if (!isAuthEndpoint) {
          // Clear tokens
          this.setToken(null)
          if (typeof window !== 'undefined') {
            localStorage.removeItem('access_token')
            localStorage.removeItem('refresh_token')
          }
          
          // Call the token expired callback if set
          if (this.onTokenExpired) {
            this.onTokenExpired()
          }
        }
        
        throw new Error(errorDetail || 'Authentication required. Please log in.')
      }
      
      // Handle 403 Forbidden  
      if (response.status === 403) {
        throw new Error(errorDetail || 'Access forbidden. Please check your permissions.')
      }
      
      // Handle 404 Not Found
      if (response.status === 404) {
        const error = new Error(errorDetail || 'Resource not found') as Error & { status?: number }
        error.status = 404
        throw error
      }
      
      // Handle 429 Rate Limit Exceeded
      if (response.status === 429) {
        const retryAfter = response.headers.get('Retry-After')
        const retryMessage = retryAfter 
          ? `Too many requests. Please wait ${retryAfter} seconds before trying again.`
          : 'Too many requests. Please wait a moment before trying again.'
        
        // Create a special rate limit error
        const rateLimitError = new Error(errorDetail || retryMessage)
        ;(rateLimitError as RateLimitError).isRateLimit = true
        ;(rateLimitError as RateLimitError).retryAfter = retryAfter ? parseInt(retryAfter) : null
        
        throw rateLimitError
      }
      
      // Default error for other status codes
      const error = new Error(errorDetail || `HTTP error! status: ${response.status}`) as Error & { status?: number; detail?: string }
      error.status = response.status
      // Store the error detail for better debugging
      if (errorDetail) {
        error.detail = errorDetail
      }
      throw error
    }

    return response.json()
  }

  // Auth endpoints
  async login(email: string, password: string) {
    const response = await this.request<AuthResponse>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    })
    
    this.setToken(response.access_token)
    return response
  }

  async register(email: string, password: string, fullName: string) {
    const response = await this.request<AuthResponse>('/auth/register', {
      method: 'POST',
      body: JSON.stringify({ 
        email, 
        password,
        full_name: fullName 
      }),
    })
    
    this.setToken(response.access_token)
    return response
  }

  async authenticateWithApple(idToken: string, authorizationCode?: string) {
    const response = await this.request<AuthResponse>('/auth/oauth/apple', {
      method: 'POST',
      body: JSON.stringify({
        id_token: idToken,
        authorization_code: authorizationCode
      }),
    })
    
    this.setToken(response.access_token)
    return response
  }

  async logout() {
    this.setToken(null)
  }

  async checkVerificationStatus() {
    return this.request<{ email_verified: boolean; email: string }>('/auth/verification-status')
  }

  async resendVerificationEmail(email: string) {
    return this.request<{ message: string; next_allowed_at: string | null }>('/auth/resend-verification', {
      method: 'POST',
      body: JSON.stringify({ email }),
    })
  }

  async forgotPassword(email: string) {
    return this.request<{ message: string }>('/auth/forgot-password', {
      method: 'POST',
      body: JSON.stringify({ email }),
    })
  }

  async resetPassword(token: string, newPassword: string) {
    const response = await this.request<AuthResponse>('/auth/reset-password', {
      method: 'POST',
      body: JSON.stringify({ 
        token,
        new_password: newPassword 
      }),
    })
    
    this.setToken(response.access_token)
    return response
  }

  // User endpoints
  async getCurrentUser() {
    return this.request<User>('/users/me')
  }

  // Real Estate endpoints
  async processRealEstateBatch(formData: FormData) {
    const headers: Record<string, string> = {}
    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`
    }

    const url = this.baseURL ? `${this.baseURL}/realestate/batch` : '/api/v1/realestate/batch'
    const response = await fetch(url, {
      method: 'POST',
      headers,
      body: formData,
    })

    if (!response.ok) {
      const errorData = await response.json().catch(() => null)
      const errorDetail = errorData?.detail || `HTTP error! status: ${response.status}`
      throw new Error(errorDetail)
    }

    return await response.json()
  }

  async getRealEstatePresets() {
    return await this.request('/realestate/presets')
  }

  // Extraction endpoints
  async createExtraction(formData: FormData) {
    // Don't set Content-Type for FormData - browser will set it with boundary
    const headers: Record<string, string> = {}
    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`
    }

    const url = this.baseURL ? `${this.baseURL}/extractions/` : '/api/extractions/'
    const response = await fetch(url, {
      method: 'POST',
      headers,
      body: formData,
      redirect: 'follow', // Explicitly follow redirects
    })

    if (!response.ok) {
      let errorDetail = 'An error occurred'
      let errorData: ErrorResponse | null = null
      
      try {
        errorData = await response.json()
        errorDetail = errorData?.detail || errorData?.message || errorDetail
      } catch {
        // Response might not be JSON
        try {
          errorDetail = await response.text()
        } catch {
          errorDetail = `HTTP error! status: ${response.status}`
        }
      }
      
      // Extraction submission failed - details available in dev console
      
      // Handle validation errors
      if (response.status === 422 && errorData && Array.isArray(errorData.detail)) {
        const messages = errorData.detail.map((err: { msg: string }) => err.msg).join(', ')
        throw new Error(messages)
      }
      
      // Handle 429 Rate Limit Exceeded
      if (response.status === 429) {
        const retryAfter = response.headers.get('Retry-After')
        const retryMessage = retryAfter 
          ? `Too many requests. Please wait ${retryAfter} seconds before trying again.`
          : 'Too many requests. Please wait a moment before trying again.'
        
        // Create a special rate limit error
        const rateLimitError = new Error(errorDetail || retryMessage)
        ;(rateLimitError as RateLimitError).isRateLimit = true
        ;(rateLimitError as RateLimitError).retryAfter = retryAfter ? parseInt(retryAfter) : null
        
        throw rateLimitError
      }
      
      throw new Error(errorDetail || `HTTP error! status: ${response.status}`)
    }

    const data = await response.json()
    // The API returns the job info directly, not nested in a response object
    return data
  }

  async getExtractionStatus(jobId: string) {
    const response = await this.request<ExtractionJob>(`/extractions/${jobId}`)
    // Normalize the response to always have jobId
    return {
      ...response,
      jobId: response.jobId || response.job_id || jobId,
      status: response.status || 'pending'
    }
  }

  async getExtractionResults(jobId: string) {
    interface APIResponse {
      extracted_icons?: string[]
      icons?: Array<{ 
        downloadUrls?: { png?: string }, 
        url?: string,
        name?: string,
        position?: { row: number, col: number }
      } | string>
      export_urls?: { png?: string }
      processedImageUrl?: string
      processedImage?: { url?: string }
      processed_image_url?: string
      removed_background?: string
      result_url?: string
      final_image_url?: string
      grid_info?: { rows: number, cols: number }
      job_id?: string
      [key: string]: unknown
    }
    
    const response = await this.request<APIResponse>(`/extractions/${jobId}/results`)
    
    // The API might return results in different formats
    // Let's normalize them here
    
    // For portrait/object modes, the result might be in export_urls or the first icon
    let primaryImageUrl: string | undefined
    
    // For icon extraction, get the icon URLs first
    let iconUrls: string[] | undefined
    if (response.icons && response.icons.length > 0) {
      iconUrls = response.icons.map(icon => {
        if (typeof icon === 'string') return icon
        if (typeof icon === 'object' && icon) {
          // Handle both camelCase and snake_case
          const url = (icon as { download_url?: string; downloadUrls?: { png?: string }; url?: string }).download_url || icon.downloadUrls?.png || icon.url || ''
          return url
        }
        return ''
      }).filter((url: string) => url && url !== '')
      
      // If we have icon URLs and they're not empty, use the first one as primary
      if (iconUrls.length > 0 && iconUrls[0] !== '') {
        primaryImageUrl = iconUrls[0]
      }
    }
    
    // Check various possible locations for the processed image
    // For portrait/object modes, prefer the icon URL over export_urls (which returns ZIP)
    if (response.icons && response.icons.length > 0 && iconUrls && iconUrls.length > 0) {
      // Use the icon URL for portrait/object modes
      const firstIcon = response.icons[0]
      if (typeof firstIcon === 'object' && firstIcon && 'download_url' in firstIcon) {
        primaryImageUrl = (firstIcon as { download_url?: string }).download_url
        
        return {
          extracted_icons: response.extracted_icons || iconUrls,
          removed_background: primaryImageUrl,
          result_url: primaryImageUrl,
          export_urls: response.export_urls,
          ...response
        }
      }
    }
    
    // Only use export_urls.png if we don't have icon URLs (for backward compatibility)
    if (!primaryImageUrl && response.export_urls?.png) {
      primaryImageUrl = response.export_urls.png
      
      return {
        extracted_icons: response.extracted_icons || iconUrls,
        removed_background: primaryImageUrl,
        result_url: primaryImageUrl,
        export_urls: response.export_urls,
        ...response
      }
    } else if (response.extracted_icons && response.extracted_icons.length > 0) {
      // Check if extracted_icons contains the URL
      const firstExtracted = response.extracted_icons[0]
      if (firstExtracted && firstExtracted !== '') {
        primaryImageUrl = firstExtracted
      }
    } else if (response.icons && response.icons.length > 0) {
      const firstIcon = response.icons[0]
      if (typeof firstIcon === 'object') {
        primaryImageUrl = firstIcon.downloadUrls?.png || firstIcon.url
      } else if (typeof firstIcon === 'string' && firstIcon) {
        // If the icon is already a URL string
        primaryImageUrl = firstIcon
      }
    } else if (response.processedImageUrl) {
      primaryImageUrl = response.processedImageUrl
    } else if (response.processedImage?.url) {
      primaryImageUrl = response.processedImage.url
    } else if (response.processed_image_url) {
      primaryImageUrl = response.processed_image_url
    }
    
    // Get the job ID for URL construction
    const responseJobId = (response as { job_id?: string }).job_id
    
    // If we have a primaryImageUrl but it's a download URL, convert to storage URL
    if (primaryImageUrl && primaryImageUrl.includes('/download/') && responseJobId) {
      const baseUrl = `${this.baseURL || 'http://localhost:8000'}/api/v1`
      primaryImageUrl = `${baseUrl}/storage/local/results/${responseJobId}/result.png`
    }
    
    // If we still don't have a URL, construct storage URLs based on job_id
    if (!primaryImageUrl && responseJobId) {
      // Use storage endpoints for individual PNG images (not download endpoints which return ZIP)
      const baseUrl = `${this.baseURL || 'http://localhost:8000'}/api/v1`
      // Try a generic result.png first, then specific names
      primaryImageUrl = `${baseUrl}/storage/local/results/${responseJobId}/result.png`
    }
    
    // Final validation of the URL
    if (!primaryImageUrl) {
      console.warn('No primary image URL could be determined from response')
    }
    
    return {
      extracted_icons: response.extracted_icons || iconUrls,
      removed_background: primaryImageUrl || response.removed_background,
      result_url: primaryImageUrl || response.result_url || response.final_image_url,
      export_urls: response.export_urls,
      ...response
    }
  }

  // Background removal endpoints
  async applyBackground(jobId: string, backgroundConfig: {
    type: string
    value?: string
    gradientStart?: string
    gradientEnd?: string
    gradientDirection?: string
    patternType?: string
    patternColor?: string
    patternSize?: number
  }) {
    // Convert frontend BackgroundConfig to API format
    const apiBackground: ApiBackgroundConfig = {
      background_type: backgroundConfig.type
    }
    
    // Map fields based on type
    if (backgroundConfig.type === 'color') {
      apiBackground.color = backgroundConfig.value
    } else if (backgroundConfig.type === 'gradient') {
      apiBackground.gradient = {
        start_color: backgroundConfig.gradientStart,
        end_color: backgroundConfig.gradientEnd,
        direction: backgroundConfig.gradientDirection
      }
    } else if (backgroundConfig.type === 'pattern') {
      apiBackground.pattern = {
        pattern_type: backgroundConfig.patternType,
        color: backgroundConfig.patternColor,
        size: backgroundConfig.patternSize
      }
    }
    
    const payload = {
      job_id: jobId,
      background: apiBackground,
      output_format: 'png',
      quality: 95
    }
    
    // Sending background application request
    
    return this.request<{ success: boolean; message?: string }>(`/extractions/apply-background`, {
      method: 'POST',
      body: JSON.stringify(payload),
    })
  }

  async applyBackgroundWithImage(jobId: string, formData: FormData) {
    const headers: Record<string, string> = {}
    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`
    }

    const url = this.baseURL ? `${this.baseURL}/extractions/${jobId}/background` : `/api/extractions/${jobId}/background`
    const response = await fetch(url, {
      method: 'POST',
      headers,
      body: formData,
    })

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'An error occurred' }))
      throw new Error(error.detail || `HTTP error! status: ${response.status}`)
    }

    return response.json()
  }

  // Points and Payments
  async purchasePoints(pointsAmount: number, paymentMethod = 'stripe') {
    // Ensure we have the latest token before payment
    this.refreshTokenFromStorage()
    
    // Verify we have a token
    if (!this.token) {
      throw new Error('No authentication token found. Please sign in again.')
    }
    
    return this.request<PaymentIntentResponse>('/users/me/purchase-points', {
      method: 'POST',
      body: JSON.stringify({ points_amount: pointsAmount, payment_method: paymentMethod })
    })
  }

  async completePayment(paymentIntentId: string) {
    // Ensure we have the latest token before payment
    this.refreshTokenFromStorage()
    
    // Verify we have a token
    if (!this.token) {
      throw new Error('No authentication token found. Please sign in again.')
    }
    
    // Completing payment
    
    return this.request<{ message: string }>(`/users/me/complete-payment/${paymentIntentId}`, {
      method: 'POST',
      body: JSON.stringify({})
    })
  }

  async getPointsHistory() {
    return this.request<{ balance: number; transactions: PointsTransaction[] }>('/users/me/points')
  }

  async getPaymentHistory() {
    return this.request<{ payments: Payment[]; total_spent: number }>('/users/me/payments')
  }

  // Subscription Management
  async subscribe(planId: string, paymentMethod = 'stripe') {
    return this.request<PaymentIntentResponse>('/users/me/subscribe', {
      method: 'POST',
      body: JSON.stringify({ plan_id: planId, payment_method: paymentMethod })
    })
  }

  async getSubscription() {
    return this.request<Subscription>('/users/me/subscription')
  }

  async cancelSubscription() {
    return this.request<Subscription>('/users/me/subscription/cancel', {
      method: 'POST'
    })
  }

  // Usage Analytics
  async getUsageStats(startDate?: string, endDate?: string) {
    const params = new URLSearchParams()
    if (startDate) params.append('start_date', startDate)
    if (endDate) params.append('end_date', endDate)
    
    const queryString = params.toString()
    return this.request<UsageStats>(`/users/me/usage${queryString ? `?${queryString}` : ''}`)
  }

  // Public config
  async getPublicConfig() {
    // Public config doesn't need authentication
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
    }

    try {
      // Construct URL properly for both proxy and direct modes
      const url = this.baseURL ? `${this.baseURL}/config` : `/api/v1/config`
      const response = await fetch(url, {
        method: 'GET',
        headers,
      })

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }

      return await response.json() as PublicConfig
    } catch {
      // Return default values on error
      return {
        signup_bonus_credits: 10,
        anonymous_free_limit: 3,
        watermark_enabled: true,
        features: {
          enable_ai_models: true,
          enable_webhooks: true,
          enable_batch_processing: true,
          enable_svg_export: true,
          enable_sprite_sheets: true,
        }
      } as PublicConfig
    }
  }

  // Profile Management
  async updateProfile(data: { full_name?: string }) {
    return this.request<User>('/users/me', {
      method: 'PATCH',
      body: JSON.stringify(data)
    })
  }

  // Style Gallery endpoints
  async getAvailableStyles() {
    return this.request<{ styles: Style[] }>('/styles/available')
  }

  async getStyleModels() {
    return this.request<{ models: AIModel[] }>('/styles/models')
  }

  async generateStyle(file: File, options: StyleGenerationRequest) {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('style_code', options.style_code)
    if (options.model_code) formData.append('model_code', options.model_code)
    if (options.template_code) formData.append('template_code', options.template_code)
    if (options.custom_prompt) formData.append('custom_prompt', options.custom_prompt)
    if (options.model_parameters) {
      formData.append('model_parameters', JSON.stringify(options.model_parameters))
    }

    const headers: Record<string, string> = {}
    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`
    }

    const url = this.baseURL ? `${this.baseURL}/styles/generate` : '/api/v1/styles/generate'
    const response = await fetch(url, {
      method: 'POST',
      headers,
      body: formData,
    })

    if (!response.ok) {
      let errorDetail = 'An error occurred'
      try {
        const errorData = await response.json()
        errorDetail = errorData.detail || errorData.message || errorDetail
      } catch {
        errorDetail = `HTTP error! status: ${response.status}`
      }
      
      // Handle 401 Unauthorized - token expired  
      if (response.status === 401) {
        // Clear tokens
        this.setToken(null)
        if (typeof window !== 'undefined') {
          localStorage.removeItem('access_token')
          localStorage.removeItem('refresh_token')
        }
        
        // Call the token expired callback if set
        if (this.onTokenExpired) {
          this.onTokenExpired()
        }
        
        throw new Error('Authentication required. Please log in to generate styles.')
      }
      
      throw new Error(errorDetail)
    }

    return response.json() as Promise<StyleGenerationResponse>
  }

  async getStyleJobStatus(jobId: string) {
    return this.request<StyleJob>(`/styles/status/${jobId}`)
  }

  async downloadStyleHD(jobId: string) {
    return this.request<{ download_url: string; points_charged: number }>(`/styles/download-hd/${jobId}`, {
      method: 'POST'
    })
  }

  async upscaleStyleImage(imageUrl: string, factor: number = 2) {
    console.log('upscaleStyleImage called with:', { imageUrl, factor });
    
    // Handle both blob URLs and regular URLs
    let blob: Blob;
    
    if (imageUrl.startsWith('blob:')) {
      // If it's already a blob URL, fetch it directly
      console.log('Fetching from blob URL');
      const response = await fetch(imageUrl);
      blob = await response.blob();
    } else {
      // Convert relative URL to full URL
      const fullUrl = imageUrl.startsWith('http') 
        ? imageUrl 
        : `${this.baseURL?.replace('/api/v1', '') || 'http://localhost:8000'}${imageUrl}`;
      
      console.log('Fetching from full URL:', fullUrl);
      // Fetch image
      const response = await fetch(fullUrl);
      blob = await response.blob();
    }
    
    console.log('Blob size:', blob.size, 'type:', blob.type);
    // Create a File object from the blob
    const file = new File([blob], 'image.png', { type: blob.type || 'image/png' });
    
    // Create FormData
    const formData = new FormData();
    formData.append('file', file);
    formData.append('upscale_factor', factor.toString());
    formData.append('output_format', 'PNG');
    
    // Make the request with FormData
    const headers: Record<string, string> = {};
    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`;
    }
    // Don't set Content-Type for FormData - browser will set it with boundary
    
    const response = await fetch(`${this.baseURL}/enhancement/upscale`, {
      method: 'POST',
      headers,
      body: formData,
    });
    
    if (!response.ok) {
      const errorText = await response.text();
      let errorDetail = `HTTP error! status: ${response.status}`;
      
      try {
        const errorJson = JSON.parse(errorText);
        errorDetail = errorJson.detail || errorJson.message || errorDetail;
      } catch {
        errorDetail = errorText || errorDetail;
      }
      
      throw new Error(errorDetail);
    }
    
    const result = await response.json();
    
    // Convert the response to match expected format
    return {
      success: result.success,
      image_data: result.image_key ? await this.fetchImageAsBase64(result.image_key) : undefined,
      cost: result.cost,
      error: result.error
    };
  }
  
  private async fetchImageAsBase64(imageKey: string): Promise<string> {
    try {
      // Handle different types of image keys
      let fullUrl: string;
      
      if (imageKey.startsWith('http')) {
        // Already a full URL
        fullUrl = imageKey;
      } else if (imageKey.startsWith('/storage/') || imageKey.startsWith('/api/')) {
        // API path that needs base URL
        fullUrl = `${this.baseURL?.replace('/api/v1', '') || 'http://localhost:8000'}${imageKey}`;
      } else {
        // Assume it's a storage key that needs the full storage endpoint with API prefix
        fullUrl = `${this.baseURL || 'http://localhost:8000/api/v1'}/storage/local/${imageKey}`;
      }
      
      // Add cache-busting parameter to prevent browser caching
      const separator = fullUrl.includes('?') ? '&' : '?';
      fullUrl = `${fullUrl}${separator}t=${Date.now()}`;
      
      const headers: Record<string, string> = {};
      if (this.token) {
        headers['Authorization'] = `Bearer ${this.token}`;
      }
      headers['Cache-Control'] = 'no-cache';
      
      const response = await fetch(fullUrl, { 
        headers,
        cache: 'no-store' // Prevent caching
      });
      if (!response.ok) {
        console.error(`Failed to fetch image from ${fullUrl}: ${response.status}`);
        throw new Error(`Failed to fetch image: ${response.status}`);
      }
      
      const blob = await response.blob();
      
      return new Promise<string>((resolve) => {
        const reader = new FileReader();
        reader.onloadend = () => {
          const base64String = reader.result as string;
          resolve(base64String.split(',')[1]);
        };
        reader.readAsDataURL(blob);
      });
    } catch (error) {
      console.error('Error fetching image as base64:', error);
      throw error;
    }
  }

  async getStyleHistory(limit = 20, offset = 0) {
    return this.request<{ jobs: StyleJob[]; total: number }>(`/styles/history?limit=${limit}&offset=${offset}`)
  }

  async getStyleTemplateImage(style: string, template: string, type: 'preview' | 'thumbnail') {
    const url = this.baseURL 
      ? `${this.baseURL}/styles/templates/${style}/${template}/${type}`
      : `/api/v1/styles/templates/${style}/${template}/${type}`
    return url
  }

  // Admin API Methods
  admin = {
    getDashboard: async () => {
      return this.request<AdminDashboardResponse>('/admin/dashboard')
    },
    
    getSystemStats: async () => {
      return this.request<AdminSystemStatsResponse>('/admin/stats')
    },
    
    getSettings: async () => {
      return this.request<AdminSettings>('/admin/settings')
    },
    
    updateSettings: async (settings: AdminSettings) => {
      return this.request<AdminSettings>('/admin/settings', {
        method: 'PUT',
        body: JSON.stringify(settings)
      })
    },
    
    testEmail: async (recipient: string) => {
      return this.request<{ success: boolean; message?: string }>('/admin/settings/test-email', {
        method: 'POST',
        body: JSON.stringify({ recipient })
      })
    },
    
    getUsers: async (params?: AdminUserSearchParams) => {
      const searchParams = new URLSearchParams()
      if (params?.query) searchParams.append('query', params.query)
      if (params?.role) searchParams.append('role', params.role)
      if (params?.status) searchParams.append('status', params.status)
      if (params?.auth_provider) searchParams.append('auth_provider', params.auth_provider)
      if (params?.page) searchParams.append('page', params.page.toString())
      if (params?.size) searchParams.append('size', params.size.toString())
      
      const queryString = searchParams.toString()
      return this.request<AdminUserListResponse[]>(`/admin/users${queryString ? `?${queryString}` : ''}`)
    },
    
    getUserDetails: async (userId: string) => {
      return this.request<AdminUserDetailsResponse>(`/admin/users/${userId}`)
    },
    
    updateUser: async (userId: string, data: AdminUserUpdateRequest) => {
      return this.request<AdminUserDetailsResponse>(`/admin/users/${userId}`, {
        method: 'PATCH',
        body: JSON.stringify(data)
      })
    },
    
    bulkAction: async (action: AdminBulkActionRequest) => {
      return this.request<AdminBulkActionResponse>('/admin/users/bulk-action', {
        method: 'POST',
        body: JSON.stringify(action)
      })
    },
    
    // Analytics endpoints
    getPaymentSuccessRates: async (params?: { days?: number; time_bucket?: string }) => {
      const searchParams = new URLSearchParams()
      if (params?.days) searchParams.append('days', params.days.toString())
      if (params?.time_bucket) searchParams.append('time_bucket', params.time_bucket)
      
      const queryString = searchParams.toString()
      return this.request<{ success_rate: number; period: string }>(`/admin/analytics/payment-success-rates${queryString ? `?${queryString}` : ''}`)
    },
    
    getAverageTransactionValue: async (params?: { days?: number; segment_by?: string }) => {
      const searchParams = new URLSearchParams()
      if (params?.days) searchParams.append('days', params.days.toString())
      if (params?.segment_by) searchParams.append('segment_by', params.segment_by)
      
      const queryString = searchParams.toString()
      return this.request<{ average_value: number; period: string }>(`/admin/analytics/average-transaction-value${queryString ? `?${queryString}` : ''}`)
    },
    
    getSubscriptionChurn: async (params?: { months?: number; cohort_period?: string }) => {
      const searchParams = new URLSearchParams()
      if (params?.months) searchParams.append('months', params.months.toString())
      if (params?.cohort_period) searchParams.append('cohort_period', params.cohort_period)
      
      const queryString = searchParams.toString()
      return this.request<{ churn_rate: number; period: string }>(`/admin/analytics/subscription-churn${queryString ? `?${queryString}` : ''}`)
    },
    
    getAnalyticsAlerts: async () => {
      return this.request<Array<{ id: string; type: string; message: string; severity: string; created_at: string }>>('/admin/analytics/alerts')
    }
  }

  // Batch Processing Methods
  async uploadFile(formData: FormData) {
    // Upload a single file using the regular extraction endpoint
    // This creates a job and returns the job ID
    return this.request<{
      job_id: string
      status: string
      message: string
      file_url?: string
    }>('/extractions/', {
      method: 'POST',
      body: formData,
      // Don't set Content-Type header for FormData - browser will set it with boundary
      headers: {}
    })
  }

  async createBatchExtraction(formData: FormData) {
    // Ensure we have authentication
    this.refreshTokenFromStorage()
    
    if (!this.token) {
      throw new Error('Authentication required. Please sign in to use batch processing.')
    }
    
    const headers: Record<string, string> = {
      'Authorization': `Bearer ${this.token}`
    }
    
    const url = this.baseURL ? `${this.baseURL}/batch-extractions/upload` : '/api/v1/batch-extractions/upload'
    
    const response = await fetch(url, {
      method: 'POST',
      headers,
      body: formData // Browser will set Content-Type with boundary
    })
    
    if (!response.ok) {
      let errorDetail = 'Failed to create batch'
      try {
        const errorData = await response.json()
        if (errorData.detail) {
          if (Array.isArray(errorData.detail)) {
            errorDetail = errorData.detail.map((e: { msg?: string; message?: string }) => e.msg || e.message || JSON.stringify(e)).join(', ')
          } else {
            errorDetail = errorData.detail
          }
        } else if (errorData.message) {
          errorDetail = errorData.message
        }
      } catch {
        errorDetail = `HTTP error! status: ${response.status}`
      }
      
      if (response.status === 401) {
        throw new Error('Authentication required. Please sign in to use batch processing.')
      } else if (response.status === 402) {
        throw new Error('Insufficient points. Please purchase more points to continue.')
      } else if (response.status === 422) {
        throw new Error(`Validation error: ${errorDetail}`)
      }
      
      throw new Error(errorDetail)
    }
    
    return response.json()
  }

  async createBatch(data: {
    mode: string
    images: Array<{ url: string; jobId: string }>
    priority?: string
  }) {
    return this.request<{
      id: string
      status: string
      totalJobs: number
      completedJobs: number
      failedJobs: number
      pointsReserved: number
      pointsUsed: number
      pointsRefunded: number
      progress: number
      createdAt: string
    }>('/batch-extractions/', {
      method: 'POST',
      body: JSON.stringify(data)
    })
  }

  async getBatchStatus(batchId: string) {
    return this.request<{
      batch_id: string
      total_jobs: number
      completed_jobs: number
      failed_jobs: number
      processing_jobs: number
      status: string
      progress: number
      estimated_completion?: string
      points_used: number
      points_reserved: number
      completedJobs: number
      failedJobs: number
      pointsUsed: number
      pointsRefunded: number
      results?: Array<{
        jobId: string
        originalUrl: string
        resultUrl: string
        status: string
        error?: string
        processingTime?: number
      }>
    }>(`/batch-extractions/${batchId}`)
  }

  // Results are now included in the getBatchStatus response (jobs field)
  // No separate getBatchResults method needed

  async getBatchAnalytics() {
    return this.request<{
      summary: {
        total_batches: number
        total_images: number
        successful_images: number
        failed_images: number
        success_rate: number
        total_points_spent: number
        avg_processing_time: number
      }
      trends: Array<{
        date: string
        batches: number
        images: number
      }>
    }>('/batch-extractions/analytics/dashboard')
  }

  async getAnalytics() {
    try {
      const data = await this.getBatchAnalytics()
      return {
        totalProcessed: data.summary?.total_images || 0,
        successRate: data.summary?.success_rate || 0,
        averageProcessingTime: data.summary?.avg_processing_time || 0,
        pointsSpent: data.summary?.total_points_spent || 0,
        recentBatches: data.trends || []
      }
    } catch (_error) {
      // Return default values if the endpoint fails
      return {
        totalProcessed: 0,
        successRate: 0,
        averageProcessingTime: 0,
        pointsSpent: 0,
        recentBatches: []
      }
    }
  }

  async downloadBatchResults(batchId: string) {
    return this.request<{
      download_url: string
      expires_in: number
      file_count: number
    }>(`/batch-extractions/${batchId}/download`, {
      method: 'POST'
    })
  }

  async retryFailedJobs(batchId: string) {
    return this.request<{
      message: string
      retried_count: number
      batch_id: string
    }>(`/batch-extractions/${batchId}/retry-failed`, {
      method: 'POST'
    })
  }

  async cancelBatch(batchId: string) {
    return this.request<{
      message: string
      cancelled_count: number
      batch_id: string
      points_refunded: boolean
    }>(`/batch-extractions/${batchId}`, {
      method: 'DELETE'
    })
  }

  async getBatchHistory(limit = 10, offset = 0) {
    return this.request<{
      batches: Array<{
        batch_id: string
        created_at: string
        status: string
        total_images: number
        completed: number
        failed: number
        points_used: number
        processing_time: number
        mode: string
      }>
      limit: number
      offset: number
    }>(`/batch-extractions/history/list?limit=${limit}&offset=${offset}`)
  }
}

export const apiClient = new APIClient()

// Convenience exports for commonly used methods
export const forgotPassword = (email: string) => apiClient.forgotPassword(email)
export const resetPassword = (token: string, newPassword: string) => apiClient.resetPassword(token, newPassword)