'use client'

import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Switch } from '@/components/ui/switch'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { apiClient } from '@/lib/api'
import { 
  Settings,
  Shield,
  Database,
  Globe,
  Mail,
  Bell,
  Lock,
  Key,
  Server,
  HardDrive,
  Cpu,
  Save,
  RefreshCw,
  AlertCircle,
  Check,
  FileText,
  Users,
  Activity
} from 'lucide-react'

interface SystemSettings {
  general: {
    siteName: string
    siteDescription: string
    adminEmail: string
    supportEmail: string
    maintenanceMode: boolean
  }
  security: {
    enforceStrongPasswords: boolean
    sessionTimeout: number
    maxLoginAttempts: number
    requireEmailVerification: boolean
    enable2FA: boolean
  }
  processing: {
    maxConcurrentJobs: number
    jobTimeout: number
    maxFileSize: number
    allowedFormats: string[]
    enableAIProcessing: boolean
  }
  storage: {
    storageBackend: 'local' | 's3' | 'gcs'
    maxStoragePerUser: number
    autoCleanupDays: number
    compressionEnabled: boolean
  }
  email: {
    smtpHost: string
    smtpPort: number
    smtpUser: string
    smtpSecure: boolean
    fromAddress: string
    fromName: string
  }
  api: {
    rateLimit: number
    apiKeysEnabled: boolean
    corsEnabled: boolean
    allowedOrigins: string[]
  }
  monitoring: {
    enableLogging: boolean
    logLevel: 'debug' | 'info' | 'warning' | 'error'
    enableMetrics: boolean
    errorReporting: boolean
  }
}

