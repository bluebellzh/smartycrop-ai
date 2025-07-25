import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { Input } from '@/components/ui/Input';
import { Label } from '@/components/ui/Label';
import {
  User,
  Edit2,
  Check,
  X,
  Shield,
  Calendar,
  Mail,
  CreditCard,
} from 'lucide-react';
import { formatDate } from '@/lib/utils';
import { api } from '@/lib/api';
import toast from 'react-hot-toast';

const profileSchema = z.object({
  full_name: z.string().min(1, 'Name is required').max(100, 'Name too long'),
});

type ProfileFormData = z.infer<typeof profileSchema>;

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
}

interface UserProfileCardProps {
  profile: UserProfile;
  onProfileUpdate?: (updatedProfile: UserProfile) => void;
}

export function UserProfileCard({ profile, onProfileUpdate }: UserProfileCardProps) {
  const [isEditing, setIsEditing] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

  const {
    register,
    handleSubmit,
    formState: { errors, isDirty },
    reset,
  } = useForm<ProfileFormData>({
    resolver: zodResolver(profileSchema),
    defaultValues: {
      full_name: profile.full_name || '',
    },
  });

  const handleEdit = () => {
    setIsEditing(true);
    reset({ full_name: profile.full_name || '' });
  };

  const handleCancel = () => {
    setIsEditing(false);
    reset({ full_name: profile.full_name || '' });
  };

  const onSubmit = async (data: ProfileFormData) => {
    setIsLoading(true);
    try {
      const response = await api.patch('/users/me', data);
      
      // Update the profile with new data
      const updatedProfile = { ...profile, ...response.data };
      onProfileUpdate?.(updatedProfile);
      
      toast.success('Profile updated successfully');
      setIsEditing(false);
    } catch (error: any) {
      toast.error(`Failed to update profile: ${error.response?.data?.detail || error.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const getProviderBadgeColor = (provider: string) => {
    switch (provider) {
      case 'google':
        return 'bg-red-100 text-red-800 hover:bg-red-200';
      case 'facebook':
        return 'bg-blue-100 text-blue-800 hover:bg-blue-200';
      case 'apple':
        return 'bg-gray-100 text-gray-800 hover:bg-gray-200';
      default:
        return 'bg-purple-100 text-purple-800 hover:bg-purple-200';
    }
  };

  return (
    <Card className="overflow-hidden">
      <CardHeader className="relative">
        <div className="absolute top-4 right-4">
          {!isEditing ? (
            <Button
              variant="ghost"
              size="sm"
              onClick={handleEdit}
              className="h-8 w-8 p-0"
            >
              <Edit2 className="h-4 w-4" />
            </Button>
          ) : (
            <div className="flex gap-1">
              <Button
                variant="ghost"
                size="sm"
                onClick={handleCancel}
                className="h-8 w-8 p-0"
                disabled={isLoading}
              >
                <X className="h-4 w-4" />
              </Button>
              <Button
                variant="ghost"
                size="sm"
                onClick={handleSubmit(onSubmit)}
                className="h-8 w-8 p-0"
                disabled={isLoading || !isDirty}
              >
                <Check className="h-4 w-4" />
              </Button>
            </div>
          )}
        </div>

        <div className="flex items-start space-x-4">
          {profile.avatar_url ? (
            <img
              src={profile.avatar_url}
              alt={profile.full_name || profile.email}
              className="h-16 w-16 rounded-full object-cover ring-2 ring-primary/10"
            />
          ) : (
            <div className="h-16 w-16 rounded-full bg-gradient-to-br from-primary/20 to-primary/10 flex items-center justify-center ring-2 ring-primary/10">
              <User className="h-8 w-8 text-primary" />
            </div>
          )}
          
          <div className="flex-1 min-w-0">
            {!isEditing ? (
              <>
                <CardTitle className="text-xl mb-1">
                  {profile.full_name || 'Anonymous User'}
                </CardTitle>
                <CardDescription className="text-sm">
                  {profile.email}
                </CardDescription>
              </>
            ) : (
              <form onSubmit={handleSubmit(onSubmit)} className="space-y-2">
                <div>
                  <Label htmlFor="full_name" className="sr-only">
                    Full Name
                  </Label>
                  <Input
                    id="full_name"
                    placeholder="Enter your full name"
                    {...register('full_name')}
                    className={errors.full_name ? 'border-red-500' : ''}
                    autoFocus
                  />
                  {errors.full_name && (
                    <p className="text-xs text-red-600 mt-1">
                      {errors.full_name.message}
                    </p>
                  )}
                </div>
                <p className="text-sm text-muted-foreground">
                  {profile.email}
                </p>
              </form>
            )}
            
            <div className="flex flex-wrap gap-2 mt-3">
              <Badge 
                variant="secondary" 
                className={getProviderBadgeColor(profile.auth_provider)}
              >
                {profile.auth_provider}
              </Badge>
              {profile.email_verified && (
                <Badge variant="outline" className="text-green-700 border-green-300">
                  <Shield className="h-3 w-3 mr-1" />
                  Verified
                </Badge>
              )}
              {profile.role === 'admin' && (
                <Badge variant="outline" className="text-purple-700 border-purple-300">
                  Admin
                </Badge>
              )}
            </div>
          </div>
        </div>
      </CardHeader>

      <CardContent>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
          <div className="flex items-center gap-2 text-muted-foreground">
            <Calendar className="h-4 w-4" />
            <div>
              <p className="font-medium">Member since</p>
              <p>{formatDate(profile.created_at)}</p>
            </div>
          </div>
          
          {profile.last_login_at && (
            <div className="flex items-center gap-2 text-muted-foreground">
              <User className="h-4 w-4" />
              <div>
                <p className="font-medium">Last login</p>
                <p>{formatDate(profile.last_login_at)}</p>
              </div>
            </div>
          )}
          
          <div className="flex items-center gap-2 text-muted-foreground">
            <CreditCard className="h-4 w-4" />
            <div>
              <p className="font-medium">Current balance</p>
              <p className="font-semibold text-primary">
                {profile.points_balance} points
              </p>
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}