const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1'

export class APIClient {
  private baseURL: string
  private token: string | null = null

  constructor() {
    this.baseURL = API_BASE_URL
    // Load token from localStorage if available
    if (typeof window !== 'undefined') {
      this.token = localStorage.getItem('auth_token')
    }
  }

  setToken(token: string | null) {
    this.token = token
    if (typeof window !== 'undefined') {
      if (token) {
        localStorage.setItem('auth_token', token)
      } else {
        localStorage.removeItem('auth_token')
      }
    }
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = `${this.baseURL}${endpoint}`
    
    const headers: HeadersInit = {
      'Content-Type': 'application/json',
      ...options.headers,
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
    const response = await this.request<{
      access_token: string
      refresh_token: string
      user: any
    }>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    })
    
    this.setToken(response.access_token)
    return response
  }

  async register(email: string, password: string, fullName: string) {
    const response = await this.request<{
      access_token: string
      refresh_token: string
      user: any
    }>('/auth/register', {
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
    return this.request<any>('/users/me')
  }

  // Extraction endpoints
  async createExtraction(formData: FormData) {
    const response = await fetch(`${this.baseURL}/extractions/`, {
      method: 'POST',
      headers: {
        ...(this.token && { 'Authorization': `Bearer ${this.token}` }),
      },
      body: formData,
    })

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'An error occurred' }))
      throw new Error(error.detail || `HTTP error! status: ${response.status}`)
    }

    return response.json()
  }

  async getExtractionStatus(jobId: string) {
    return this.request<any>(`/extractions/${jobId}`)
  }

  async getExtractionResults(jobId: string) {
    return this.request<any>(`/extractions/${jobId}/results`)
  }

  // Background removal endpoints
  async applyBackground(jobId: string, backgroundConfig: any) {
    return this.request<any>(`/extractions/${jobId}/background`, {
      method: 'POST',
      body: JSON.stringify(backgroundConfig),
    })
  }
}

export const apiClient = new APIClient()