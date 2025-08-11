'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { motion, AnimatePresence } from 'framer-motion'
import { Card } from '@/components/ui/card'
import { 
  Mail, Lock, User, ArrowLeft, Eye, EyeOff,
  Check, AlertCircle, Loader2
} from 'lucide-react'
import { useAuth } from '@/contexts/AuthContext'
import { SmartyCropLogo } from '@/components/shared/SmartyCropLogo'
import { fetchPricingConfig } from '@/lib/pricing-api'

interface AppleSignInConfig {
  clientId: string
  scope: string
  redirectURI: string
  state: string
  usePopup: boolean
}

interface AppleSignInResponse {
  authorization: {
    code: string
    id_token: string
  }
}

interface AppleID {
  auth: {
    init: (config: Partial<AppleSignInConfig>) => void
    signIn: (config: AppleSignInConfig) => Promise<AppleSignInResponse>
  }
}
import { getBackendUrl } from '@/lib/config'

// Professional gradient background with animated orbs
const BackgroundAnimation = () => (
  <div className="fixed inset-0 overflow-hidden">
    <div className="absolute inset-0 bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900" />
    <div className="absolute inset-0 bg-[url('/grid.svg')] opacity-10" />
    
    {/* Animated gradient orbs */}
    <motion.div
      className="absolute -top-40 -right-40 w-80 h-80 bg-purple-500 rounded-full mix-blend-multiply filter blur-3xl opacity-20"
      animate={{
        x: [0, 50, 0],
        y: [0, -30, 0],
      }}
      transition={{
        duration: 20,
        repeat: Infinity,
        ease: "easeInOut",
      }}
    />
    <motion.div
      className="absolute -bottom-40 -left-40 w-80 h-80 bg-pink-500 rounded-full mix-blend-multiply filter blur-3xl opacity-20"
      animate={{
        x: [0, -50, 0],
        y: [0, 30, 0],
      }}
      transition={{
        duration: 15,
        repeat: Infinity,
        ease: "easeInOut",
      }}
    />
    <motion.div
      className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-80 h-80 bg-blue-500 rounded-full mix-blend-multiply filter blur-3xl opacity-20"
      animate={{
        scale: [1, 1.2, 1],
      }}
      transition={{
        duration: 18,
        repeat: Infinity,
        ease: "easeInOut",
      }}
    />
  </div>
)

