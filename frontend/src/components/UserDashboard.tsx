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
  Plus,
  Trash2,
  Copy,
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

interface ApiKey {
  id: string;
  name: string;
  created_at: string;
  last_used_at?: string;
  rate_limit: number;
  is_active: boolean;
  permissions: string[];
}

export function UserDashboard({ onBack }: UserDashboardProps) {
  const { logout } = useAuth();
  const [profile, setProfile] = useState<UserProfile | null>(null);
  const [pointsTransactions, setPointsTransactions] = useState<PointsTransaction[]>([]);
  const [payments, setPayments] = useState<Payment[]>([]);
  const [apiKeys, setApiKeys] = useState<ApiKey[]>([]);
  const [loading, setLoading] = useState(true);
  const [newApiKeyName, setNewApiKeyName] = useState('');
  const [showNewApiKey, setShowNewApiKey] = useState<string | null>(null);

  useEffect(() => {
    fetchUserData();
  }, []);

  const fetchUserData = async () => {
    try {
      setLoading(true);
      const [profileRes, pointsRes, paymentsRes, apiKeysRes] = await Promise.all([
        api.get('/api/v1/users/me'),
        api.get('/api/v1/users/me/points'),
        api.get('/api/v1/users/me/payments'),
        api.get('/api/v1/users/me/api-keys'),
      ]);

      setProfile(profileRes.data);
      setPointsTransactions(pointsRes.data.transactions);
      setPayments(paymentsRes.data.payments);
      setApiKeys(apiKeysRes.data);
    } catch (error) {
      toast.error('Failed to load user data');
    } finally {
      setLoading(false);
    }
  };

  const createApiKey = async () => {
    if (!newApiKeyName.trim()) {
      toast.error('Please enter a name for the API key');
      return;
    }

    try {
      const response = await api.post('/api/v1/users/me/api-keys', {
        name: newApiKeyName,
        permissions: ['extract'],
      });

      setShowNewApiKey(response.data.api_key);
      setApiKeys([...apiKeys, response.data.key_info]);
      setNewApiKeyName('');

      toast.success('API key created successfully. Make sure to copy it now!');
    } catch (error) {
      toast.error('Failed to create API key');
    }
  };

  const deleteApiKey = async (keyId: string) => {
    try {
      await api.delete(`/api/v1/users/me/api-keys/${keyId}`);
      setApiKeys(apiKeys.filter((key) => key.id !== keyId));
      toast.success('API key deleted successfully');
    } catch (error) {
      toast.error('Failed to delete API key');
    }
  };

  const copyApiKey = (key: string) => {
    navigator.clipboard.writeText(key);
    toast.success('API key copied to clipboard');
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
          toast.success(`Successfully purchased ${pointsAmount} points!`);
          console.log('Payment completed, refreshing user data...');
          // Refresh user data to show updated balance
          await fetchUserData();
          console.log('User data refreshed');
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
          toast.success(`Successfully subscribed to ${planDetails.name}!`);
          // Refresh user data to show subscription
          fetchUserData();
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
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Points Balance</CardTitle>
            <CreditCard className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{profile.points_balance}</div>
            <p className="text-xs text-muted-foreground">
              {profile.usage_stats?.points_used_this_month || 0} used this month
            </p>
            <div className="mt-4 space-y-2">
              <Button 
                className="w-full" 
                size="sm"
                onClick={() => handleBuyPoints(10)}
              >
                Buy 10 Points ($1.00)
              </Button>
              <Button 
                className="w-full" 
                size="sm"
                variant="outline"
                onClick={() => handleBuyPoints(50)}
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
        <TabsList className="grid w-full grid-cols-4">
          <TabsTrigger value="usage">Usage</TabsTrigger>
          <TabsTrigger value="transactions">Transactions</TabsTrigger>
          <TabsTrigger value="api-keys">API Keys</TabsTrigger>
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

        {/* API Keys Tab */}
        <TabsContent value="api-keys" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>API Keys</CardTitle>
              <CardDescription>Manage your API access</CardDescription>
            </CardHeader>
            <CardContent>
              {showNewApiKey && (
                <div className="mb-6 p-4 bg-yellow-50 border border-yellow-200 rounded-md">
                  <p className="text-sm font-medium mb-2">
                    Your new API key (copy it now, it won't be shown again):
                  </p>
                  <div className="flex items-center space-x-2">
                    <code className="flex-1 p-2 bg-white border rounded text-sm">
                      {showNewApiKey}
                    </code>
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => {
                        copyApiKey(showNewApiKey);
                        setShowNewApiKey(null);
                      }}
                    >
                      <Copy className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
              )}

              <div className="flex items-center space-x-2 mb-4">
                <input
                  type="text"
                  placeholder="API key name"
                  value={newApiKeyName}
                  onChange={(e) => setNewApiKeyName(e.target.value)}
                  className="flex-1 px-3 py-2 border rounded-md"
                />
                <Button onClick={createApiKey}>
                  <Plus className="mr-2 h-4 w-4" />
                  Create Key
                </Button>
              </div>

              <div className="space-y-4">
                {apiKeys.map((apiKey) => (
                  <div
                    key={apiKey.id}
                    className="flex items-center justify-between p-4 border rounded-md"
                  >
                    <div>
                      <p className="font-medium">{apiKey.name}</p>
                      <p className="text-sm text-muted-foreground">
                        Created {formatDate(apiKey.created_at)}
                        {apiKey.last_used_at && ` • Last used ${formatDate(apiKey.last_used_at)}`}
                      </p>
                      <p className="text-sm text-muted-foreground">
                        Rate limit: {apiKey.rate_limit} req/min
                      </p>
                    </div>
                    <div className="flex items-center space-x-2">
                      <Badge variant={apiKey.is_active ? 'success' : 'secondary'}>
                        {apiKey.is_active ? 'Active' : 'Inactive'}
                      </Badge>
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => deleteApiKey(apiKey.id)}
                      >
                        <Trash2 className="h-4 w-4" />
                      </Button>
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