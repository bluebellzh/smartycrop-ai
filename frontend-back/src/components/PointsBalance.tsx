import { useState, useEffect } from 'react';
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import {
  CreditCard,
  TrendingUp,
  Plus,
  Sparkles,
  ArrowUp,
  ArrowDown,
} from 'lucide-react';
import { api } from '@/lib/api';
import toast from 'react-hot-toast';
import { formatDate, formatCurrency } from '@/lib/utils';
import { cn } from '@/lib/utils';

interface PointsTransaction {
  id: string;
  type: string;
  amount: number;
  balance_after: number;
  description?: string;
  created_at: string;
}

interface PointsBalanceProps {
  balance: number;
  onBalanceUpdate?: (newBalance: number) => void;
  className?: string;
}

const POINTS_PACKAGES = [
  { points: 10, price: 1.00, popular: false },
  { points: 50, price: 5.00, popular: true },
  { points: 100, price: 9.00, popular: false, discount: '10% off' },
] as const;

export function PointsBalance({ balance, onBalanceUpdate, className }: PointsBalanceProps) {
  const [transactions, setTransactions] = useState<PointsTransaction[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isPurchasing, setIsPurchasing] = useState<Record<number, boolean>>({});
  const [optimisticBalance, setOptimisticBalance] = useState(balance);
  
  // Update optimistic balance when prop changes
  useEffect(() => {
    setOptimisticBalance(balance);
  }, [balance]);

  // Fetch recent transactions
  useEffect(() => {
    fetchTransactions();
  }, []);

  const fetchTransactions = async () => {
    try {
      const response = await api.get('/users/me/points');
      setTransactions(response.data.transactions.slice(0, 5)); // Show last 5
    } catch (error) {
      console.error('Failed to fetch transactions:', error);
    }
  };

  const handleBuyPoints = async (pointsAmount: number, price: number) => {
    // Optimistic update
    const newBalance = optimisticBalance + pointsAmount;
    setOptimisticBalance(newBalance);
    setIsPurchasing(prev => ({ ...prev, [pointsAmount]: true }));

    try {
      const response = await api.post('/users/me/purchase-points', {
        points_amount: pointsAmount
      });
      
      const paymentIntent = response.data;
      
      // Mock payment confirmation for demo
      const confirmed = confirm(
        `Purchase ${pointsAmount} points for ${formatCurrency(price, 'USD')}?\n\n` +
        `Your balance will be: ${newBalance} points`
      );
      
      if (confirmed) {
        const completeResponse = await api.post(`/users/me/complete-payment/${paymentIntent.payment_intent_id}`);
        
        if (completeResponse.status === 200) {
          // Fetch actual balance from server
          const profileRes = await api.get('/users/me', { 
            headers: { 'Cache-Control': 'no-cache' },
            params: { _t: new Date().getTime() }
          });
          
          const actualBalance = profileRes.data.points_balance;
          setOptimisticBalance(actualBalance);
          onBalanceUpdate?.(actualBalance);
          
          // Refresh transactions
          await fetchTransactions();
          
          toast.success(
            `Successfully purchased ${pointsAmount} points!`,
            {
              icon: '🎉',
              duration: 4000,
            }
          );
          
          // Show balance update animation
          setTimeout(() => {
            toast.success(
              `Your new balance: ${actualBalance} points`,
              {
                icon: '💰',
                duration: 3000,
              }
            );
          }, 500);
        }
      } else {
        // Revert optimistic update
        setOptimisticBalance(balance);
      }
    } catch (error: any) {
      // Revert optimistic update
      setOptimisticBalance(balance);
      toast.error(`Failed to purchase points: ${error.response?.data?.detail || error.message}`);
    } finally {
      setIsPurchasing(prev => ({ ...prev, [pointsAmount]: false }));
    }
  };

  const getTransactionIcon = (type: string, amount: number) => {
    if (amount > 0) {
      return <ArrowUp className="h-4 w-4 text-green-600" />;
    } else {
      return <ArrowDown className="h-4 w-4 text-red-600" />;
    }
  };

  const getTransactionDescription = (transaction: PointsTransaction) => {
    if (transaction.description) return transaction.description;
    
    switch (transaction.type) {
      case 'purchase':
        return 'Points purchased';
      case 'usage':
        return 'Icon extraction';
      case 'bonus':
        return 'Welcome bonus';
      case 'refund':
        return 'Refund';
      default:
        return transaction.type;
    }
  };

  return (
    <Card className={cn("overflow-hidden", className)}>
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between">
          <div>
            <CardTitle className="text-lg flex items-center gap-2">
              <CreditCard className="h-5 w-5 text-primary" />
              Points Balance
            </CardTitle>
            <CardDescription>
              Use points for premium extractions
            </CardDescription>
          </div>
          <div className="text-right">
            <div className="text-3xl font-bold text-primary transition-all duration-300">
              {optimisticBalance}
            </div>
            <div className="text-sm text-muted-foreground">points</div>
          </div>
        </div>
      </CardHeader>

      <CardContent className="space-y-6">
        {/* Purchase Options */}
        <div>
          <h4 className="font-medium mb-3 flex items-center gap-2">
            <Plus className="h-4 w-4" />
            Buy More Points
          </h4>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            {POINTS_PACKAGES.map((pkg) => (
              <div key={pkg.points} className="relative">
                {pkg.popular && (
                  <Badge 
                    className="absolute -top-2 -right-2 z-10"
                    variant="secondary"
                  >
                    <Sparkles className="h-3 w-3 mr-1" />
                    Popular
                  </Badge>
                )}
                <Button
                  variant={pkg.popular ? "default" : "outline"}
                  className={cn(
                    "w-full h-auto p-4 flex flex-col items-center gap-2",
                    pkg.popular && "ring-2 ring-primary/20"
                  )}
                  onClick={() => handleBuyPoints(pkg.points, pkg.price)}
                  disabled={isPurchasing[pkg.points]}
                >
                  <div className="text-lg font-bold">
                    {pkg.points} points
                  </div>
                  <div className="text-sm opacity-90">
                    {formatCurrency(pkg.price, 'USD')}
                  </div>
                  {pkg.discount && (
                    <Badge variant="secondary" className="text-xs">
                      {pkg.discount}
                    </Badge>
                  )}
                  {isPurchasing[pkg.points] && (
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white/30"></div>
                  )}
                </Button>
              </div>
            ))}
          </div>
          <p className="text-xs text-muted-foreground mt-2 text-center">
            1 point = 1 watermark-free extraction
          </p>
        </div>

        {/* Recent Transactions */}
        {transactions.length > 0 && (
          <div>
            <h4 className="font-medium mb-3 flex items-center gap-2">
              <TrendingUp className="h-4 w-4" />
              Recent Activity
            </h4>
            <div className="space-y-2">
              {transactions.map((transaction) => (
                <div
                  key={transaction.id}
                  className="flex items-center justify-between py-2 px-3 rounded-lg bg-muted/30 hover:bg-muted/50 transition-colors"
                >
                  <div className="flex items-center gap-3">
                    {getTransactionIcon(transaction.type, transaction.amount)}
                    <div>
                      <p className="text-sm font-medium">
                        {getTransactionDescription(transaction)}
                      </p>
                      <p className="text-xs text-muted-foreground">
                        {formatDate(transaction.created_at)}
                      </p>
                    </div>
                  </div>
                  <div className="text-right">
                    <p
                      className={cn(
                        "text-sm font-semibold",
                        transaction.amount > 0 ? "text-green-600" : "text-red-600"
                      )}
                    >
                      {transaction.amount > 0 ? '+' : ''}{transaction.amount}
                    </p>
                    <p className="text-xs text-muted-foreground">
                      Balance: {transaction.balance_after}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Low Balance Warning */}
        {optimisticBalance < 3 && (
          <div className="p-3 rounded-lg bg-yellow-50 border border-yellow-200">
            <div className="flex items-center gap-2 text-yellow-800">
              <Sparkles className="h-4 w-4" />
              <span className="text-sm font-medium">
                Low balance - Consider buying more points for seamless extractions
              </span>
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
}