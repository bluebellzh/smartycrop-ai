# Backend Integration Plan - Dashboard to API

## 🔍 Current Backend Status

### ✅ **Already Available**
- **User Management**: Complete user profiles, authentication, points balance
- **Points System**: Purchase endpoints, transaction history, balance tracking
- **Subscription System**: Plan creation, subscription tracking
- **Usage Analytics**: Basic usage stats (extractions, points used)
- **Payment Flow**: Mock payment intents and completion

### 🚧 **Mock Implementation (Ready to Replace)**
- **Payment Processing**: Mock Stripe integration
- **Subscription Management**: Missing cancel/resume endpoints
- **Advanced Analytics**: Limited usage statistics

## 📋 **Detailed Integration Plan**

### **Phase 1: Replace Mock Functions with Real API Calls**

#### **1.1 Points Purchase Integration**
**Current State**: Mock confirmation dialogs
**Target**: Real payment processing

```typescript
// File: /src/components/dashboard/PointsBalance.tsx
// Lines: ~60-80

// REPLACE THIS:
const handlePurchase = async (points: number, price: number) => {
  const confirmed = confirm(`Purchase ${points} points...`)
  if (confirmed) {
    alert('Payment functionality will be integrated...')
  }
}

// WITH THIS:
const handlePurchase = async (points: number, price: number) => {
  try {
    // 1. Create payment intent
    const response = await apiClient.request('/users/me/purchase-points', {
      method: 'POST',
      body: JSON.stringify({ points_amount: points, payment_method: 'stripe' })
    })
    
    // 2. Complete payment (or integrate real Stripe flow)
    const completeResponse = await apiClient.request(`/users/me/complete-payment/${response.payment_intent_id}`, {
      method: 'POST'
    })
    
    // 3. Refresh user data
    await refreshUser()
    toast.success(`Successfully purchased ${points} points!`)
  } catch (error) {
    toast.error(`Purchase failed: ${error.message}`)
  }
}
```

#### **1.2 Transaction History Integration**
**Current State**: Mock transaction data
**Target**: Real transaction history from API

```typescript
// File: /src/components/dashboard/TransactionHistory.tsx
// Lines: ~18-45

// REPLACE mock data WITH:
const [transactions, setTransactions] = useState<Transaction[]>([])
const [loading, setLoading] = useState(true)

useEffect(() => {
  const fetchTransactions = async () => {
    try {
      const response = await apiClient.request('/users/me/points')
      setTransactions(response.transactions)
    } catch (error) {
      console.error('Failed to fetch transactions:', error)
    } finally {
      setLoading(false)
    }
  }
  fetchTransactions()
}, [])
```

#### **1.3 Usage Statistics Integration**
**Current State**: Mock usage data
**Target**: Real analytics from backend

```typescript
// File: /src/components/dashboard/UsageStats.tsx
// Lines: ~12-22

// REPLACE mock stats WITH:
const [stats, setStats] = useState(null)
const [loading, setLoading] = useState(true)

useEffect(() => {
  const fetchUsageStats = async () => {
    try {
      const response = await apiClient.request('/users/me/usage')
      setStats(response)
    } catch (error) {
      console.error('Failed to fetch usage stats:', error)
    } finally {
      setLoading(false)
    }
  }
  fetchUsageStats()
}, [])
```

### **Phase 2: Extend APIClient for New Endpoints**

#### **2.1 Add Missing Methods to APIClient**
**File**: `/src/lib/api.ts`

```typescript
// Add these methods to APIClient class:

// Points and Payments
async purchasePoints(pointsAmount: number, paymentMethod = 'stripe') {
  return this.request('/users/me/purchase-points', {
    method: 'POST',
    body: JSON.stringify({ points_amount: pointsAmount, payment_method: paymentMethod })
  })
}

async completePayment(paymentIntentId: string) {
  return this.request(`/users/me/complete-payment/${paymentIntentId}`, {
    method: 'POST'
  })
}

async getPointsHistory() {
  return this.request('/users/me/points')
}

async getPaymentHistory() {
  return this.request('/users/me/payments')
}

// Subscription Management
async subscribe(planId: string, paymentMethod = 'stripe') {
  return this.request('/users/me/subscribe', {
    method: 'POST',
    body: JSON.stringify({ plan_id: planId, payment_method: paymentMethod })
  })
}

async getSubscription() {
  return this.request('/users/me/subscription')
}

// Usage Analytics
async getUsageStats(startDate?: string, endDate?: string) {
  const params = new URLSearchParams()
  if (startDate) params.append('start_date', startDate)
  if (endDate) params.append('end_date', endDate)
  
  return this.request(`/users/me/usage?${params}`)
}

// Profile Management
async updateProfile(data: { full_name?: string }) {
  return this.request('/users/me', {
    method: 'PATCH',
    body: JSON.stringify(data)
  })
}
```

