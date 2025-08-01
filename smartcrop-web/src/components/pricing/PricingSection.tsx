'use client'

import { motion } from "framer-motion"
import { PointsPackagesCard } from "@/components/shared/pricing/PointsPackagesCard"
import { SubscriptionPlansCard } from "@/components/shared/pricing/SubscriptionPlansCard"
import { useAuth } from "@/contexts/AuthContext"

export function PricingSection() {
  const { user, refreshUser } = useAuth()

  return (
    <section className="py-16 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="text-center mb-12"
      >
        <h1 className="text-4xl sm:text-5xl font-bold text-gray-900 mb-4">
          Choose Your Plan
        </h1>
        <p className="text-xl text-gray-600">
          Get unlimited access with SmartyCrop subscription
        </p>
      </motion.div>

      <div className="grid md:grid-cols-2 gap-8 max-w-6xl mx-auto">
        {/* Points System */}
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.5, delay: 0.1 }}
        >
          <PointsPackagesCard 
            user={user}
            onPurchaseComplete={refreshUser}
            showBalance={false}
            compact={false}
          />
        </motion.div>

        {/* Subscription Plans */}
        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.5, delay: 0.2 }}
        >
          <SubscriptionPlansCard 
            user={user}
            onSubscribeComplete={refreshUser}
            showCurrentPlan={false}
            compact={false}
          />
        </motion.div>
      </div>
    </section>
  )
}