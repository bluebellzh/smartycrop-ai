import { useState } from 'react';
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { Progress } from '@/components/ui/Progress';
import {
  Package,
  Crown,
  Calendar,
  Zap,
  Star,
  AlertCircle,
  CheckCircle,
  Clock,
} from 'lucide-react';
import { api } from '@/lib/api';
import toast from 'react-hot-toast';
import { formatDate, formatCurrency } from '@/lib/utils';
import { cn } from '@/lib/utils';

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

interface SubscriptionManagementProps {
  subscription?: Subscription;
  onSubscriptionUpdate?: (subscription: Subscription | null) => void;
  className?: string;
}

const SUBSCRIPTION_PLANS = [
  {
    id: 'monthly_40',
    name: 'Pro Monthly',
    price: 9.99,
    points: 40,
    interval: 'month',
    popular: true,
    features: [
      '40 points per month',
      'Premium extraction quality',
      'Priority processing',
      'Email support',
    ],
  },
  {
    id: 'annual_400',
    name: 'Pro Annual',
    price: 99.99,
    points: 400,
    interval: 'year',
    popular: false,
    savings: 'Save $20',
    features: [
      '400 points per year',
      'Premium extraction quality',
      'Priority processing',
      'Priority email support',
      'Early access to new features',
    ],
  },
] as const;

