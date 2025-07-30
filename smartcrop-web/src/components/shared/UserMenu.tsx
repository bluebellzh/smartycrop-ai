'use client'

import { useRouter } from 'next/navigation'
import Image from 'next/image'
import { Button } from '@/components/ui/button'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu'
import { User, CreditCard, LogOut, Settings, Sparkles, Shield, BarChart3 } from 'lucide-react'
import { useAuth } from '@/contexts/AuthContext'

export function UserMenu() {
  const router = useRouter()
  const { user, logout } = useAuth()

  if (!user) {
    return (
      <Button
        onClick={() => router.push('/login')}
        className="bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 text-white"
      >
        Sign In
      </Button>
    )
  }

  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button 
          variant="ghost" 
          className="h-auto p-3 rounded-2xl bg-white/80 backdrop-blur-sm border border-gray-200/60 shadow-lg hover:shadow-xl hover:bg-white/90 transition-all duration-300 group"
        >
          <div className="flex items-center gap-3">
            <div className="relative">
              {user.avatar_url ? (
                <div className="relative h-10 w-10">
                  <Image
                    src={user.avatar_url}
                    alt={user.full_name || user.email}
                    fill
                    className="rounded-full object-cover shadow-lg"
                    onError={(e) => {
                      // Hide the image and show the fallback
                      const imgElement = e.target as HTMLImageElement;
                      imgElement.style.display = 'none';
                      const fallback = imgElement.parentElement?.nextElementSibling;
                      if (fallback) {
                        fallback.classList.remove('hidden');
                      }
                    }}
                  />
                </div>
              ) : null}
              <div className={`${user.avatar_url ? 'hidden' : ''} h-10 w-10 rounded-full bg-gradient-to-r from-indigo-500 via-purple-500 to-pink-500 flex items-center justify-center text-white text-sm font-semibold shadow-lg`}>
                {user.full_name?.[0] || user.email[0].toUpperCase()}
              </div>
              <div className="absolute -bottom-0.5 -right-0.5 h-3 w-3 bg-green-400 rounded-full border-2 border-white shadow-sm"></div>
            </div>
            <div className="text-left min-w-0">
              <div className="text-sm font-semibold text-gray-900 truncate max-w-32">
                {user.full_name || user.email}
              </div>
              <div className="flex items-center gap-1.5 text-xs text-gray-600">
                <div className="flex items-center gap-1 bg-gradient-to-r from-indigo-50 to-purple-50 px-2 py-0.5 rounded-full">
                  <Sparkles className="h-3 w-3 text-indigo-500" />
                  <span className="font-medium text-indigo-700">{user.points_balance}</span>
                  <span className="text-indigo-600">points</span>
                </div>
              </div>
            </div>
            <div className="ml-1 opacity-60 group-hover:opacity-100 transition-opacity">
              <svg className="h-4 w-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
              </svg>
            </div>
          </div>
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end" className="w-64 p-2 bg-white/95 backdrop-blur-md border border-gray-200/60 shadow-2xl rounded-2xl">
        <div className="px-3 py-2 mb-2">
          <div className="flex items-center gap-3">
            {user.avatar_url ? (
              <div className="relative h-8 w-8">
                <Image
                  src={user.avatar_url}
                  alt={user.full_name || user.email}
                  fill
                  className="rounded-full object-cover"
                  onError={(e) => {
                    const imgElement = e.target as HTMLImageElement;
                    imgElement.style.display = 'none';
                    const fallback = imgElement.parentElement?.nextElementSibling;
                    if (fallback) {
                      fallback.classList.remove('hidden');
                    }
                  }}
                />
              </div>
            ) : null}
            <div className={`${user.avatar_url ? 'hidden' : ''} h-8 w-8 rounded-full bg-gradient-to-r from-indigo-500 via-purple-500 to-pink-500 flex items-center justify-center text-white text-xs font-semibold`}>
              {user.full_name?.[0] || user.email[0].toUpperCase()}
            </div>
            <div className="min-w-0 flex-1">
              <div className="text-sm font-semibold text-gray-900 truncate">
                {user.full_name || user.email}
              </div>
              <div className="text-xs text-gray-500 truncate">
                {user.email}
              </div>
            </div>
          </div>
        </div>
        
        <div className="h-px bg-gradient-to-r from-transparent via-gray-200 to-transparent mb-2"></div>
        
        <DropdownMenuItem onClick={() => router.push('/dashboard')} className="rounded-xl mb-1 hover:bg-indigo-50 focus:bg-indigo-50 transition-colors">
          <div className="flex items-center gap-3 w-full py-1">
            <div className="h-8 w-8 rounded-lg bg-indigo-100 flex items-center justify-center">
              <User className="h-4 w-4 text-indigo-600" />
            </div>
            <span className="font-medium">Dashboard</span>
          </div>
        </DropdownMenuItem>
        
        <DropdownMenuItem onClick={() => router.push('/dashboard/points')} className="rounded-xl mb-1 hover:bg-purple-50 focus:bg-purple-50 transition-colors">
          <div className="flex items-center gap-3 w-full py-1">
            <div className="h-8 w-8 rounded-lg bg-purple-100 flex items-center justify-center">
              <CreditCard className="h-4 w-4 text-purple-600" />
            </div>
            <div className="flex-1">
              <span className="font-medium">Buy Points</span>
            </div>
            <div className="bg-gradient-to-r from-indigo-500 to-purple-500 text-white text-xs px-2 py-1 rounded-full font-semibold">
              {user.points_balance}
            </div>
          </div>
        </DropdownMenuItem>
        
        <DropdownMenuItem onClick={() => router.push('/analytics')} className="rounded-xl mb-1 hover:bg-green-50 focus:bg-green-50 transition-colors">
          <div className="flex items-center gap-3 w-full py-1">
            <div className="h-8 w-8 rounded-lg bg-green-100 flex items-center justify-center">
              <BarChart3 className="h-4 w-4 text-green-600" />
            </div>
            <span className="font-medium">Analytics</span>
          </div>
        </DropdownMenuItem>
        
        <DropdownMenuItem onClick={() => router.push('/settings')} className="rounded-xl mb-1 hover:bg-gray-50 focus:bg-gray-50 transition-colors">
          <div className="flex items-center gap-3 w-full py-1">
            <div className="h-8 w-8 rounded-lg bg-gray-100 flex items-center justify-center">
              <Settings className="h-4 w-4 text-gray-600" />
            </div>
            <span className="font-medium">Settings</span>
          </div>
        </DropdownMenuItem>
        
        {user.role === 'admin' && (
          <DropdownMenuItem onClick={() => router.push('/admin')} className="rounded-xl mb-2 hover:bg-red-50 focus:bg-red-50 transition-colors">
            <div className="flex items-center gap-3 w-full py-1">
              <div className="h-8 w-8 rounded-lg bg-red-100 flex items-center justify-center">
                <Shield className="h-4 w-4 text-red-600" />
              </div>
              <span className="font-medium text-red-600">Admin Panel</span>
            </div>
          </DropdownMenuItem>
        )}
        
        <div className="h-px bg-gradient-to-r from-transparent via-gray-200 to-transparent mb-2"></div>
        
        <DropdownMenuItem onClick={logout} className="rounded-xl hover:bg-red-50 focus:bg-red-50 transition-colors">
          <div className="flex items-center gap-3 w-full py-1">
            <div className="h-8 w-8 rounded-lg bg-red-100 flex items-center justify-center">
              <LogOut className="h-4 w-4 text-red-600" />
            </div>
            <span className="font-medium text-red-600">Sign Out</span>
          </div>
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  )
}