'use client';

import Link from 'next/link';
import { Cookie, Shield, BarChart3, Target } from 'lucide-react';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog';
import { Button } from '@/components/ui/button';
import { Switch } from '@/components/ui/switch';
import { Label } from '@/components/ui/label';
import { CookiePreferences, cookieCategories } from '@/lib/cookie-consent';

interface CookiePreferencesModalProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  preferences: CookiePreferences;
  onSave: (preferences: CookiePreferences) => void;
  onUpdatePreference: (category: keyof CookiePreferences, value: boolean) => void;
}

const categoryIcons = {
  essential: Shield,
  functional: Cookie,
  analytics: BarChart3,
  marketing: Target,
};

export function CookiePreferencesModal({
  open,
  onOpenChange,
  preferences,
  onSave,
  onUpdatePreference,
}: CookiePreferencesModalProps) {
  const handleSave = () => {
    onSave(preferences);
    onOpenChange(false);
  };

  const handleAcceptAll = () => {
    const allAccepted: CookiePreferences = {
      essential: true,
      functional: true,
      analytics: true,
      marketing: true,
    };
    onSave(allAccepted);
    onOpenChange(false);
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-[600px]">
        <DialogHeader>
          <DialogTitle className="text-xl font-semibold flex items-center gap-2">
            <Cookie className="h-5 w-5 text-indigo-600 dark:text-indigo-400" />
            Cookie Preferences
          </DialogTitle>
          <DialogDescription>
            Manage your cookie preferences. You can enable or disable different types of cookies below.
          </DialogDescription>
        </DialogHeader>
        
        <div className="py-4 space-y-6">
          {cookieCategories.map((category) => {
            const Icon = categoryIcons[category.id as keyof typeof categoryIcons];
            const isChecked = preferences[category.id as keyof CookiePreferences];
            
            return (
              <div key={category.id} className="space-y-3">
                <div className="flex items-start justify-between gap-4">
                  <div className="flex-1 space-y-1">
                    <div className="flex items-center gap-2">
                      <Icon className="h-4 w-4 text-gray-600 dark:text-gray-400" />
                      <Label 
                        htmlFor={`cookie-${category.id}`}
                        className="text-base font-medium cursor-pointer"
                      >
                        {category.name}
                        {category.required && (
                          <span className="ml-2 text-xs text-gray-500 dark:text-gray-400">
                            (Always enabled)
                          </span>
                        )}
                      </Label>
                    </div>
                    <p className="text-sm text-gray-600 dark:text-gray-400">
                      {category.description}
                    </p>
                  </div>
                  
                  <Switch
                    id={`cookie-${category.id}`}
                    checked={isChecked}
                    onCheckedChange={(checked) => 
                      onUpdatePreference(category.id as keyof CookiePreferences, checked)
                    }
                    disabled={category.required}
                    className="data-[state=checked]:bg-indigo-600"
                  />
                </div>
              </div>
            );
          })}
          
          <div className="pt-4 border-t border-gray-200 dark:border-gray-800">
            <p className="text-sm text-gray-600 dark:text-gray-400">
              For more information about how we use cookies, please read our{' '}
              <Link 
                href="/cookies" 
                className="text-indigo-600 dark:text-indigo-400 hover:underline"
                onClick={() => onOpenChange(false)}
              >
                Cookie Policy
              </Link>{' '}
              and{' '}
              <Link 
                href="/privacy" 
                className="text-indigo-600 dark:text-indigo-400 hover:underline"
                onClick={() => onOpenChange(false)}
              >
                Privacy Policy
              </Link>
              .
            </p>
          </div>
        </div>
        
        <DialogFooter>
          <Button
            variant="outline"
            onClick={() => onOpenChange(false)}
          >
            Cancel
          </Button>
          <Button
            variant="outline"
            onClick={handleAcceptAll}
          >
            Accept All
          </Button>
          <Button
            onClick={handleSave}
            className="bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700"
          >
            Save Preferences
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}