// Password strength indicator with requirement checklist
const PasswordStrength = ({ password }: { password: string }) => {
  const requirements = [
    { label: '8+ characters', met: password.length >= 8 },
    { label: 'Uppercase letter', met: /[A-Z]/.test(password) },
    { label: 'Lowercase letter', met: /[a-z]/.test(password) },
    { label: 'Number', met: /[0-9]/.test(password) },
    { label: 'Special character', met: /[!@#$%^&*(),.?":{}|<>]/.test(password) },
  ]

  const metCount = requirements.filter(req => req.met).length
  const strength = metCount
  const strengthText = ['Very Weak', 'Weak', 'Fair', 'Good', 'Strong'][strength - 1] || 'Very Weak'
  const strengthColor = ['bg-red-500', 'bg-red-500', 'bg-orange-500', 'bg-yellow-500', 'bg-green-500'][strength - 1] || 'bg-gray-700'

  if (!password) return null

  return (
    <div className="mt-2 space-y-2">
      <div className="flex gap-1">
        {[...Array(5)].map((_, i) => (
          <div
            key={i}
            className={`h-1 flex-1 rounded-full transition-all duration-300 ${
              i < strength ? strengthColor : 'bg-gray-700'
            }`}
          />
        ))}
      </div>
      <div className="space-y-1">
        {requirements.map((req, i) => (
          <div key={i} className="flex items-center gap-1.5 text-xs">
            {req.met ? (
              <Check className="h-3 w-3 text-green-400" />
            ) : (
              <div className="h-3 w-3 rounded-full border border-gray-500" />
            )}
            <span className={req.met ? 'text-green-400' : 'text-gray-500'}>
              {req.label}
            </span>
          </div>
        ))}
      </div>
      {strength > 0 && (
        <p className={`text-xs ${
          strength === 5 ? 'text-green-400' : 'text-gray-400'
        }`}>
          Password strength: {strengthText}
        </p>
      )}
    </div>
  )
}

export function ProfessionalLoginPage() {
  const router = useRouter()
  const { login, register, user, handleOAuthCallback } = useAuth()
  const [isLogin, setIsLogin] = useState(true)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({})
  const [touchedFields, setTouchedFields] = useState<Record<string, boolean>>({})
  const [freePoints, setFreePoints] = useState(10) // Default fallback
  
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    fullName: ''
  })
  const [acceptedTerms, setAcceptedTerms] = useState(false)

  // Reset checkbox when switching between login/signup
  useEffect(() => {
    setAcceptedTerms(false)
  }, [isLogin])

  // Redirect if already logged in and verified
  useEffect(() => {
    if (user && user.email_verified) {
      router.push('/extract')
    } else if (user && !user.email_verified) {
      router.push('/verify-email')
    }
  }, [user, router])

  // Field validation
  const validateField = (field: string, value: string) => {
    const errors: Record<string, string> = {}
    
    switch (field) {
      case 'email':
        if (!value) {
          errors.email = 'Email is required'
        } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value)) {
          errors.email = 'Please enter a valid email'
        }
        break
      case 'password':
        if (!value) {
          errors.password = 'Password is required'
        } else if (!isLogin) {
          if (value.length < 8) {
            errors.password = 'Password must be at least 8 characters'
          } else if (!/[!@#$%^&*(),.?":{}|<>]/.test(value)) {
            errors.password = 'Password must contain a special character'
          } else if (!/[A-Z]/.test(value)) {
            errors.password = 'Password must contain at least one uppercase letter'
          } else if (!/[a-z]/.test(value)) {
            errors.password = 'Password must contain at least one lowercase letter'
          } else if (!/[0-9]/.test(value)) {
            errors.password = 'Password must contain at least one number'
          }
        }
        break
      case 'fullName':
        if (!isLogin && !value) {
          errors.fullName = 'Full name is required'
        }
        break
    }
    
    setFieldErrors(prev => ({ ...prev, [field]: errors[field] || '' }))
  }

  const handleFieldChange = (field: string, value: string) => {
    setFormData(prev => ({ ...prev, [field]: value }))
    if (touchedFields[field]) {
      validateField(field, value)
    }
  }

  const handleFieldBlur = (field: string) => {
    setTouchedFields(prev => ({ ...prev, [field]: true }))
    validateField(field, formData[field as keyof typeof formData])
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    
    // Check terms acceptance for signup
    if (!isLogin && !acceptedTerms) {
      setError('Please accept the Terms of Service and Privacy Policy to continue')
      return
    }
    
    // Validate all fields
    Object.keys(formData).forEach(field => {
      validateField(field, formData[field as keyof typeof formData])
      setTouchedFields(prev => ({ ...prev, [field]: true }))
    })
    
    // Check for errors
    const hasErrors = Object.values(fieldErrors).some(error => error)
    if (hasErrors) return
    
    setIsLoading(true)

    try {
      if (isLogin) {
        await login(formData.email, formData.password)
        // Redirect is handled by AuthContext based on verification status
      } else {
        await register(formData.email, formData.password, formData.fullName)
        // User will be redirected to verification page by AuthContext
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
    } finally {
      setIsLoading(false)
    }
  }

  const handleOAuth = (provider: 'google') => {
    const redirectUri = encodeURIComponent(window.location.origin + '/auth/callback')
    // For OAuth providers that need server-side handling, we need the actual backend URL
    const backendUrl = getBackendUrl()
    window.location.href = `${backendUrl}/auth/oauth/${provider}?redirect_uri=${redirectUri}`
  }

  const handleAppleSignIn = async () => {
    try {
      // Load Apple Sign In SDK
      const AppleID = (window as typeof window & { AppleID?: AppleID }).AppleID
      if (!AppleID) {
        throw new Error('Apple Sign In SDK not loaded')
      }

      console.log('Initiating Apple Sign In...')
      
      try {
        const data = await AppleID.auth.signIn({
          clientId: process.env.NEXT_PUBLIC_APPLE_CLIENT_ID || 'com.smartycrop',
          scope: 'name email',
          redirectURI: process.env.NEXT_PUBLIC_APPLE_REDIRECT_URI || `${window.location.origin}/auth/apple/callback`,
          state: Math.random().toString(36).substring(2, 15),
          usePopup: true
        })
        console.log('Apple Sign In response:', data)
        
        if (!data?.authorization?.id_token || !data?.authorization?.code) {
          console.error('Missing authorization data from Apple:', data)
          throw new Error('Invalid response from Apple Sign In')
        }
        
        // Send the authorization data to your backend
        // Use proxy endpoint when NEXT_PUBLIC_API_URL is empty
        const apiUrl = process.env.NEXT_PUBLIC_API_URL ? 
          `${process.env.NEXT_PUBLIC_API_URL}/auth/oauth/apple` : 
          '/api/v1/auth/oauth/apple'
        
        console.log('Sending to backend:', apiUrl)
        
        const response = await fetch(apiUrl, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            id_token: data.authorization.id_token,
            authorization_code: data.authorization.code,
          }),
        })

        if (!response.ok) {
          const errorText = await response.text()
          console.error('Backend authentication failed:', response.status, errorText)
          throw new Error(`Apple authentication failed: ${response.status}`)
        }

        const result = await response.json()
        console.log('Backend response:', result)
        
        // Handle the authentication response
        if (result.access_token) {
          await handleOAuthCallback(result.access_token, result.refresh_token)
        } else {
          throw new Error('No access token received from backend')
        }
      } catch (appleError: unknown) {
        // Handle Apple SDK specific errors
        if (appleError && typeof appleError === 'object' && 'error' in appleError) {
          const errorObj = appleError as { error: string }
          console.error('Apple SDK error:', errorObj.error)
          if (errorObj.error === 'popup_closed_by_user') {
            return // User cancelled, don't show error
          }
          throw new Error(`Apple Sign In error: ${errorObj.error}`)
        }
        throw appleError
      }
    } catch (error) {
      console.error('Apple Sign In error:', error)
      setError(error instanceof Error ? error.message : 'Apple Sign In failed. Please try again.')
    }
  }

  // Fetch free points configuration
  useEffect(() => {
    const fetchFreePoints = async () => {
      try {
        const config = await fetchPricingConfig()
        setFreePoints(config.free_points_signup)
      } catch {
        // Silently use fallback value - error is already handled in fetchPricingConfig
        // Keep default fallback value
      }
    }
    fetchFreePoints()
  }, [])

  // Load Apple Sign In SDK
  useEffect(() => {
    const script = document.createElement('script')
    script.src = 'https://appleid.cdn-apple.com/appleauth/static/jsapi/appleid/1/en_US/appleid.auth.js'
    script.async = true
    script.onload = () => {
      const AppleID = (window as typeof window & { AppleID?: AppleID }).AppleID
      const appleClientId = process.env.NEXT_PUBLIC_APPLE_CLIENT_ID || 'com.smartycrop'
      if (AppleID && appleClientId) {
        AppleID.auth.init({
          clientId: appleClientId,
          scope: 'name email',
          redirectURI: process.env.NEXT_PUBLIC_APPLE_REDIRECT_URI || `${window.location.origin}/auth/apple/callback`,
          usePopup: true,
        })
      }
    }
    document.body.appendChild(script)

    return () => {
      document.body.removeChild(script)
    }
  }, [])

  return (
    <div className="min-h-screen relative flex items-center justify-center p-4">
      <BackgroundAnimation />
      
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="w-full max-w-md relative z-10"
      >
        <motion.button
          whileHover={{ x: -5 }}
          onClick={() => router.push('/')}
          className="mb-6 flex items-center text-white/70 hover:text-white transition-colors"
        >
          <ArrowLeft className="mr-2 h-4 w-4" />
          Back to Home
        </motion.button>

        <Card className="backdrop-blur-xl bg-white/10 border-white/20 shadow-2xl p-8">
          {/* Logo and Title */}
          <motion.div 
            className="text-center mb-8"
            initial={{ scale: 0.9 }}
            animate={{ scale: 1 }}
            transition={{ duration: 0.3 }}
          >
            <motion.div 
              className="flex justify-center mb-4"
              whileHover={{ scale: 1.05 }}
              transition={{ type: "spring", stiffness: 400 }}
            >
              <div className="p-4 bg-white rounded-2xl shadow-lg">
                <SmartyCropLogo size={40} />
              </div>
            </motion.div>
            <h1 className="text-3xl font-bold text-white mb-2">
              {isLogin ? 'Welcome Back' : 'Join SmartyCrop'}
            </h1>
            <p className="text-white/70">
              {isLogin 
                ? 'Continue your creative journey' 
                : `Start with ${freePoints} free premium credits`}
            </p>
          </motion.div>

          {/* Form */}
          <form onSubmit={handleSubmit} className="space-y-5">
            <AnimatePresence mode="wait">
              {!isLogin && (
                <motion.div
                  initial={{ opacity: 0, height: 0 }}
                  animate={{ opacity: 1, height: 'auto' }}
                  exit={{ opacity: 0, height: 0 }}
                  transition={{ duration: 0.3 }}
                >
                  <label className="block text-sm font-medium text-white/90 mb-2">
                    Full Name
                  </label>
                  <div className="relative">
                    <User className="absolute left-3 top-3.5 h-5 w-5 text-white/50" />
                    <input
                      type="text"
                      value={formData.fullName}
                      onChange={(e) => handleFieldChange('fullName', e.target.value)}
                      onBlur={() => handleFieldBlur('fullName')}
                      className={`w-full pl-10 pr-3 py-3 bg-white/10 border ${
                        touchedFields.fullName && fieldErrors.fullName 
                          ? 'border-red-400' 
                          : 'border-white/20'
                      } rounded-xl text-white placeholder-white/50 focus:ring-2 focus:ring-purple-500 focus:border-transparent backdrop-blur-sm transition-all`}
                      placeholder="John Doe"
                      required={!isLogin}
                    />
                  </div>
                  {touchedFields.fullName && fieldErrors.fullName && (
                    <motion.p
                      initial={{ opacity: 0, y: -10 }}
                      animate={{ opacity: 1, y: 0 }}
                      className="text-xs text-red-400 mt-1"
                    >
                      {fieldErrors.fullName}
                    </motion.p>
                  )}
                </motion.div>
              )}
            </AnimatePresence>

            <div>
              <label className="block text-sm font-medium text-white/90 mb-2">
                Email Address
              </label>
              <div className="relative">
                <Mail className="absolute left-3 top-3.5 h-5 w-5 text-white/50" />
                <input
                  type="email"
                  value={formData.email}
                  onChange={(e) => handleFieldChange('email', e.target.value)}
                  onBlur={() => handleFieldBlur('email')}
                  className={`w-full pl-10 pr-3 py-3 bg-white/10 border ${
                    touchedFields.email && fieldErrors.email 
                      ? 'border-red-400' 
                      : 'border-white/20'
                  } rounded-xl text-white placeholder-white/50 focus:ring-2 focus:ring-purple-500 focus:border-transparent backdrop-blur-sm transition-all`}
                  placeholder="you@example.com"
                  required
                />
                {touchedFields.email && !fieldErrors.email && formData.email && (
                  <Check className="absolute right-3 top-3.5 h-5 w-5 text-green-400" />
                )}
              </div>
              {touchedFields.email && fieldErrors.email && (
                <motion.p
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="text-xs text-red-400 mt-1"
                >
                  {fieldErrors.email}
                </motion.p>
              )}
            </div>

            <div>
              <div className="flex justify-between items-center mb-2">
                <label className="block text-sm font-medium text-white/90">
                  Password
                </label>
                {isLogin && (
                  <a
                    href="/forgot-password"
                    className="text-sm text-purple-400 hover:text-purple-300 transition-colors"
                  >
                    Forgot password?
                  </a>
                )}
              </div>
              <div className="relative">
                <Lock className="absolute left-3 top-3.5 h-5 w-5 text-white/50" />
                <input
                  type={showPassword ? 'text' : 'password'}
                  value={formData.password}
                  onChange={(e) => handleFieldChange('password', e.target.value)}
                  onBlur={() => handleFieldBlur('password')}
                  className={`w-full pl-10 pr-12 py-3 bg-white/10 border ${
                    touchedFields.password && fieldErrors.password 
                      ? 'border-red-400' 
                      : 'border-white/20'
                  } rounded-xl text-white placeholder-white/50 focus:ring-2 focus:ring-purple-500 focus:border-transparent backdrop-blur-sm transition-all`}
                  placeholder="••••••••"
                  required
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-3.5 text-white/50 hover:text-white/80 transition-colors"
                >
                  {showPassword ? <EyeOff className="h-5 w-5" /> : <Eye className="h-5 w-5" />}
                </button>
              </div>
              {touchedFields.password && fieldErrors.password && (
                <motion.p
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="text-xs text-red-400 mt-1"
                >
                  {fieldErrors.password}
                </motion.p>
              )}
              {!isLogin && formData.password && (
                <PasswordStrength password={formData.password} />
              )}
            </div>

            {error && (
              <motion.div
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                className="flex items-center gap-2 text-sm text-red-400 bg-red-400/10 p-3 rounded-lg"
              >
                <AlertCircle className="h-4 w-4 flex-shrink-0" />
                {error}
              </motion.div>
            )}

            {/* Terms and Privacy Policy Checkbox for Signup */}
            {!isLogin && (
              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                className="flex items-start space-x-3"
              >
                <input
                  type="checkbox"
                  id="acceptTermsPro"
                  checked={acceptedTerms}
                  onChange={(e) => setAcceptedTerms(e.target.checked)}
                  className="mt-1 h-4 w-4 text-purple-600 focus:ring-purple-500 border-gray-300 rounded bg-white/20 backdrop-blur"
                />
                <label htmlFor="acceptTermsPro" className="text-sm text-white/80">
                  I agree to the{' '}
                  <a
                    href="/terms"
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-white hover:text-purple-200 underline font-medium"
                  >
                    Terms of Service
                  </a>{' '}
                  and{' '}
                  <a
                    href="/privacy"
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-white hover:text-purple-200 underline font-medium"
                  >
                    Privacy Policy
                  </a>
                </label>
              </motion.div>
            )}

            <motion.button
              type="submit"
              disabled={isLoading || (!isLogin && !acceptedTerms)}
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              className="w-full bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 text-white font-semibold py-3 px-4 rounded-xl transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed shadow-lg"
            >
              {isLoading ? (
                <Loader2 className="h-5 w-5 animate-spin mx-auto" />
              ) : (
                isLogin ? 'Sign In' : 'Create Account'
              )}
            </motion.button>
          </form>

          {/* Social Login */}
          <div className="mt-8">
            <div className="relative">
              <div className="absolute inset-0 flex items-center">
                <div className="w-full border-t border-white/20"></div>
              </div>
              <div className="relative flex justify-center text-sm">
                <span className="px-4 bg-gray-900/50 text-white/70 backdrop-blur-sm rounded-full">
                  Or continue with
                </span>
              </div>
            </div>

            <div className="mt-6 grid grid-cols-2 gap-3">
              <motion.button
                type="button"
                whileHover={{ y: -2 }}
                whileTap={{ scale: 0.95 }}
                onClick={() => handleOAuth('google')}
                className="w-full bg-white/10 hover:bg-white/20 border border-white/20 backdrop-blur-sm p-3 rounded-xl transition-all duration-200"
              >
                <svg className="w-5 h-5 mx-auto" viewBox="0 0 24 24">
                  <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
                  <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
                  <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/>
                  <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/>
                </svg>
              </motion.button>

              <motion.button
                type="button"
                whileHover={{ y: -2 }}
                whileTap={{ scale: 0.95 }}
                onClick={handleAppleSignIn}
                className="w-full bg-white/10 hover:bg-white/20 border border-white/20 backdrop-blur-sm p-3 rounded-xl transition-all duration-200"
              >
                <svg className="w-5 h-5 mx-auto" fill="white" viewBox="0 0 24 24">
                  <path d="M17.05 20.28c-.98.95-2.05.8-3.08.35-1.09-.46-2.09-.48-3.24 0-1.44.62-2.2.44-3.06-.35C2.79 15.25 3.51 7.59 9.05 7.31c1.35.07 2.29.74 3.08.8 1.18-.24 2.31-.93 3.57-.84 1.51.12 2.65.72 3.4 1.8-3.12 1.87-2.38 5.98.48 7.13-.57 1.5-1.31 2.99-2.54 4.09l.01-.01zM12.03 7.25c-.15-2.23 1.66-4.07 3.74-4.25.29 2.58-2.34 4.5-3.74 4.25z"/>
                </svg>
              </motion.button>
            </div>
          </div>

          {/* Switch between login/register */}
          <p className="mt-8 text-center text-sm text-white/70">
            {isLogin ? "Don't have an account? " : "Already have an account? "}
            <motion.button
              type="button"
              onClick={() => {
                setIsLogin(!isLogin)
                setError('')
                setFieldErrors({})
                setTouchedFields({})
              }}
              whileHover={{ scale: 1.05 }}
              className="font-semibold text-purple-400 hover:text-purple-300 transition-colors"
            >
              {isLogin ? 'Sign up' : 'Sign in'}
            </motion.button>
          </p>
        </Card>

        {/* Benefits */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.3 }}
          className="mt-8 text-center space-y-2"
        >
          <div className="flex items-center justify-center gap-2 text-white/70">
            <Check className="h-4 w-4 text-green-400" />
            <span className="text-sm">Free tier with watermarked extractions</span>
          </div>
          <div className="flex items-center justify-center gap-2 text-white/70">
            <Check className="h-4 w-4 text-green-400" />
            <span className="text-sm">{freePoints} premium credits on signup</span>
          </div>
          <div className="flex items-center justify-center gap-2 text-white/70">
            <Check className="h-4 w-4 text-green-400" />
            <span className="text-sm">No credit card required</span>
          </div>
        </motion.div>
      </motion.div>
    </div>
  )
}