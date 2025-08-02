'use client';

import { useState } from 'react';
import Link from 'next/link';
import { X, Cookie, Settings } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { CookiePreferencesModal } from './CookiePreferencesModal';
import { useCookieConsent } from '@/hooks/useCookieConsent';
import { motion, AnimatePresence } from 'framer-motion';

export function CookieConsentBanner() {
  const [showPreferences, setShowPreferences] = useState(false);
  const { showBanner, acceptAll, acceptEssential, preferences, savePreferences, updatePreference } = useCookieConsent();

  if (!showBanner && !showPreferences) return null;

  return (
    <>
      <AnimatePresence>
        {showBanner && (
          <motion.div
            initial={{ y: 100, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            exit={{ y: 100, opacity: 0 }}
            transition={{ duration: 0.3, ease: 'easeOut' }}
            className="fixed bottom-0 left-0 right-0 z-50 bg-white dark:bg-gray-900 border-t border-gray-200 dark:border-gray-800 shadow-lg"
          >
            <div className="max-w-7xl mx-auto p-4 sm:p-6">
              <div className="flex flex-col lg:flex-row items-start lg:items-center gap-4">
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-2">
                    <Cookie className="h-5 w-5 text-indigo-600 dark:text-indigo-400" />
                    <h3 className="text-lg font-semibold text-gray-900 dark:text-white">
                      We use cookies
                    </h3>
                  </div>
                  <p className="text-sm text-gray-600 dark:text-gray-400">
                    We use cookies to enhance your experience on our website. By continuing to browse, you agree to our use of cookies.{' '}
                    <Link href="/cookies" className="text-indigo-600 dark:text-indigo-400 hover:underline">
                      Learn more
                    </Link>
                  </p>
                </div>
                
                <div className="flex flex-wrap gap-3">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setShowPreferences(true)}
                    className="flex items-center gap-2"
                  >
                    <Settings className="h-4 w-4" />
                    Preferences
                  </Button>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={acceptEssential}
                  >
                    Essential Only
                  </Button>
                  <Button
                    size="sm"
                    onClick={acceptAll}
                    className="bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700"
                  >
                    Accept All
                  </Button>
                </div>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      <CookiePreferencesModal
        open={showPreferences}
        onOpenChange={setShowPreferences}
        preferences={preferences}
        onSave={savePreferences}
        onUpdatePreference={updatePreference}
      />
    </>
  );
}