'use client'

import { AuthProvider } from "@/contexts/AuthContext"
import { ToastContainer } from "@/components/ui/toast"

export function ClientProviders({ children }: { children: React.ReactNode }) {
  return (
    <AuthProvider>
      {children}
      <ToastContainer />
    </AuthProvider>
  )
}