const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1'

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

interface AuthResponse {
  access_token: string
  refresh_token: string
  user: User
}

interface ExtractionJob {
  job_id: string
  status: string
  progress?: number
  message?: string
}

export class APIClient {
  private baseURL: string
  private token: string | null = null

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

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = `${this.baseURL}${endpoint}`
    
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      ...(options.headers as Record<string, string> || {}),
    }

    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`
    }

    const response = await fetch(url, {
      ...options,
      headers,
    })

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'An error occurred' }))
      throw new Error(error.detail || `HTTP error! status: ${response.status}`)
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

  async logout() {
    this.setToken(null)
  }

  // User endpoints
  async getCurrentUser() {
    return this.request<User>('/users/me')
  }

  // Extraction endpoints
  async createExtraction(formData: FormData) {
    // Don't set Content-Type for FormData - browser will set it with boundary
    const headers: Record<string, string> = {}
    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`
    }

    const response = await fetch(`${this.baseURL}/extractions/`, {
      method: 'POST',
      headers,
      body: formData,
    })

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'An error occurred' }))
      
      // Handle validation errors
      if (response.status === 422 && Array.isArray(error.detail)) {
        const messages = error.detail.map((err: { msg: string }) => err.msg).join(', ')
        throw new Error(messages)
      }
      
      throw new Error(error.detail || `HTTP error! status: ${response.status}`)
    }

    const data = await response.json()
    // The API returns the job info directly, not nested in a response object
    return data
  }

  async getExtractionStatus(jobId: string) {
    return this.request<ExtractionJob>(`/extractions/${jobId}`)
  }

  async getExtractionResults(jobId: string) {
    return this.request<{
      extracted_icons?: string[]
      removed_background?: string
      result_url?: string
    }>(`/extractions/${jobId}/results`)
  }

  // Background removal endpoints
  async applyBackground(jobId: string, backgroundConfig: {
    type: string
    value: string
  }) {
    return this.request<ExtractionJob>(`/extractions/${jobId}/background`, {
      method: 'POST',
      body: JSON.stringify(backgroundConfig),
    })
  }
}

export const apiClient = new APIClient()