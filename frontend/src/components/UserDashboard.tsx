import { useState, useEffect } from 'react';
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/Tabs';
import { Badge } from '@/components/ui/Badge';
import { Progress } from '@/components/ui/Progress';
import {
  CreditCard,
  User,
  Package,
  LogOut,
} from 'lucide-react';
import { useAuth } from '@/hooks/useAuth';
import { api } from '@/lib/api';
import { formatDate, formatCurrency } from '@/lib/utils';
import toast from 'react-hot-toast';

interface UserDashboardProps {
  onBack?: () => void;
}

interface UserProfile {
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
  subscription?: Subscription;
  usage_stats?: UsageStats;
}

interface Subscription {
  id: string;
  plan_id: string;
  status: string;
  points_per_period: number;
  points_remaining: number;
  current_period_start: string;
  current_period_end: string;
  cancelled_at?: string;
}

interface UsageStats {
  total_extractions: number;
  points_used: number;
  extractions_this_month: number;
  points_used_this_month: number;
  watermarked_extractions: number;
}

interface PointsTransaction {
  id: string;
  type: string;
  amount: number;
  balance_after: number;
  description?: string;
  created_at: string;
}

interface Payment {
  id: string;
  type: string;
  amount: string;
  currency: string;
  status: string;
  product_type: string;
  created_at: string;
  completed_at?: string;
}


