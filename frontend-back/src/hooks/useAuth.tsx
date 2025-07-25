import { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { api } from '@/lib/api';

interface User {
  id: string;
  email: string;
  full_name?: string;
  avatar_url?: string;
  email_verified: boolean;
  auth_provider: string;
  status: string;
  role: string;
  points_balance: number;
  created_at: string;
  last_login_at?: string;
}

interface AuthContextType {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string, fullName?: string) => Promise<void>;
  loginWithGoogle: () => void;
  loginWithFacebook: () => void;
  loginWithApple: () => void;
  logout: () => Promise<void>;
  refreshToken: () => Promise<void>;
  refreshUser: () => Promise<User>;
}

const AuthContext = createContext<AuthContextType | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    checkAuth();
  }, []);

  const checkAuth = async () => {
    try {
      const accessToken = localStorage.getItem('access_token');
      if (!accessToken) {
        setLoading(false);
        return;
      }

      // Set auth header
      api.defaults.headers.common['Authorization'] = `Bearer ${accessToken}`;

      // Get user profile
      const response = await api.get('/users/me');
      setUser(response.data);
    } catch (error) {
      // Token might be expired, try to refresh
      try {
        await refreshToken();
      } catch (refreshError) {
        // Refresh failed, clear auth
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        delete api.defaults.headers.common['Authorization'];
      }
    } finally {
      setLoading(false);
    }
  };

  // Function to refresh user data (e.g., after points are spent)
  const refreshUser = async () => {
    try {
      const response = await api.get('/users/me');
      setUser(response.data);
      return response.data;
    } catch (error) {
      console.error('Failed to refresh user data:', error);
      throw error;
    }
  };

  const login = async (email: string, password: string) => {
    try {
      const response = await api.post('/auth/login', { email, password });
      const { access_token, refresh_token, user } = response.data;

      // Store tokens
      localStorage.setItem('access_token', access_token);
      localStorage.setItem('refresh_token', refresh_token);

      // Set auth header
      api.defaults.headers.common['Authorization'] = `Bearer ${access_token}`;

      setUser(user);
    } catch (error: any) {
      // Handle validation errors
      if (error.response?.status === 422 && error.response?.data?.detail) {
        const details = error.response.data.detail;
        if (Array.isArray(details)) {
          const messages = details.map((err: any) => err.msg || err.message).join(', ');
          throw new Error(messages);
        }
      }
      throw new Error(error.response?.data?.detail || 'Login failed');
    }
  };

  const register = async (email: string, password: string, fullName?: string) => {
    try {
      const response = await api.post('/auth/register', {
        email,
        password,
        full_name: fullName,
      });
      const { access_token, refresh_token, user } = response.data;

      // Store tokens
      localStorage.setItem('access_token', access_token);
      localStorage.setItem('refresh_token', refresh_token);

      // Set auth header
      api.defaults.headers.common['Authorization'] = `Bearer ${access_token}`;

      setUser(user);
    } catch (error: any) {
      // Handle validation errors from 422 response
      if (error.response?.status === 422 && error.response?.data?.detail) {
        const details = error.response.data.detail;
        if (Array.isArray(details)) {
          // Pydantic validation errors come as an array
          const messages = details.map((err: any) => err.msg || err.message).join(', ');
          throw new Error(messages);
        }
      }
      throw new Error(error.response?.data?.detail || 'Registration failed');
    }
  };

  const refreshToken = async () => {
    const currentRefreshToken = localStorage.getItem('refresh_token');
    if (!currentRefreshToken) {
      throw new Error('No refresh token');
    }

    try {
      const response = await api.post('/auth/refresh', {
        refresh_token: currentRefreshToken,
      });
      const { access_token, refresh_token: newRefreshToken, user } = response.data;

      // Update tokens
      localStorage.setItem('access_token', access_token);
      localStorage.setItem('refresh_token', newRefreshToken);

      // Update auth header
      api.defaults.headers.common['Authorization'] = `Bearer ${access_token}`;

      setUser(user);
    } catch (error) {
      throw error;
    }
  };

  const loginWithGoogle = () => {
    // Redirect to Google OAuth
    const apiUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
    window.location.href = `${apiUrl}/api/v1/auth/oauth/google?redirect_uri=${window.location.origin}/auth/callback`;
  };

  const loginWithFacebook = () => {
    // Redirect to Facebook OAuth
    const apiUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
    window.location.href = `${apiUrl}/api/v1/auth/oauth/facebook?redirect_uri=${window.location.origin}/auth/callback`;
  };

  const loginWithApple = () => {
    // TODO: Implement Apple ID login
    console.log('Apple ID login not yet implemented');
  };

  const logout = async () => {
    try {
      await api.post('/api/v1/auth/logout');
    } catch (error) {
      // Ignore logout errors
    } finally {
      // Clear local storage
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');

      // Clear auth header
      delete api.defaults.headers.common['Authorization'];

      setUser(null);
    }
  };

  // Set up axios interceptor for token refresh
  useEffect(() => {
    const interceptor = api.interceptors.response.use(
      (response) => response,
      async (error) => {
        const originalRequest = error.config;

        // Don't retry auth endpoints to avoid infinite loops
        if (originalRequest.url?.includes('/auth/')) {
          return Promise.reject(error);
        }

        if (error.response?.status === 401 && !originalRequest._retry) {
          originalRequest._retry = true;

          try {
            await refreshToken();
            // Retry original request with new token
            const newToken = localStorage.getItem('access_token');
            if (newToken) {
              originalRequest.headers['Authorization'] = `Bearer ${newToken}`;
              return api(originalRequest);
            }
          } catch (refreshError) {
            // Refresh failed, logout user
            console.error('Token refresh failed:', refreshError);
            await logout();
            return Promise.reject(refreshError);
          }
        }

        return Promise.reject(error);
      }
    );

    return () => {
      api.interceptors.response.eject(interceptor);
    };
  }, []);

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        login,
        register,
        loginWithGoogle,
        loginWithFacebook,
        loginWithApple,
        logout,
        refreshToken,
        refreshUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}