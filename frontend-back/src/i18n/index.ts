import i18n from 'i18next'
import { initReactI18next } from 'node_modules/react-i18next'
import LanguageDetector from 'i18next-browser-languagedetector/cjs'

import enTranslation from './locales/en/translation.json'
import zhTranslation from './locales/zh/translation.json'

const resources = {
  en: { translation: enTranslation },
  zh: { translation: zhTranslation }
}

i18n
  .use(LanguageDetector)
  .use(initReactI18next)
  .init({
    resources,
    lng: 'en', // default language
    fallbackLng: 'en',
    interpolation: {
      escapeValue: false
    },
    detection: {
      order: ['localStorage', 'navigator'],
      caches: ['localStorage']
    }
  })

export default i18n