export function UserDashboard({ onBack }: UserDashboardProps) {
  const { logout } = useAuth();
  const [profile, setProfile] = useState<UserProfile | null>(null);
  const [pointsTransactions, setPointsTransactions] = useState<PointsTransaction[]>([]);
  const [payments, setPayments] = useState<Payment[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
    fetchUserData();
  }, []);

  // Force re-render when profile changes
  useEffect(() => {
    if (profile) {
      console.log('Profile updated, new balance:', profile.points_balance);
    }
  }, [profile?.points_balance]);

  const fetchUserData = async (isRefresh = false) => {
    try {
      if (isRefresh) {
        setRefreshing(true);
      } else {
        setLoading(true);
      }
      // Add cache-busting headers to ensure fresh data
      const timestamp = new Date().getTime();
      const [profileRes, pointsRes, paymentsRes] = await Promise.all([
        api.get('/api/v1/users/me', { 
          headers: { 'Cache-Control': 'no-cache' },
          params: { _t: timestamp }
        }),
        api.get('/api/v1/users/me/points', {
          headers: { 'Cache-Control': 'no-cache' },
          params: { _t: timestamp }
        }),
        api.get('/api/v1/users/me/payments', {
          headers: { 'Cache-Control': 'no-cache' },
          params: { _t: timestamp }
        }),
      ]);

      console.log('Fetched user profile:', profileRes.data);
      console.log('Previous balance:', profile?.points_balance);
      console.log('New balance:', profileRes.data.points_balance);
      
      // Update all state at once
      const newProfile = profileRes.data;
      setProfile(newProfile);
      setPointsTransactions(pointsRes.data.transactions);
      setPayments(paymentsRes.data.payments);
      
      // Force a re-render by incrementing refresh key
      if (isRefresh) {
        setRefreshKey(prev => prev + 1);
      }
      
      // Force a re-render by updating the state
      return profileRes.data;
    } catch (error) {
      toast.error('Failed to load user data');
      throw error;
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };


  const handleLogout = async () => {
    await logout();
    window.location.href = '/';
  };

  const handleBuyPoints = async (pointsAmount: number) => {
    try {
      const response = await api.post('/api/v1/users/me/purchase-points', {
        points_amount: pointsAmount
      });
      
      const paymentIntent = response.data;
      
      // For demo purposes, immediately complete the payment
      // In production, this would redirect to Stripe or show a payment form
      if (confirm(`Purchase ${pointsAmount} points for $${(pointsAmount * 0.10).toFixed(2)}?`)) {
        const completeResponse = await api.post(`/api/v1/users/me/complete-payment/${paymentIntent.payment_intent_id}`);
        
        if (completeResponse.status === 200) {
          // The payment is complete, fetch the updated data immediately
          console.log('Payment completed, fetching updated user data...');
          
          try {
            // Fetch fresh data from the server
            const profileRes = await api.get('/api/v1/users/me', { 
              headers: { 'Cache-Control': 'no-cache' },
              params: { _t: new Date().getTime() }
            });
            
            const newBalance = profileRes.data.points_balance;
            console.log('Fetched new balance directly:', newBalance);
            
            // Update the profile state with the new data
            setProfile(profileRes.data);
            
            // Show success messages
            toast.success(`Successfully purchased ${pointsAmount} points!`);
            toast.success(`Your new balance is ${newBalance} points`);
            
            // Also refresh other data
            fetchUserData(true);
          } catch (error) {
            console.error('Failed to fetch updated balance:', error);
            toast.error('Payment successful but failed to update display. Please refresh the page.');
          }
        }
      }
    } catch (error: any) {
      toast.error(`Failed to purchase points: ${error.response?.data?.detail || error.message}`);
    }
  };

  const handleSubscribe = async (planId: string) => {
    try {
      const response = await api.post('/api/v1/users/me/subscribe', {
        plan_id: planId
      });
      
      const paymentIntent = response.data;
      const planDetails = planId === 'monthly_40' 
        ? { name: 'Monthly Plan', price: 9.99, points: 40 }
        : { name: 'Annual Plan', price: 99.99, points: 400 };
      
      // For demo purposes, immediately complete the payment
      // In production, this would redirect to Stripe or show a payment form
      if (confirm(`Subscribe to ${planDetails.name} for $${planDetails.price}? You'll get ${planDetails.points} points.`)) {
        const completeResponse = await api.post(`/api/v1/users/me/complete-payment/${paymentIntent.payment_intent_id}`);
        
        if (completeResponse.status === 200) {
          // The subscription is complete, fetch the updated data immediately
          console.log('Subscription completed, fetching updated user data...');
          
          try {
            // Fetch fresh data from the server
            const profileRes = await api.get('/api/v1/users/me', { 
              headers: { 'Cache-Control': 'no-cache' },
              params: { _t: new Date().getTime() }
            });
            
            // Update the profile state with the new data
            setProfile(profileRes.data);
            
            // Show success message
            toast.success(`Successfully subscribed to ${planDetails.name}!`);
            
            // Also refresh other data
            fetchUserData(true);
          } catch (error) {
            console.error('Failed to fetch updated data:', error);
            toast.error('Subscription successful but failed to update display. Please refresh the page.');
          }
        }
      }
    } catch (error: any) {
      toast.error(`Failed to subscribe: ${error.response?.data?.detail || error.message}`);
    }
  };

  if (loading || !profile) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
      </div>
    );
  }

  const pointsPercentage = profile.subscription
    ? (profile.subscription.points_remaining / profile.subscription.points_per_period) * 100
    : 0;

  return (
    <div className="container mx-auto p-6 max-w-6xl">
      <div className="flex justify-between items-center mb-6">
        <div className="flex items-center gap-4">
          {onBack && (
            <Button variant="outline" onClick={onBack}>
              ← Back
            </Button>
          )}
          <h1 className="text-3xl font-bold">User Dashboard</h1>
        </div>
        <Button variant="outline" onClick={handleLogout}>
          <LogOut className="mr-2 h-4 w-4" />
          Logout
        </Button>
      </div>

      {/* User Info Card */}
      <Card className="mb-6">
        <CardHeader>
          <div className="flex items-center space-x-4">
            {profile.avatar_url ? (
              <img
                src={profile.avatar_url}
                alt={profile.full_name || profile.email}
                className="h-16 w-16 rounded-full"
              />
            ) : (
              <div className="h-16 w-16 rounded-full bg-primary/10 flex items-center justify-center">
                <User className="h-8 w-8 text-primary" />
              </div>
            )}
            <div>
              <CardTitle>{profile.full_name || profile.email}</CardTitle>
              <CardDescription>
                {profile.email} • Member since {formatDate(profile.created_at)}
              </CardDescription>
              <div className="flex gap-2 mt-2">
                <Badge variant="secondary">{profile.auth_provider}</Badge>
                {profile.email_verified && (
                  <Badge variant="success">Verified</Badge>
                )}
              </div>
            </div>
          </div>
        </CardHeader>
      </Card>

      {/* Points and Subscription Card */}
      <div className="grid gap-6 md:grid-cols-2 mb-6">
        <Card key={`points-card-${refreshKey}`}>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Points Balance</CardTitle>
            <CreditCard className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-2">
              <div className="text-2xl font-bold">
                {profile.points_balance}
              </div>
              {refreshing && (
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-primary"></div>
              )}
            </div>
            <p className="text-xs text-muted-foreground">
              {profile.usage_stats?.points_used_this_month || 0} used this month
            </p>
            <div className="mt-4 space-y-2">
              <Button 
                className="w-full" 
                size="sm"
                onClick={() => handleBuyPoints(10)}
                disabled={refreshing}
              >
                Buy 10 Points ($1.00)
              </Button>
              <Button 
                className="w-full" 
                size="sm"
                variant="outline"
                onClick={() => handleBuyPoints(50)}
                disabled={refreshing}
              >
                Buy 50 Points ($5.00)
              </Button>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Subscription</CardTitle>
            <Package className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            {profile.subscription ? (
              <>
                <div className="text-2xl font-bold">
                  {profile.subscription.points_remaining} / {profile.subscription.points_per_period}
                </div>
                <Progress value={pointsPercentage} className="mt-2" />
                <p className="text-xs text-muted-foreground mt-2">
                  Renews {formatDate(profile.subscription.current_period_end)}
                </p>
              </>
            ) : (
              <>
                <p className="text-sm text-muted-foreground">No active subscription</p>
                <div className="mt-4 space-y-2">
                  <Button 
                    className="w-full" 
                    size="sm"
                    onClick={() => handleSubscribe('monthly_40')}
                  >
                    Monthly - 40 Points ($9.99)
                  </Button>
                  <Button 
                    className="w-full" 
                    size="sm"
                    variant="outline"
                    onClick={() => handleSubscribe('annual_400')}
                  >
                    Annual - 400 Points ($99.99)
                  </Button>
                </div>
              </>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Tabs for different sections */}
      <Tabs defaultValue="usage" className="space-y-4">
        <TabsList className="grid w-full grid-cols-3">
          <TabsTrigger value="usage">Usage</TabsTrigger>
          <TabsTrigger value="transactions">Transactions</TabsTrigger>
          <TabsTrigger value="settings">Settings</TabsTrigger>
        </TabsList>

        {/* Usage Tab */}
        <TabsContent value="usage" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Usage Statistics</CardTitle>
              <CardDescription>Your extraction activity</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
                <div className="space-y-2">
                  <p className="text-sm font-medium">Total Extractions</p>
                  <p className="text-2xl font-bold">
                    {profile.usage_stats?.total_extractions || 0}
                  </p>
                </div>
                <div className="space-y-2">
                  <p className="text-sm font-medium">This Month</p>
                  <p className="text-2xl font-bold">
                    {profile.usage_stats?.extractions_this_month || 0}
                  </p>
                </div>
                <div className="space-y-2">
                  <p className="text-sm font-medium">Points Used</p>
                  <p className="text-2xl font-bold">
                    {profile.usage_stats?.points_used || 0}
                  </p>
                </div>
                <div className="space-y-2">
                  <p className="text-sm font-medium">Watermarked</p>
                  <p className="text-2xl font-bold">
                    {profile.usage_stats?.watermarked_extractions || 0}
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Transactions Tab */}
        <TabsContent value="transactions" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Points History</CardTitle>
              <CardDescription>Recent points transactions</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {pointsTransactions.map((transaction) => (
                  <div
                    key={transaction.id}
                    className="flex items-center justify-between py-2 border-b last:border-0"
                  >
                    <div>
                      <p className="font-medium">{transaction.description || transaction.type}</p>
                      <p className="text-sm text-muted-foreground">
                        {formatDate(transaction.created_at)}
                      </p>
                    </div>
                    <div className="text-right">
                      <p
                        className={`font-bold ${
                          transaction.amount > 0 ? 'text-green-600' : 'text-red-600'
                        }`}
                      >
                        {transaction.amount > 0 ? '+' : ''}{transaction.amount}
                      </p>
                      <p className="text-sm text-muted-foreground">
                        Balance: {transaction.balance_after}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Payment History</CardTitle>
              <CardDescription>Your payment transactions</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {payments.map((payment) => (
                  <div
                    key={payment.id}
                    className="flex items-center justify-between py-2 border-b last:border-0"
                  >
                    <div>
                      <p className="font-medium">{payment.product_type}</p>
                      <p className="text-sm text-muted-foreground">
                        {formatDate(payment.created_at)}
                      </p>
                    </div>
                    <div className="text-right">
                      <p className="font-bold">
                        {formatCurrency(parseFloat(payment.amount), payment.currency)}
                      </p>
                      <Badge
                        variant={payment.status === 'completed' ? 'success' : 'secondary'}
                      >
                        {payment.status}
                      </Badge>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>


        {/* Settings Tab */}
        <TabsContent value="settings" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Account Settings</CardTitle>
              <CardDescription>Manage your account preferences</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div>
                  <label className="text-sm font-medium">Full Name</label>
                  <input
                    type="text"
                    value={profile.full_name || ''}
                    className="w-full mt-1 px-3 py-2 border rounded-md"
                    placeholder="Enter your full name"
                  />
                </div>
                <div>
                  <label className="text-sm font-medium">Email</label>
                  <input
                    type="email"
                    value={profile.email}
                    className="w-full mt-1 px-3 py-2 border rounded-md bg-gray-50"
                    disabled
                  />
                  <p className="text-xs text-muted-foreground mt-1">
                    Email cannot be changed
                  </p>
                </div>
                <Button>Save Changes</Button>
              </div>
            </CardContent>
          </Card>

          <Card className="border-red-200">
            <CardHeader>
              <CardTitle className="text-red-600">Danger Zone</CardTitle>
              <CardDescription>Irreversible actions</CardDescription>
            </CardHeader>
            <CardContent>
              <Button variant="destructive">Delete Account</Button>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}