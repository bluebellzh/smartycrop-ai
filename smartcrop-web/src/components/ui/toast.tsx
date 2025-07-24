'use client'

import { useEffect, useState } from 'react'
import { Toast, toast as toastManager } from '@/lib/toast'

export function ToastContainer() {
  const [toasts, setToasts] = useState<Toast[]>([])

  useEffect(() => {
    const unsubscribe = toastManager.subscribe(setToasts)
    return unsubscribe
  }, [])

  if (toasts.length === 0) return null

  return (
    <div className="fixed bottom-6 right-6 z-50 space-y-3 pointer-events-none">
      {toasts.map((toast) => (
        <div
          key={toast.id}
          className={`
            pointer-events-auto
            min-w-[350px] max-w-[500px] 
            rounded-xl shadow-2xl backdrop-blur-sm
            transform transition-all duration-300 ease-out
            animate-in border
            ${getToastStyles(toast.type)}
          `}
        >
          <div className="flex items-center gap-3 p-4">
            <div className={`
              flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center
              ${getIconStyles(toast.type)}
            `}>
              <span className="text-lg font-semibold">{getToastIcon(toast.type)}</span>
            </div>
            <div className="flex-1 pr-2">
              <p className="text-sm font-medium leading-relaxed">{toast.message}</p>
            </div>
            <button
              onClick={() => toastManager.dismiss(toast.id)}
              className="flex-shrink-0 w-8 h-8 rounded-lg flex items-center justify-center
                       hover:bg-white/10 transition-colors"
              aria-label="Dismiss"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
        </div>
      ))}
    </div>
  )
}

function getToastStyles(type: Toast['type']) {
  switch (type) {
    case 'success':
      return 'bg-gradient-to-r from-green-500 to-green-600 text-white border-green-400/20'
    case 'error':
      return 'bg-gradient-to-r from-red-500 to-red-600 text-white border-red-400/20'
    case 'warning':
      return 'bg-gradient-to-r from-yellow-500 to-yellow-600 text-white border-yellow-400/20'
    case 'info':
      return 'bg-gradient-to-r from-blue-500 to-blue-600 text-white border-blue-400/20'
    default:
      return 'bg-gradient-to-r from-gray-600 to-gray-700 text-white border-gray-500/20'
  }
}

function getIconStyles(type: Toast['type']) {
  switch (type) {
    case 'success':
      return 'bg-white/20 text-white'
    case 'error':
      return 'bg-white/20 text-white'
    case 'warning':
      return 'bg-white/20 text-white'
    case 'info':
      return 'bg-white/20 text-white'
    default:
      return 'bg-white/20 text-white'
  }
}

function getToastIcon(type: Toast['type']) {
  switch (type) {
    case 'success':
      return '✓'
    case 'error':
      return '✗'
    case 'warning':
      return '⚠'
    case 'info':
      return 'ℹ'
    default:
      return '•'
  }
}