#### **2.2 Add TypeScript Interfaces**
```typescript
// Add to api.ts for type safety:

interface PointsTransaction {
  id: string
  type: 'purchase' | 'usage' | 'bonus' | 'subscription' | 'refund'
  amount: number
  balance_after: number
  description: string
  created_at: string
  payment_amount?: number
  currency?: string
}

interface UsageStats {
  total_extractions: number
  points_used: number
  extractions_this_month: number
  points_used_this_month: number
  watermarked_extractions: number
  daily_usage?: Array<{
    date: string
    extractions: number
    points_used: number
  }>
}

interface Payment {
  id: string
  type: 'points' | 'subscription'
  amount: string
  currency: string
  status: 'pending' | 'completed' | 'failed' | 'refunded'
  product_type: string
  created_at: string
  completed_at?: string
}

interface Subscription {
  id: string
  plan_id: string
  status: 'active' | 'cancelled' | 'expired' | 'past_due'
  points_per_period: number
  points_remaining: number
  current_period_start: string
  current_period_end: string
  cancelled_at?: string
}
```

### **Phase 3: Profile Management Integration**

#### **3.1 Account Settings Real Updates**
**File**: `/src/components/dashboard/AccountSettings.tsx`

```typescript
// Replace mock save function:
const handleSave = async () => {
  setIsLoading(true)
  try {
    await apiClient.updateProfile(formData)
    toast.success('Profile updated successfully!')
    setIsEditing(false)
    onUpdate()
  } catch (error: any) {
    toast.error(`Failed to update profile: ${error.message}`)
  } finally {
    setIsLoading(false)
  }
}
```

### **Phase 4: Subscription Management Integration**

#### **4.1 Real Subscription Handling**
**File**: `/src/components/dashboard/SubscriptionManagement.tsx`

```typescript
// Replace mock subscription functions:
const handleSubscribe = async (planId: string) => {
  setSubscribing(prev => ({ ...prev, [planId]: true }))
  
  try {
    const paymentIntent = await apiClient.subscribe(planId)
    
    // For now, auto-complete (later integrate real Stripe)
    await apiClient.completePayment(paymentIntent.payment_intent_id)
    
    toast.success('Successfully subscribed!')
    onUpdate()
  } catch (error: any) {
    toast.error(`Subscription failed: ${error.message}`)
  } finally {
    setSubscribing(prev => ({ ...prev, [planId]: false }))
  }
}

// Load actual subscription data:
useEffect(() => {
  const fetchSubscription = async () => {
    try {
      const subscription = await apiClient.getSubscription()
      setCurrentSubscription(subscription)
    } catch (error) {
      // No subscription found - that's ok
    }
  }
  fetchSubscription()
}, [])
```

### **Phase 5: Error Handling & Loading States**

#### **5.1 Enhanced Error Handling**
- Add retry mechanisms for failed requests
- Better error messages based on HTTP status codes
- Offline state detection and handling

#### **5.2 Loading State Management**
- Replace skeleton loaders with real loading states
- Add loading indicators for async operations
- Optimistic updates for better UX

## 🚀 **Implementation Steps**

### **Step 1: Update APIClient (1-2 hours)**
1. Add new methods to `/src/lib/api.ts`
2. Add TypeScript interfaces
3. Test API endpoints with current backend

### **Step 2: Replace Mock Functions (2-3 hours)**
1. Update PointsBalance component
2. Update TransactionHistory component  
3. Update UsageStats component
4. Update AccountSettings component

### **Step 3: Subscription Integration (1-2 hours)**
1. Update SubscriptionManagement component
2. Add real subscription data loading
3. Test subscription flow

### **Step 4: Testing & Polish (1-2 hours)**
1. Test all API integrations
2. Add proper error handling
3. Verify loading states
4. Test edge cases

## 📊 **Expected API Calls per Component**

### **Dashboard Load**:
```
GET /api/v1/users/me              # User profile with points
GET /api/v1/users/me/points       # Transaction history (if on transactions tab)
GET /api/v1/users/me/subscription # Subscription status
GET /api/v1/users/me/usage        # Usage stats (if on usage tab)
```

### **Points Purchase**:
```
POST /api/v1/users/me/purchase-points  # Create payment intent
POST /api/v1/users/me/complete-payment # Complete purchase
GET  /api/v1/users/me                  # Refresh user data
```

### **Profile Update**:
```
PATCH /api/v1/users/me  # Update profile
GET   /api/v1/users/me  # Refresh user data
```

## 🎯 **Success Criteria**

✅ **Points purchase works with real backend**  
✅ **Transaction history shows real data**  
✅ **Usage statistics display real metrics**  
✅ **Profile updates persist to database**  
✅ **Subscription management functional**  
✅ **Error handling graceful and informative**  
✅ **Loading states smooth and responsive**

## 🔧 **Estimated Timeline**

- **Phase 1-2**: 3-4 hours (API client + core integrations)
- **Phase 3-4**: 2-3 hours (profile + subscription)  
- **Phase 5**: 1-2 hours (polish + testing)

**Total**: 6-9 hours for complete integration

This plan maintains the existing beautiful UI while connecting to real backend functionality, providing a seamless transition from mock to production-ready dashboard.