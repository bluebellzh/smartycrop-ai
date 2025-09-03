import { NextRequest, NextResponse } from 'next/server'
import { submitToIndexNow, generateSitemapUrls } from '@/lib/indexnow'

export async function POST(request: NextRequest) {
  try {
    const body = await request.json()
    const { urls, submitAll } = body

    if (submitAll) {
      // Submit all sitemap URLs
      const allUrls = generateSitemapUrls()
      await submitToIndexNow(allUrls)
      
      return NextResponse.json({
        success: true,
        message: `Submitted ${allUrls.length} URLs to IndexNow`,
        count: allUrls.length,
      })
    } else if (urls) {
      // Submit specific URLs
      await submitToIndexNow(urls)
      
      return NextResponse.json({
        success: true,
        message: `Submitted ${Array.isArray(urls) ? urls.length : 1} URLs to IndexNow`,
        count: Array.isArray(urls) ? urls.length : 1,
      })
    } else {
      return NextResponse.json(
        { success: false, error: 'No URLs provided' },
        { status: 400 }
      )
    }
  } catch (error) {
    console.error('[IndexNow API] Error:', error)
    return NextResponse.json(
      { success: false, error: 'Failed to submit URLs to IndexNow' },
      { status: 500 }
    )
  }
}

// GET endpoint for testing and manual submission
export async function GET(request: NextRequest) {
  const searchParams = request.nextUrl.searchParams
  const url = searchParams.get('url')
  
  if (url) {
    try {
      await submitToIndexNow(url)
      return NextResponse.json({
        success: true,
        message: `URL submitted to IndexNow: ${url}`,
      })
    } catch (error) {
      return NextResponse.json(
        { success: false, error: 'Failed to submit URL' },
        { status: 500 }
      )
    }
  }
  
  // Return IndexNow configuration info
  return NextResponse.json({
    configured: true,
    keyFile: 'https://www.smartycrop.com/c2f78283b00543b89e7a26a9e2e6a0f9.txt',
    endpoints: [
      'Bing IndexNow',
      'Yandex IndexNow',
      'IndexNow.org',
    ],
    usage: {
      submitSingle: 'POST /api/indexnow with { urls: "https://www.smartycrop.com/page" }',
      submitMultiple: 'POST /api/indexnow with { urls: ["url1", "url2"] }',
      submitAll: 'POST /api/indexnow with { submitAll: true }',
    },
  })
}