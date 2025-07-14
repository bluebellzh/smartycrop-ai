/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_API_BASE_URL?: string
  readonly VITE_WS_BASE_URL?: string
  readonly VITE_API_KEY?: string
  readonly VITE_NODE_ENV?: string
  readonly VITE_MAX_FILE_SIZE?: string
  readonly VITE_SUPPORTED_FORMATS?: string
  readonly VITE_ANALYTICS_ID?: string
  readonly VITE_SENTRY_DSN?: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}