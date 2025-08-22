'use client'

import Link from 'next/link'
import { Button } from "@/components/ui/button"
import { motion } from "framer-motion"
import { Menu, X, Sparkles } from "lucide-react"
import { useState } from "react"
import { UserMenu } from "@/components/shared/UserMenu"
import { SmartyCropLogo } from "@/components/shared/SmartyCropLogo"
import { useAuth } from "@/contexts/AuthContext"

const navigationItems = [
  { name: 'Extract', href: '/extract' },
  { name: 'Art Styles', href: '/templates', isPremium: true, badge: 'NEW' },
  { name: 'Pricing', href: '/pricing' },
]

export function Navigation() {
  const [isOpen, setIsOpen] = useState(false)
  const { user } = useAuth()

  return (
    <nav className="fixed top-0 left-0 right-0 z-50 bg-white/80 backdrop-blur-md border-b border-gray-200/20">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Left side - Logo only */}
          <motion.a
            href="/"
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.5 }}
            className="flex items-center gap-2 hover:opacity-80 transition-opacity"
          >
            <SmartyCropLogo size={20} />
            <span className="text-xl font-bold text-gray-900">SmartyCrop</span>
          </motion.a>

          {/* Right side - Navigation and UserMenu */}
          <div className="flex items-center gap-8">
            {/* Desktop Navigation */}
            <motion.div
              initial={{ opacity: 0, y: -10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: 0.1 }}
              className="hidden md:flex items-center space-x-8"
            >
              {navigationItems.map((item, index) => (
                <motion.a
                  key={item.name}
                  href={item.href}
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.3, delay: 0.2 + index * 0.1 }}
                  className={`
                    ${item.isPremium && user 
                      ? 'relative inline-flex items-center gap-1.5 px-3 py-1.5 -mx-3 -my-1.5 rounded-lg bg-gradient-to-r from-purple-50 to-pink-50 hover:from-purple-100 hover:to-pink-100 text-purple-700 font-semibold transition-all duration-300 shadow-sm hover:shadow-md' 
                      : item.isPremium
                      ? 'inline-flex items-center gap-1.5 text-purple-600 hover:text-purple-700 font-medium transition-colors duration-200 relative group'
                      : item.highlight
                      ? 'inline-flex items-center gap-1.5 px-3 py-1.5 -mx-3 -my-1.5 rounded-lg bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 text-white font-semibold transition-all duration-300 shadow-md hover:shadow-lg'
                      : 'text-gray-700 hover:text-indigo-600 font-medium transition-colors duration-200 relative group'
                    }
                  `}
                >
                  {item.isPremium && (
                    <motion.div
                      animate={{ 
                        rotate: [0, 15, -15, 0],
                        scale: [1, 1.1, 1]
                      }}
                      transition={{ 
                        duration: 2,
                        repeat: Infinity,
                        repeatDelay: 3
                      }}
                    >
                      <Sparkles className="w-4 h-4 text-purple-600" />
                    </motion.div>
                  )}
                  {item.name}
                  {item.badge && (
                    <span className="ml-1.5 px-1.5 py-0.5 text-xs font-bold text-white bg-gradient-to-r from-purple-600 to-pink-600 rounded-full animate-pulse">
                      {item.badge}
                    </span>
                  )}
                  {!item.isPremium && !item.highlight && (
                    <span className="absolute -bottom-1 left-0 w-0 h-0.5 bg-gradient-to-r from-indigo-600 to-purple-600 group-hover:w-full transition-all duration-300"></span>
                  )}
                </motion.a>
              ))}
            </motion.div>

            {/* UserMenu */}
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.5, delay: 0.2 }}
              className="hidden md:block"
            >
              <UserMenu />
            </motion.div>
          </div>

          {/* Mobile menu button */}
          <div className="md:hidden">
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setIsOpen(!isOpen)}
              className="text-gray-700"
            >
              {isOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
            </Button>
          </div>
        </div>
      </div>

      {/* Mobile Navigation */}
      <motion.div
        initial={{ opacity: 0, height: 0 }}
        animate={{ 
          opacity: isOpen ? 1 : 0, 
          height: isOpen ? 'auto' : 0 
        }}
        transition={{ duration: 0.3 }}
        className="md:hidden bg-white border-t border-gray-200 overflow-hidden"
      >
        <div className="px-4 py-4 space-y-3">
          {navigationItems.map((item, index) => (
            <motion.a
              key={item.name}
              href={item.href}
              initial={{ opacity: 0, x: -20 }}
              animate={{ 
                opacity: isOpen ? 1 : 0, 
                x: isOpen ? 0 : -20 
              }}
              transition={{ duration: 0.3, delay: index * 0.1 }}
              className={`
                flex items-center gap-2 py-2 transition-colors duration-200
                ${item.isPremium && user 
                  ? 'text-purple-700 font-semibold hover:text-purple-800' 
                  : item.isPremium
                  ? 'text-purple-600 hover:text-purple-700 font-medium'
                  : item.highlight
                  ? 'text-indigo-600 font-semibold hover:text-indigo-700'
                  : 'text-gray-700 hover:text-indigo-600 font-medium'
                }
              `}
              onClick={() => setIsOpen(false)}
            >
              {item.isPremium && (
                <Sparkles className="w-4 h-4 text-purple-600" />
              )}
              {item.name}
              {item.badge && (
                <span className="ml-auto px-1.5 py-0.5 text-xs font-bold text-white bg-gradient-to-r from-purple-600 to-pink-600 rounded-full">
                  {item.badge}
                </span>
              )}
            </motion.a>
          ))}
          <div className="pt-4 border-t border-gray-200 space-y-3">
            <Button 
              variant="ghost" 
              className="w-full justify-start text-gray-700 hover:text-indigo-600"
              onClick={() => window.location.href = '/login'}
            >
              Sign In
            </Button>
            <Button 
              asChild
              className="w-full bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 text-white"
            >
              <Link href="/extract">Start Free</Link>
            </Button>
          </div>
        </div>
      </motion.div>
    </nav>
  )
}