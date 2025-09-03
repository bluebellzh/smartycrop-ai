import { NextResponse } from 'next/server'
import type { NextRequest } from 'next/server'

export function middleware(request: NextRequest) {
  const url = request.nextUrl.clone()
  const hostname = request.headers.get('host') || ''

  // Force HTTPS in production
  const proto = request.headers.get('x-forwarded-proto')
  if (process.env.NODE_ENV === 'production' && proto === 'http') {
    url.protocol = 'https'
    url.host = hostname
    return NextResponse.redirect(url, 301)
  }

  // Redirect non-www to www (excluding localhost and api subdomain)
  if (
    process.env.NODE_ENV === 'production' &&
    hostname === 'smartycrop.com'
  ) {
    url.host = 'www.smartycrop.com'
    return NextResponse.redirect(url, 301)
  }

  // Remove trailing slashes (except for root)
  if (url.pathname !== '/' && url.pathname.endsWith('/')) {
    url.pathname = url.pathname.slice(0, -1)
    return NextResponse.redirect(url, 301)
  }

  // Handle specific page redirects
  const redirects: Record<string, string> = {
    '/blog/icon-extraction-made-simple': '/blog',
    '/analytics': '/dashboard',
    '/couple-portrait-from-photo': '/styles',
    '/cookies': '/privacy',
    '/support': '/help',
  }

  if (redirects[url.pathname]) {
    url.pathname = redirects[url.pathname]
    return NextResponse.redirect(url, 301)
  }

  return NextResponse.next()
}

export const config = {
  matcher: [
    /*
     * Match all request paths except for the ones starting with:
     * - api (API routes)
     * - _next/static (static files)
     * - _next/image (image optimization files)
     * - favicon.ico (favicon file)
     * - public folder files
     */
    '/((?!api|_next/static|_next/image|favicon.ico|.*\\..*|sw.js).*)',
  ],
}