export function AdminSettings() {
  const [settings, setSettings] = useState<SystemSettings>({
    general: {
      siteName: 'SmartyCrop',
      siteDescription: 'Professional AI-powered image processing service',
      adminEmail: 'admin@smartycrop.com',
      supportEmail: 'support@smartycrop.com',
      maintenanceMode: false
    },
    security: {
      enforceStrongPasswords: true,
      sessionTimeout: 24, // hours
      maxLoginAttempts: 5,
      requireEmailVerification: true,
      enable2FA: false
    },
    processing: {
      maxConcurrentJobs: 10,
      jobTimeout: 300, // seconds
      maxFileSize: 50, // MB
      allowedFormats: ['PNG', 'JPG', 'JPEG', 'WEBP', 'SVG'],
      enableAIProcessing: true
    },
    storage: {
      storageBackend: 'local',
      maxStoragePerUser: 1024, // MB
      autoCleanupDays: 30,
      compressionEnabled: true
    },
    email: {
      smtpHost: 'smtp.gmail.com',
      smtpPort: 587,
      smtpUser: '',
      smtpSecure: true,
      fromAddress: 'noreply@smartycrop.com',
      fromName: 'SmartyCrop'
    },
    api: {
      rateLimit: 100, // requests per minute
      apiKeysEnabled: true,
      corsEnabled: true,
      allowedOrigins: ['http://localhost:3000', 'https://smartycrop.com']
    },
    monitoring: {
      enableLogging: true,
      logLevel: 'info',
      enableMetrics: true,
      errorReporting: true
    }
  })

  const [loading, setLoading] = useState(false)
  const [saving, setSaving] = useState(false)
  const [testingEmail, setTestingEmail] = useState(false)
  const [message, setMessage] = useState<{ type: 'success' | 'error' | 'info', text: string } | null>(null)
  const [activeTab, setActiveTab] = useState('general')
  
  // Load settings on mount
  useEffect(() => {
    loadSettings()
  }, [])
  
  const loadSettings = async () => {
    try {
      setLoading(true)
      // TODO: When backend endpoints are ready, fetch real settings
      // const response = await apiClient.admin.getSettings()
      // setSettings(response)
      
      // For now, we're using default values
      setMessage({ type: 'info', text: 'Settings API endpoints are being implemented. Using default values.' })
      setTimeout(() => setMessage(null), 5000)
    } catch (error) {
      console.error('Failed to load settings:', error)
      setMessage({ type: 'error', text: 'Failed to load settings' })
    } finally {
      setLoading(false)
    }
  }

  const handleSave = async () => {
    try {
      setSaving(true)
      setMessage(null)
      
      // Transform component format to backend format
      const backendSettings = {
        general: {
          site_name: settings.general.siteName,
          site_description: settings.general.siteDescription,
          admin_email: settings.general.adminEmail,
          support_email: settings.general.supportEmail,
          maintenance_mode: settings.general.maintenanceMode
        },
        security: {
          enforce_strong_passwords: settings.security.enforceStrongPasswords,
          session_timeout: settings.security.sessionTimeout,
          max_login_attempts: settings.security.maxLoginAttempts,
          require_email_verification: settings.security.requireEmailVerification,
          enable_2fa: settings.security.enable2FA
        },
        processing: {
          max_concurrent_jobs: settings.processing.maxConcurrentJobs,
          job_timeout: settings.processing.jobTimeout,
          max_file_size: settings.processing.maxFileSize,
          allowed_formats: settings.processing.allowedFormats,
          enable_ai_processing: settings.processing.enableAIProcessing
        },
        storage: {
          storage_backend: settings.storage.storageBackend,
          max_storage_per_user: settings.storage.maxStoragePerUser,
          auto_cleanup_days: settings.storage.autoCleanupDays,
          compression_enabled: settings.storage.compressionEnabled
        },
        email: {
          smtp_host: settings.email.smtpHost,
          smtp_port: settings.email.smtpPort,
          smtp_user: settings.email.smtpUser,
          smtp_secure: settings.email.smtpSecure,
          from_address: settings.email.fromAddress,
          from_name: settings.email.fromName
        },
        api: {
          rate_limit: settings.api.rateLimit,
          api_keys_enabled: settings.api.apiKeysEnabled,
          cors_enabled: settings.api.corsEnabled,
          allowed_origins: settings.api.allowedOrigins
        },
        monitoring: {
          enable_logging: settings.monitoring.enableLogging,
          log_level: settings.monitoring.logLevel,
          enable_metrics: settings.monitoring.enableMetrics,
          error_reporting: settings.monitoring.errorReporting
        }
      }
      
      await apiClient.admin.updateSettings(backendSettings)
      
      setMessage({ type: 'success', text: 'Settings saved successfully!' })
      setTimeout(() => setMessage(null), 3000)
    } catch (error) {
      console.error('Failed to save settings:', error)
      setMessage({ type: 'error', text: 'Failed to save settings' })
    } finally {
      setSaving(false)
    }
  }

  const handleTestEmail = async () => {
    try {
      setTestingEmail(true)
      setMessage(null)
      
      const response = await apiClient.admin.testEmail(settings.general.adminEmail)
      
      if (response.success) {
        setMessage({ type: 'success', text: response.message })
        setTimeout(() => setMessage(null), 5000)
      } else {
        setMessage({ type: 'error', text: response.message || 'Failed to send test email' })
      }
    } catch (error) {
      console.error('Failed to send test email:', error)
      setMessage({ type: 'error', text: 'Failed to send test email' })
    } finally {
      setTestingEmail(false)
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-2xl font-bold">System Settings</h2>
          <p className="text-gray-600">Configure system-wide settings and preferences</p>
        </div>
        <Button
          onClick={handleSave}
          disabled={saving}
          size="sm"
        >
          {saving ? (
            <>
              <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
              Saving...
            </>
          ) : (
            <>
              <Save className="h-4 w-4 mr-2" />
              Save All Changes
            </>
          )}
        </Button>
      </div>

      {/* Message */}
      {message && (
        <div className={`p-4 rounded-lg flex items-center gap-2 ${
          message.type === 'success' ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'
        }`}>
          {message.type === 'success' ? <Check className="w-4 h-4" /> : <AlertCircle className="w-4 h-4" />}
          {message.text}
        </div>
      )}

      {/* Settings Tabs */}
      <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-4">
        <TabsList className="grid w-full grid-cols-7">
          <TabsTrigger value="general">General</TabsTrigger>
          <TabsTrigger value="security">Security</TabsTrigger>
          <TabsTrigger value="processing">Processing</TabsTrigger>
          <TabsTrigger value="storage">Storage</TabsTrigger>
          <TabsTrigger value="email">Email</TabsTrigger>
          <TabsTrigger value="api">API</TabsTrigger>
          <TabsTrigger value="monitoring">Monitoring</TabsTrigger>
        </TabsList>

        {/* General Tab */}
        <TabsContent value="general" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>General Settings</CardTitle>
              <CardDescription>Basic system configuration</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid gap-4 md:grid-cols-2">
                <div className="space-y-2">
                  <Label htmlFor="siteName">Site Name</Label>
                  <Input
                    id="siteName"
                    value={settings.general.siteName}
                    onChange={(e) => setSettings(prev => ({
                      ...prev,
                      general: { ...prev.general, siteName: e.target.value }
                    }))}
                  />
                </div>
                
                <div className="space-y-2">
                  <Label htmlFor="adminEmail">Admin Email</Label>
                  <Input
                    id="adminEmail"
                    type="email"
                    value={settings.general.adminEmail}
                    onChange={(e) => setSettings(prev => ({
                      ...prev,
                      general: { ...prev.general, adminEmail: e.target.value }
                    }))}
                  />
                </div>
              </div>

              <div className="space-y-2">
                <Label htmlFor="siteDescription">Site Description</Label>
                <Input
                  id="siteDescription"
                  value={settings.general.siteDescription}
                  onChange={(e) => setSettings(prev => ({
                    ...prev,
                    general: { ...prev.general, siteDescription: e.target.value }
                  }))}
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="supportEmail">Support Email</Label>
                <Input
                  id="supportEmail"
                  type="email"
                  value={settings.general.supportEmail}
                  onChange={(e) => setSettings(prev => ({
                    ...prev,
                    general: { ...prev.general, supportEmail: e.target.value }
                  }))}
                />
              </div>

              <div className="flex items-center justify-between">
                <div className="space-y-0.5">
                  <Label>Maintenance Mode</Label>
                  <p className="text-sm text-muted-foreground">
                    Temporarily disable access for non-admin users
                  </p>
                </div>
                <Switch
                  checked={settings.general.maintenanceMode}
                  onCheckedChange={(checked) => setSettings(prev => ({
                    ...prev,
                    general: { ...prev.general, maintenanceMode: checked }
                  }))}
                />
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Security Tab */}
        <TabsContent value="security" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Security Settings</CardTitle>
              <CardDescription>Configure authentication and security features</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center justify-between">
                <div className="space-y-0.5">
                  <Label>Enforce Strong Passwords</Label>
                  <p className="text-sm text-muted-foreground">
                    Require minimum 8 characters, mixed case, numbers
                  </p>
                </div>
                <Switch
                  checked={settings.security.enforceStrongPasswords}
                  onCheckedChange={(checked) => setSettings(prev => ({
                    ...prev,
                    security: { ...prev.security, enforceStrongPasswords: checked }
                  }))}
                />
              </div>

              <div className="flex items-center justify-between">
                <div className="space-y-0.5">
                  <Label>Require Email Verification</Label>
                  <p className="text-sm text-muted-foreground">
                    Users must verify email before accessing features
                  </p>
                </div>
                <Switch
                  checked={settings.security.requireEmailVerification}
                  onCheckedChange={(checked) => setSettings(prev => ({
                    ...prev,
                    security: { ...prev.security, requireEmailVerification: checked }
                  }))}
                />
              </div>

              <div className="flex items-center justify-between">
                <div className="space-y-0.5">
                  <Label>Enable Two-Factor Authentication</Label>
                  <p className="text-sm text-muted-foreground">
                    Allow users to enable 2FA for extra security
                  </p>
                </div>
                <Switch
                  checked={settings.security.enable2FA}
                  onCheckedChange={(checked) => setSettings(prev => ({
                    ...prev,
                    security: { ...prev.security, enable2FA: checked }
                  }))}
                />
              </div>

              <div className="grid gap-4 md:grid-cols-2">
                <div className="space-y-2">
                  <Label htmlFor="sessionTimeout">Session Timeout (hours)</Label>
                  <Input
                    id="sessionTimeout"
                    type="number"
                    value={settings.security.sessionTimeout}
                    onChange={(e) => setSettings(prev => ({
                      ...prev,
                      security: { ...prev.security, sessionTimeout: parseInt(e.target.value) || 24 }
                    }))}
                  />
                </div>
                
                <div className="space-y-2">
                  <Label htmlFor="maxLoginAttempts">Max Login Attempts</Label>
                  <Input
                    id="maxLoginAttempts"
                    type="number"
                    value={settings.security.maxLoginAttempts}
                    onChange={(e) => setSettings(prev => ({
                      ...prev,
                      security: { ...prev.security, maxLoginAttempts: parseInt(e.target.value) || 5 }
                    }))}
                  />
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Processing Tab */}
        <TabsContent value="processing" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Processing Settings</CardTitle>
              <CardDescription>Configure extraction and processing parameters</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid gap-4 md:grid-cols-2">
                <div className="space-y-2">
                  <Label htmlFor="maxConcurrentJobs">Max Concurrent Jobs</Label>
                  <Input
                    id="maxConcurrentJobs"
                    type="number"
                    value={settings.processing.maxConcurrentJobs}
                    onChange={(e) => setSettings(prev => ({
                      ...prev,
                      processing: { ...prev.processing, maxConcurrentJobs: parseInt(e.target.value) || 10 }
                    }))}
                  />
                </div>
                
                <div className="space-y-2">
                  <Label htmlFor="jobTimeout">Job Timeout (seconds)</Label>
                  <Input
                    id="jobTimeout"
                    type="number"
                    value={settings.processing.jobTimeout}
                    onChange={(e) => setSettings(prev => ({
                      ...prev,
                      processing: { ...prev.processing, jobTimeout: parseInt(e.target.value) || 300 }
                    }))}
                  />
                </div>
              </div>

              <div className="space-y-2">
                <Label htmlFor="maxFileSize">Max File Size (MB)</Label>
                <Input
                  id="maxFileSize"
                  type="number"
                  value={settings.processing.maxFileSize}
                  onChange={(e) => setSettings(prev => ({
                    ...prev,
                    processing: { ...prev.processing, maxFileSize: parseInt(e.target.value) || 50 }
                  }))}
                />
              </div>

              <div className="space-y-2">
                <Label>Allowed Formats</Label>
                <div className="flex flex-wrap gap-2">
                  {['PNG', 'JPG', 'JPEG', 'WEBP', 'SVG', 'GIF', 'BMP'].map(format => (
                    <Button
                      key={format}
                      variant={settings.processing.allowedFormats.includes(format) ? 'default' : 'outline'}
                      size="sm"
                      onClick={() => {
                        setSettings(prev => ({
                          ...prev,
                          processing: {
                            ...prev.processing,
                            allowedFormats: prev.processing.allowedFormats.includes(format)
                              ? prev.processing.allowedFormats.filter(f => f !== format)
                              : [...prev.processing.allowedFormats, format]
                          }
                        }))
                      }}
                    >
                      {format}
                    </Button>
                  ))}
                </div>
              </div>

              <div className="flex items-center justify-between">
                <div className="space-y-0.5">
                  <Label>Enable AI Processing</Label>
                  <p className="text-sm text-muted-foreground">
                    Use AI models for advanced extraction features
                  </p>
                </div>
                <Switch
                  checked={settings.processing.enableAIProcessing}
                  onCheckedChange={(checked) => setSettings(prev => ({
                    ...prev,
                    processing: { ...prev.processing, enableAIProcessing: checked }
                  }))}
                />
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Storage Tab */}
        <TabsContent value="storage" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Storage Settings</CardTitle>
              <CardDescription>Configure file storage and cleanup</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <Label>Storage Backend</Label>
                <div className="grid grid-cols-3 gap-2">
                  {(['local', 's3', 'gcs'] as const).map((backend) => (
                    <Button
                      key={backend}
                      variant={settings.storage.storageBackend === backend ? 'default' : 'outline'}
                      size="sm"
                      onClick={() => setSettings(prev => ({
                        ...prev,
                        storage: { ...prev.storage, storageBackend: backend }
                      }))}
                    >
                      {backend === 'local' && 'Local Storage'}
                      {backend === 's3' && 'Amazon S3'}
                      {backend === 'gcs' && 'Google Cloud'}
                    </Button>
                  ))}
                </div>
              </div>

              <div className="grid gap-4 md:grid-cols-2">
                <div className="space-y-2">
                  <Label htmlFor="maxStoragePerUser">Max Storage per User (MB)</Label>
                  <Input
                    id="maxStoragePerUser"
                    type="number"
                    value={settings.storage.maxStoragePerUser}
                    onChange={(e) => setSettings(prev => ({
                      ...prev,
                      storage: { ...prev.storage, maxStoragePerUser: parseInt(e.target.value) || 1024 }
                    }))}
                  />
                </div>
                
                <div className="space-y-2">
                  <Label htmlFor="autoCleanupDays">Auto Cleanup (days)</Label>
                  <Input
                    id="autoCleanupDays"
                    type="number"
                    value={settings.storage.autoCleanupDays}
                    onChange={(e) => setSettings(prev => ({
                      ...prev,
                      storage: { ...prev.storage, autoCleanupDays: parseInt(e.target.value) || 30 }
                    }))}
                  />
                </div>
              </div>

              <div className="flex items-center justify-between">
                <div className="space-y-0.5">
                  <Label>Enable Compression</Label>
                  <p className="text-sm text-muted-foreground">
                    Compress stored files to save space
                  </p>
                </div>
                <Switch
                  checked={settings.storage.compressionEnabled}
                  onCheckedChange={(checked) => setSettings(prev => ({
                    ...prev,
                    storage: { ...prev.storage, compressionEnabled: checked }
                  }))}
                />
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Email Tab */}
        <TabsContent value="email" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Email Settings</CardTitle>
              <CardDescription>Configure email delivery settings</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid gap-4 md:grid-cols-2">
                <div className="space-y-2">
                  <Label htmlFor="smtpHost">SMTP Host</Label>
                  <Input
                    id="smtpHost"
                    value={settings.email.smtpHost}
                    onChange={(e) => setSettings(prev => ({
                      ...prev,
                      email: { ...prev.email, smtpHost: e.target.value }
                    }))}
                  />
                </div>
                
                <div className="space-y-2">
                  <Label htmlFor="smtpPort">SMTP Port</Label>
                  <Input
                    id="smtpPort"
                    type="number"
                    value={settings.email.smtpPort}
                    onChange={(e) => setSettings(prev => ({
                      ...prev,
                      email: { ...prev.email, smtpPort: parseInt(e.target.value) || 587 }
                    }))}
                  />
                </div>
              </div>

              <div className="space-y-2">
                <Label htmlFor="smtpUser">SMTP Username</Label>
                <Input
                  id="smtpUser"
                  value={settings.email.smtpUser}
                  onChange={(e) => setSettings(prev => ({
                    ...prev,
                    email: { ...prev.email, smtpUser: e.target.value }
                  }))}
                />
              </div>

              <div className="grid gap-4 md:grid-cols-2">
                <div className="space-y-2">
                  <Label htmlFor="fromAddress">From Address</Label>
                  <Input
                    id="fromAddress"
                    type="email"
                    value={settings.email.fromAddress}
                    onChange={(e) => setSettings(prev => ({
                      ...prev,
                      email: { ...prev.email, fromAddress: e.target.value }
                    }))}
                  />
                </div>
                
                <div className="space-y-2">
                  <Label htmlFor="fromName">From Name</Label>
                  <Input
                    id="fromName"
                    value={settings.email.fromName}
                    onChange={(e) => setSettings(prev => ({
                      ...prev,
                      email: { ...prev.email, fromName: e.target.value }
                    }))}
                  />
                </div>
              </div>

              <div className="flex items-center justify-between">
                <div className="space-y-0.5">
                  <Label>Use Secure Connection (TLS)</Label>
                  <p className="text-sm text-muted-foreground">
                    Enable TLS/SSL encryption for email delivery
                  </p>
                </div>
                <Switch
                  checked={settings.email.smtpSecure}
                  onCheckedChange={(checked) => setSettings(prev => ({
                    ...prev,
                    email: { ...prev.email, smtpSecure: checked }
                  }))}
                />
              </div>

              <div className="pt-4 border-t">
                <Button 
                  variant="outline" 
                  onClick={handleTestEmail}
                  disabled={testingEmail}
                >
                  {testingEmail ? (
                    <>
                      <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
                      Sending...
                    </>
                  ) : (
                    <>
                      <Mail className="h-4 w-4 mr-2" />
                      Send Test Email
                    </>
                  )}
                </Button>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* API Tab */}
        <TabsContent value="api" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>API Settings</CardTitle>
              <CardDescription>Configure API access and rate limiting</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="rateLimit">Rate Limit (requests/minute)</Label>
                <Input
                  id="rateLimit"
                  type="number"
                  value={settings.api.rateLimit}
                  onChange={(e) => setSettings(prev => ({
                    ...prev,
                    api: { ...prev.api, rateLimit: parseInt(e.target.value) || 100 }
                  }))}
                />
              </div>

              <div className="flex items-center justify-between">
                <div className="space-y-0.5">
                  <Label>Enable API Keys</Label>
                  <p className="text-sm text-muted-foreground">
                    Allow users to generate and use API keys
                  </p>
                </div>
                <Switch
                  checked={settings.api.apiKeysEnabled}
                  onCheckedChange={(checked) => setSettings(prev => ({
                    ...prev,
                    api: { ...prev.api, apiKeysEnabled: checked }
                  }))}
                />
              </div>

              <div className="flex items-center justify-between">
                <div className="space-y-0.5">
                  <Label>Enable CORS</Label>
                  <p className="text-sm text-muted-foreground">
                    Allow cross-origin requests from specified domains
                  </p>
                </div>
                <Switch
                  checked={settings.api.corsEnabled}
                  onCheckedChange={(checked) => setSettings(prev => ({
                    ...prev,
                    api: { ...prev.api, corsEnabled: checked }
                  }))}
                />
              </div>

              {settings.api.corsEnabled && (
                <div className="space-y-2">
                  <Label>Allowed Origins</Label>
                  <div className="space-y-2">
                    {settings.api.allowedOrigins.map((origin, index) => (
                      <div key={index} className="flex gap-2">
                        <Input
                          value={origin}
                          onChange={(e) => {
                            const newOrigins = [...settings.api.allowedOrigins]
                            newOrigins[index] = e.target.value
                            setSettings(prev => ({
                              ...prev,
                              api: { ...prev.api, allowedOrigins: newOrigins }
                            }))
                          }}
                        />
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => {
                            setSettings(prev => ({
                              ...prev,
                              api: { 
                                ...prev.api, 
                                allowedOrigins: prev.api.allowedOrigins.filter((_, i) => i !== index)
                              }
                            }))
                          }}
                        >
                          Remove
                        </Button>
                      </div>
                    ))}
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => {
                        setSettings(prev => ({
                          ...prev,
                          api: { 
                            ...prev.api, 
                            allowedOrigins: [...prev.api.allowedOrigins, '']
                          }
                        }))
                      }}
                    >
                      Add Origin
                    </Button>
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        {/* Monitoring Tab */}
        <TabsContent value="monitoring" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Monitoring Settings</CardTitle>
              <CardDescription>Configure logging and monitoring features</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center justify-between">
                <div className="space-y-0.5">
                  <Label>Enable Logging</Label>
                  <p className="text-sm text-muted-foreground">
                    Log system events and user activities
                  </p>
                </div>
                <Switch
                  checked={settings.monitoring.enableLogging}
                  onCheckedChange={(checked) => setSettings(prev => ({
                    ...prev,
                    monitoring: { ...prev.monitoring, enableLogging: checked }
                  }))}
                />
              </div>

              {settings.monitoring.enableLogging && (
                <div className="space-y-2">
                  <Label>Log Level</Label>
                  <div className="grid grid-cols-4 gap-2">
                    {(['debug', 'info', 'warning', 'error'] as const).map((level) => (
                      <Button
                        key={level}
                        variant={settings.monitoring.logLevel === level ? 'default' : 'outline'}
                        size="sm"
                        onClick={() => setSettings(prev => ({
                          ...prev,
                          monitoring: { ...prev.monitoring, logLevel: level }
                        }))}
                      >
                        {level.charAt(0).toUpperCase() + level.slice(1)}
                      </Button>
                    ))}
                  </div>
                </div>
              )}

              <div className="flex items-center justify-between">
                <div className="space-y-0.5">
                  <Label>Enable Metrics</Label>
                  <p className="text-sm text-muted-foreground">
                    Collect performance and usage metrics
                  </p>
                </div>
                <Switch
                  checked={settings.monitoring.enableMetrics}
                  onCheckedChange={(checked) => setSettings(prev => ({
                    ...prev,
                    monitoring: { ...prev.monitoring, enableMetrics: checked }
                  }))}
                />
              </div>

              <div className="flex items-center justify-between">
                <div className="space-y-0.5">
                  <Label>Error Reporting</Label>
                  <p className="text-sm text-muted-foreground">
                    Automatically report errors to monitoring service
                  </p>
                </div>
                <Switch
                  checked={settings.monitoring.errorReporting}
                  onCheckedChange={(checked) => setSettings(prev => ({
                    ...prev,
                    monitoring: { ...prev.monitoring, errorReporting: checked }
                  }))}
                />
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>System Information</CardTitle>
              <CardDescription>Current system status and information</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                <div className="flex justify-between items-center">
                  <span className="text-sm font-medium flex items-center gap-2">
                    <Server className="h-4 w-4" />
                    API Version
                  </span>
                  <span className="text-sm text-muted-foreground">v2.0.0</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-sm font-medium flex items-center gap-2">
                    <Database className="h-4 w-4" />
                    Database
                  </span>
                  <span className="text-sm text-muted-foreground">PostgreSQL 15</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-sm font-medium flex items-center gap-2">
                    <HardDrive className="h-4 w-4" />
                    Storage Used
                  </span>
                  <span className="text-sm text-muted-foreground">123.4 GB / 500 GB</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-sm font-medium flex items-center gap-2">
                    <Cpu className="h-4 w-4" />
                    CPU Usage
                  </span>
                  <span className="text-sm text-muted-foreground">23%</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-sm font-medium flex items-center gap-2">
                    <Activity className="h-4 w-4" />
                    System Status
                  </span>
                  <span className="text-sm text-green-600 font-medium">Healthy</span>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  )
}