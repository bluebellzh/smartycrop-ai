// IndexNow API configuration and submission service
const INDEXNOW_KEY = 'c2f78283b00543b89e7a26a9e2e6a0f9'
const INDEXNOW_ENDPOINTS = [
  'https://www.bing.com/indexnow',
  'https://yandex.com/indexnow',
  'https://api.indexnow.org/indexnow',
]

interface IndexNowSubmission {
  host: string
  key: string
  keyLocation: string
  urlList: string[]
}

/**
 * Submit URLs to IndexNow for immediate indexing
 * @param urls - Array of URLs to submit
 * @returns Promise with submission results
 */
export async function submitToIndexNow(urls: string | string[]): Promise<void> {
  const urlList = Array.isArray(urls) ? urls : [urls]
  
  // Only submit in production
  if (process.env.NODE_ENV !== 'production') {
    console.log('[IndexNow] Skipping submission in development:', urlList)
    return
  }

  const host = 'www.smartycrop.com'
  const keyLocation = `https://${host}/${INDEXNOW_KEY}.txt`

  const submission: IndexNowSubmission = {
    host,
    key: INDEXNOW_KEY,
    keyLocation,
    urlList: urlList.map(url => {
      // Ensure URLs are absolute
      if (!url.startsWith('http')) {
        return `https://${host}${url.startsWith('/') ? url : '/' + url}`
      }
      return url
    })
  }

  // Submit to all IndexNow endpoints
  const submissions = INDEXNOW_ENDPOINTS.map(async (endpoint) => {
    try {
      const response = await fetch(endpoint, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(submission),
      })

      if (!response.ok) {
        console.error(`[IndexNow] Failed to submit to ${endpoint}:`, response.status)
      } else {
        console.log(`[IndexNow] Successfully submitted ${urlList.length} URLs to ${endpoint}`)
      }
    } catch (error) {
      console.error(`[IndexNow] Error submitting to ${endpoint}:`, error)
    }
  })

  await Promise.allSettled(submissions)
}

/**
 * Submit a single URL to IndexNow
 * @param url - URL to submit
 */
export async function submitUrlToIndexNow(url: string): Promise<void> {
  return submitToIndexNow(url)
}

/**
 * Submit multiple URLs to IndexNow (max 10000 per request)
 * @param urls - Array of URLs to submit
 */
export async function submitBatchToIndexNow(urls: string[]): Promise<void> {
  // IndexNow supports up to 10000 URLs per request
  const batchSize = 10000
  
  for (let i = 0; i < urls.length; i += batchSize) {
    const batch = urls.slice(i, i + batchSize)
    await submitToIndexNow(batch)
  }
}

/**
 * Generate sitemap URLs for IndexNow submission
 */
export function generateSitemapUrls(): string[] {
  const baseUrl = 'https://www.smartycrop.com'
  
  // Main pages
  const staticPages = [
    '/',
    '/about',
    '/pricing',
    '/blog',
    '/help',
    '/contact',
    '/privacy',
    '/terms',
    '/dashboard',
    '/styles',
    '/batch',
  ]

  // Feature pages
  const featurePages = [
    '/free-background-remover',
    '/portrait-background-removal',
    '/icon-background-removal',
    '/batch-background-removal',
    '/ai-background-removal',
    '/ecommerce-background-removal',
    '/headshot-background-removal',
    '/transparent-background-maker',
    '/photo-background-changer',
    '/cut-out-image',
    '/real-estate-photo-editing',
  ]

  // Style pages
  const stylePages = [
    '/oil-painting-generator',
    '/watercolor-portrait-generator',
    '/one-line-art-generator',
    '/faceless-portrait-custom',
    '/pet-memorial-portrait',
    '/couple-portrait-from-photo',
  ]

  const allPaths = [...staticPages, ...featurePages, ...stylePages]
  return allPaths.map(path => `${baseUrl}${path}`)
}