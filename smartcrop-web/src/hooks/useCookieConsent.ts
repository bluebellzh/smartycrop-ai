'use client';

import { useState, useEffect, useCallback } from 'react';
import {
  CookiePreferences,
  getStoredConsent,
  saveConsent,
  hasValidConsent,
  acceptAllCookies,
  acceptEssentialOnly,
  defaultPreferences,
} from '@/lib/cookie-consent';

interface UseCookieConsentReturn {
  showBanner: boolean;
  preferences: CookiePreferences;
  hasConsented: boolean;
  acceptAll: () => void;
  acceptEssential: () => void;
  savePreferences: (preferences: CookiePreferences) => void;
  updatePreference: (category: keyof CookiePreferences, value: boolean) => void;
}

export function useCookieConsent(): UseCookieConsentReturn {
  const [showBanner, setShowBanner] = useState(false);
  const [preferences, setPreferences] = useState<CookiePreferences>(defaultPreferences);
  const [hasConsented, setHasConsented] = useState(false);

  useEffect(() => {
    const checkConsent = () => {
      const validConsent = hasValidConsent();
      setHasConsented(validConsent);
      setShowBanner(!validConsent);

      if (validConsent) {
        const storedConsent = getStoredConsent();
        if (storedConsent) {
          setPreferences(storedConsent.preferences);
        }
      }
    };

    checkConsent();

    // Listen for consent updates from other tabs/windows
    const handleStorageChange = (e: StorageEvent) => {
      if (e.key && e.key.startsWith('cookie_consent')) {
        checkConsent();
      }
    };

    // Listen for consent updates within the same tab
    const handleConsentUpdate = (e: CustomEvent<CookiePreferences>) => {
      setPreferences(e.detail);
      setHasConsented(true);
      setShowBanner(false);
    };

    window.addEventListener('storage', handleStorageChange);
    window.addEventListener('cookieConsentUpdated', handleConsentUpdate as EventListener);

    return () => {
      window.removeEventListener('storage', handleStorageChange);
      window.removeEventListener('cookieConsentUpdated', handleConsentUpdate as EventListener);
    };
  }, []);

  const acceptAll = useCallback(() => {
    acceptAllCookies();
    setHasConsented(true);
    setShowBanner(false);
    setPreferences({
      essential: true,
      functional: true,
      analytics: true,
      marketing: true,
    });
  }, []);

  const acceptEssential = useCallback(() => {
    acceptEssentialOnly();
    setHasConsented(true);
    setShowBanner(false);
    setPreferences(defaultPreferences);
  }, []);

  const savePreferences = useCallback((newPreferences: CookiePreferences) => {
    // Ensure essential cookies are always enabled
    const preferencesWithEssential = {
      ...newPreferences,
      essential: true,
    };
    
    saveConsent(preferencesWithEssential);
    setPreferences(preferencesWithEssential);
    setHasConsented(true);
    setShowBanner(false);
  }, []);

  const updatePreference = useCallback((category: keyof CookiePreferences, value: boolean) => {
    // Prevent disabling essential cookies
    if (category === 'essential') return;
    
    setPreferences(prev => ({
      ...prev,
      [category]: value,
    }));
  }, []);

  return {
    showBanner,
    preferences,
    hasConsented,
    acceptAll,
    acceptEssential,
    savePreferences,
    updatePreference,
  };
}