export function SubscriptionManagement({ 
  subscription, 
  onSubscriptionUpdate, 
  className 
}: SubscriptionManagementProps) {
  const [isLoading, setIsLoading] = useState<Record<string, boolean>>({});

  const handleSubscribe = async (planId: string) => {
    setIsLoading(prev => ({ ...prev, [planId]: true }));

    try {
      const response = await api.post('/users/me/subscribe', {
        plan_id: planId
      });
      
      const paymentIntent = response.data;
      const plan = SUBSCRIPTION_PLANS.find(p => p.id === planId);
      
      if (!plan) return;
      
      // Mock payment confirmation for demo
      const confirmed = confirm(
        `Subscribe to ${plan.name} for ${formatCurrency(plan.price, 'USD')}/${plan.interval}?\n\n` +
        `You'll get ${plan.points} points per ${plan.interval}.`
      );
      
      if (confirmed) {
        const completeResponse = await api.post(`/users/me/complete-payment/${paymentIntent.payment_intent_id}`);
        
        if (completeResponse.status === 200) {
          // Fetch updated subscription data
          const profileRes = await api.get('/users/me', { 
            headers: { 'Cache-Control': 'no-cache' },
            params: { _t: new Date().getTime() }
          });
          
          const updatedSubscription = profileRes.data.subscription;
          onSubscriptionUpdate?.(updatedSubscription);
          
          toast.success(
            `Successfully subscribed to ${plan.name}!`,
            {
              icon: '🎉',
              duration: 4000,
            }
          );
        }
      }
    } catch (error: any) {
      toast.error(`Failed to subscribe: ${error.response?.data?.detail || error.message}`);
    } finally {
      setIsLoading(prev => ({ ...prev, [planId]: false }));
    }
  };

  const handleCancelSubscription = async () => {
    if (!subscription) return;

    const confirmed = confirm(
      'Are you sure you want to cancel your subscription?\n\n' +
      'Your subscription will remain active until the end of the current billing period.'
    );

    if (!confirmed) return;

    try {
      await api.post('/users/me/subscription/cancel');
      
      // Fetch updated subscription data
      const profileRes = await api.get('/users/me', { 
        headers: { 'Cache-Control': 'no-cache' },
        params: { _t: new Date().getTime() }
      });
      
      const updatedSubscription = profileRes.data.subscription;
      onSubscriptionUpdate?.(updatedSubscription);
      
      toast.success('Subscription cancelled successfully');
    } catch (error: any) {
      toast.error(`Failed to cancel subscription: ${error.response?.data?.detail || error.message}`);
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'active':
        return <CheckCircle className="h-4 w-4 text-green-600" />;
      case 'cancelled':
        return <AlertCircle className="h-4 w-4 text-yellow-600" />;
      case 'expired':
        return <Clock className="h-4 w-4 text-red-600" />;
      default:
        return <Package className="h-4 w-4 text-muted-foreground" />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active':
        return 'bg-green-100 text-green-800 border-green-200';
      case 'cancelled':
        return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      case 'expired':
        return 'bg-red-100 text-red-800 border-red-200';
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  const pointsPercentage = subscription 
    ? (subscription.points_remaining / subscription.points_per_period) * 100
    : 0;

  return (
    <Card className={cn("overflow-hidden", className)}>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Package className="h-5 w-5 text-primary" />
          Subscription
        </CardTitle>
        <CardDescription>
          {subscription 
            ? 'Manage your subscription and usage'
            : 'Subscribe for unlimited access and premium features'
          }
        </CardDescription>
      </CardHeader>

      <CardContent className="space-y-6">
        {subscription ? (
          <>
            {/* Current Subscription Status */}
            <div className="p-4 rounded-lg bg-gradient-to-r from-primary/5 to-primary/10 border border-primary/20">
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-2">
                  <Crown className="h-5 w-5 text-primary" />
                  <span className="font-semibold">
                    {SUBSCRIPTION_PLANS.find(p => p.id === subscription.plan_id)?.name || 'Pro Plan'}
                  </span>
                </div>
                <Badge variant="outline" className={getStatusColor(subscription.status)}>
                  {getStatusIcon(subscription.status)}
                  <span className="ml-1 capitalize">{subscription.status}</span>
                </Badge>
              </div>
              
              {/* Points Usage */}
              <div className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span>Points remaining</span>
                  <span className="font-semibold">
                    {subscription.points_remaining} / {subscription.points_per_period}
                  </span>
                </div>
                <Progress 
                  value={pointsPercentage} 
                  className="h-2"
                />
                <div className="flex justify-between text-xs text-muted-foreground">
                  <span>
                    {subscription.points_per_period - subscription.points_remaining} used
                  </span>
                  <span>
                    {Math.round(pointsPercentage)}% remaining
                  </span>
                </div>
              </div>
              
              {/* Billing Info */}
              <div className="mt-4 pt-3 border-t border-primary/20">
                <div className="flex items-center justify-between text-sm">
                  <div className="flex items-center gap-2 text-muted-foreground">
                    <Calendar className="h-4 w-4" />
                    <span>
                      {subscription.cancelled_at ? 'Expires' : 'Renews'} on
                    </span>
                  </div>
                  <span className="font-medium">
                    {formatDate(subscription.current_period_end)}
                  </span>
                </div>
              </div>
            </div>

            {/* Subscription Actions */}
            <div className="flex gap-3">
              {subscription.status === 'active' && !subscription.cancelled_at && (
                <Button
                  variant="outline"
                  onClick={handleCancelSubscription}
                  className="flex-1"
                >
                  Cancel Subscription
                </Button>
              )}
              {subscription.cancelled_at && (
                <Button
                  onClick={() => handleSubscribe(subscription.plan_id)}
                  disabled={isLoading[subscription.plan_id]}
                  className="flex-1"
                >
                  {isLoading[subscription.plan_id] ? (
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white/30 mr-2"></div>
                  ) : null}
                  Resume Subscription
                </Button>
              )}
            </div>

            {/* Low Points Warning */}
            {subscription.points_remaining < 5 && subscription.status === 'active' && (
              <div className="p-3 rounded-lg bg-yellow-50 border border-yellow-200">
                <div className="flex items-center gap-2 text-yellow-800">
                  <AlertCircle className="h-4 w-4" />
                  <span className="text-sm font-medium">
                    Running low on points - Your subscription will renew on {formatDate(subscription.current_period_end)}
                  </span>
                </div>
              </div>
            )}
          </>
        ) : (
          <>
            {/* No Subscription - Show Plans */}
            <div className="text-center py-4">
              <Zap className="h-12 w-12 text-muted-foreground mx-auto mb-3" />
              <h3 className="text-lg font-semibold mb-2">Choose Your Plan</h3>
              <p className="text-muted-foreground text-sm">
                Get unlimited access with a subscription plan
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {SUBSCRIPTION_PLANS.map((plan) => (
                <div key={plan.id} className="relative">
                  {plan.popular && (
                    <Badge 
                      className="absolute -top-2 -right-2 z-10"
                      variant="default"
                    >
                      <Star className="h-3 w-3 mr-1" />
                      Popular
                    </Badge>
                  )}
                  <Card className={cn(
                    "h-full",
                    plan.popular && "ring-2 ring-primary/50 shadow-lg"
                  )}>
                    <CardHeader className="text-center">
                      <CardTitle className="text-xl">{plan.name}</CardTitle>
                      <div className="space-y-1">
                        <div className="text-3xl font-bold">
                          {formatCurrency(plan.price, 'USD')}
                        </div>
                        <div className="text-sm text-muted-foreground">
                          per {plan.interval}
                        </div>
                        {plan.savings && (
                          <Badge variant="secondary" className="text-xs">
                            {plan.savings}
                          </Badge>
                        )}
                      </div>
                    </CardHeader>
                    <CardContent className="space-y-4">
                      <ul className="space-y-2">
                        {plan.features.map((feature, index) => (
                          <li key={index} className="flex items-center gap-2 text-sm">
                            <CheckCircle className="h-4 w-4 text-green-600 flex-shrink-0" />
                            <span>{feature}</span>
                          </li>
                        ))}
                      </ul>
                      <Button
                        className="w-full"
                        variant={plan.popular ? "default" : "outline"}
                        onClick={() => handleSubscribe(plan.id)}
                        disabled={isLoading[plan.id]}
                      >
                        {isLoading[plan.id] ? (
                          <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white/30 mr-2"></div>
                        ) : null}
                        Subscribe Now
                      </Button>
                    </CardContent>
                  </Card>
                </div>
              ))}
            </div>
          </>
        )}
      </CardContent>
    </Card>
  );
}