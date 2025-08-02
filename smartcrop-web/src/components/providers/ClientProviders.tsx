'use client'

import { AuthProvider } from "@/contexts/AuthContext"
import { ToastContainer } from "@/components/ui/toast"
import { CookieConsentBanner } from "@/components/shared/CookieConsentBanner"

export function ClientProviders({ children }: { children: React.ReactNode }) {
  return (
    <AuthProvider>
      {children}
      <ToastContainer />
      <CookieConsentBanner />
    </AuthProvider>
  )
}