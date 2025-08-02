export interface CookieCategory {
  id: string;
  name: string;
  description: string;
  required: boolean;
}

export interface CookiePreferences {
  essential: boolean;
  functional: boolean;
  analytics: boolean;
  marketing: boolean;
}

export interface CookieConsent {
  preferences: CookiePreferences;
  timestamp: string;
  version: string;
}

export const COOKIE_CONSENT_VERSION = '1.0';
export const COOKIE_CONSENT_KEY = 'cookie_consent';
export const COOKIE_CONSENT_PREFERENCES_KEY = 'cookie_consent_preferences';
export const COOKIE_CONSENT_TIMESTAMP_KEY = 'cookie_consent_timestamp';
export const COOKIE_CONSENT_VERSION_KEY = 'cookie_consent_version';

export const cookieCategories: CookieCategory[] = [
  {
    id: 'essential',
    name: 'Essential Cookies',
    description: 'Required for the website to function properly. These cookies are necessary for authentication, security, and basic functionality.',
    required: true,
  },
  {
    id: 'functional',
    name: 'Functional Cookies',
    description: 'Help us remember your preferences and settings to provide a personalized experience.',
    required: false,
  },
  {
    id: 'analytics',
    name: 'Analytics Cookies',
    description: 'Allow us to understand how visitors interact with our website to improve our services.',
    required: false,
  },
  {
    id: 'marketing',
    name: 'Marketing Cookies',
    description: 'Used to deliver relevant advertisements and track the effectiveness of our marketing campaigns.',
    required: false,
  },
];

export const defaultPreferences: CookiePreferences = {
  essential: true,
  functional: false,
  analytics: false,
  marketing: false,
};

export function getStoredConsent(): CookieConsent | null {
  if (typeof window === 'undefined') return null;
  
  try {
    const preferences = localStorage.getItem(COOKIE_CONSENT_PREFERENCES_KEY);
    const timestamp = localStorage.getItem(COOKIE_CONSENT_TIMESTAMP_KEY);
    const version = localStorage.getItem(COOKIE_CONSENT_VERSION_KEY);
    
    if (preferences && timestamp && version) {
      return {
        preferences: JSON.parse(preferences),
        timestamp,
        version,
      };
    }
  } catch (error) {
    console.error('Error reading cookie consent from localStorage:', error);
  }
  
  return null;
}

export function saveConsent(preferences: CookiePreferences): void {
  if (typeof window === 'undefined') return;
  
  try {
    localStorage.setItem(COOKIE_CONSENT_PREFERENCES_KEY, JSON.stringify(preferences));
    localStorage.setItem(COOKIE_CONSENT_TIMESTAMP_KEY, new Date().toISOString());
    localStorage.setItem(COOKIE_CONSENT_VERSION_KEY, COOKIE_CONSENT_VERSION);
    
    // Dispatch custom event for other parts of the app to listen to
    window.dispatchEvent(new CustomEvent('cookieConsentUpdated', { detail: preferences }));
  } catch (error) {
    console.error('Error saving cookie consent to localStorage:', error);
  }
}

export function clearConsent(): void {
  if (typeof window === 'undefined') return;
  
  try {
    localStorage.removeItem(COOKIE_CONSENT_PREFERENCES_KEY);
    localStorage.removeItem(COOKIE_CONSENT_TIMESTAMP_KEY);
    localStorage.removeItem(COOKIE_CONSENT_VERSION_KEY);
  } catch (error) {
    console.error('Error clearing cookie consent from localStorage:', error);
  }
}

export function hasValidConsent(): boolean {
  const consent = getStoredConsent();
  
  if (!consent) return false;
  
  // Check if consent version matches current version
  // If policy version changes, we need fresh consent
  return consent.version === COOKIE_CONSENT_VERSION;
}

export function acceptAllCookies(): void {
  const allAcceptedPreferences: CookiePreferences = {
    essential: true,
    functional: true,
    analytics: true,
    marketing: true,
  };
  
  saveConsent(allAcceptedPreferences);
}

export function acceptEssentialOnly(): void {
  saveConsent(defaultPreferences);
}

export function isCategoryEnabled(category: keyof CookiePreferences): boolean {
  const consent = getStoredConsent();
  if (!consent) return category === 'essential';
  
  return consent.preferences[category] ?? (category === 'essential');
}