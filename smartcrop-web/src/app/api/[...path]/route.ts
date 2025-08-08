import { NextRequest, NextResponse } from 'next/server'

// Proxy is disabled - using direct API calls via NEXT_PUBLIC_API_URL
const PROXY_DISABLED = true

export async function GET(
  request: NextRequest,
  { params }: { params: Promise<{ path: string[] }> }
) {
  if (PROXY_DISABLED) {
    return new NextResponse(
      JSON.stringify({ 
        error: 'API proxy is disabled', 
        message: 'Please use direct API calls with NEXT_PUBLIC_API_URL' 
      }), 
      {
        status: 501,
        headers: { 'Content-Type': 'application/json' },
      }
    )
  }
  
  // Original proxy code (kept for reference but not executed)
  const { path } = await params
  const pathString = path.join('/')
  const API_BASE_URL = process.env.API_INTERNAL_URL || 'http://api:8000'
  const url = `${API_BASE_URL}/api/v1/${pathString}${request.nextUrl.search}`
  
  console.log('Proxying GET request to:', url)
  
  try {
    const response = await fetch(url, {
      headers: {
        ...Object.fromEntries(request.headers.entries()),
        'host': new URL(API_BASE_URL).host,
      },
    })
    
    // For file/image responses, stream the response body
    if (pathString.startsWith('storage/')) {
      const contentType = response.headers.get('Content-Type')
      const headers: Record<string, string> = {}
      
      if (contentType) headers['Content-Type'] = contentType
      if (response.headers.get('Content-Length')) {
        headers['Content-Length'] = response.headers.get('Content-Length')!
      }
      if (response.headers.get('Content-Disposition')) {
        headers['Content-Disposition'] = response.headers.get('Content-Disposition')!
      }
      
      // Add CORS headers for storage endpoints
      headers['Access-Control-Allow-Origin'] = '*'
      headers['Access-Control-Allow-Methods'] = 'GET, OPTIONS'
      
      return new NextResponse(response.body, {
        status: response.status,
        headers,
      })
    }
    
    const data = await response.text()
    
    return new NextResponse(data, {
      status: response.status,
      headers: {
        'Content-Type': response.headers.get('Content-Type') || 'application/json',
      },
    })
  } catch (error) {
    console.error('Proxy error:', error)
    return new NextResponse(JSON.stringify({ 
      error: 'Proxy failed', 
      details: error instanceof Error ? error.message : 'Unknown error' 
    }), {
      status: 500,
      headers: { 'Content-Type': 'application/json' },
    })
  }
}

export async function POST(
  request: NextRequest,
  { params }: { params: Promise<{ path: string[] }> }
) {
  if (PROXY_DISABLED) {
    return new NextResponse(
      JSON.stringify({ 
        error: 'API proxy is disabled', 
        message: 'Please use direct API calls with NEXT_PUBLIC_API_URL' 
      }), 
      {
        status: 501,
        headers: { 'Content-Type': 'application/json' },
      }
    )
  }
  const { path } = await params
  const pathString = path.join('/')
  const API_BASE_URL = process.env.API_INTERNAL_URL || 'http://api:8000'
  // Always add trailing slash for extractions endpoint to avoid redirect
  const finalPath = pathString === 'extractions' ? 'extractions/' : pathString
  const url = `${API_BASE_URL}/api/v1/${finalPath}${request.nextUrl.search}`
  
  console.log('Proxying POST request to:', url)
  
  try {
    // Check if the request is FormData
    const contentType = request.headers.get('content-type') || ''
    let body: FormData | string
    
    if (contentType.includes('multipart/form-data')) {
      // For FormData, we need to pass it as-is
      body = await request.formData()
    } else {
      // For other content types, read as text
      body = await request.text()
    }
    
    // Prepare headers - remove content-type for FormData to let fetch set it with boundary
    const headers = Object.fromEntries(request.headers.entries())
    delete headers['content-length'] // Remove content-length as it will be recalculated
    if (contentType.includes('multipart/form-data')) {
      delete headers['content-type'] // Let fetch set this with the correct boundary
    }
    headers['host'] = new URL(API_BASE_URL).host
    
    const response = await fetch(url, {
      method: 'POST',
      headers: headers,
      body: body,
    })
    
    const data = await response.text()
    
    console.log('Proxy response status:', response.status)
    
    return new NextResponse(data, {
      status: response.status,
      headers: {
        'Content-Type': response.headers.get('Content-Type') || 'application/json',
      },
    })
  } catch (error) {
    console.error('Proxy POST error:', error)
    return new NextResponse(JSON.stringify({ 
      error: 'Proxy failed', 
      details: error instanceof Error ? error.message : 'Unknown error' 
    }), {
      status: 500,
      headers: { 'Content-Type': 'application/json' },
    })
  }
}

export async function PUT(
  request: NextRequest,
  { params }: { params: Promise<{ path: string[] }> }
) {
  if (PROXY_DISABLED) {
    return new NextResponse(
      JSON.stringify({ 
        error: 'API proxy is disabled', 
        message: 'Please use direct API calls with NEXT_PUBLIC_API_URL' 
      }), 
      {
        status: 501,
        headers: { 'Content-Type': 'application/json' },
      }
    )
  }
  const { path } = await params
  const pathString = path.join('/')
  const API_BASE_URL = process.env.API_INTERNAL_URL || 'http://api:8000'
  const url = `${API_BASE_URL}/api/v1/${pathString}${request.nextUrl.search}`
  
  const body = await request.text()
  
  const response = await fetch(url, {
    method: 'PUT',
    headers: {
      ...Object.fromEntries(request.headers.entries()),
      'host': new URL(API_BASE_URL).host,
    },
    body: body,
  })
  
  const data = await response.text()
  
  return new NextResponse(data, {
    status: response.status,
    headers: {
      'Content-Type': response.headers.get('Content-Type') || 'application/json',
    },
  })
}

export async function DELETE(
  request: NextRequest,
  { params }: { params: Promise<{ path: string[] }> }
) {
  if (PROXY_DISABLED) {
    return new NextResponse(
      JSON.stringify({ 
        error: 'API proxy is disabled', 
        message: 'Please use direct API calls with NEXT_PUBLIC_API_URL' 
      }), 
      {
        status: 501,
        headers: { 'Content-Type': 'application/json' },
      }
    )
  }
  const { path } = await params
  const pathString = path.join('/')
  const API_BASE_URL = process.env.API_INTERNAL_URL || 'http://api:8000'
  const url = `${API_BASE_URL}/api/v1/${pathString}${request.nextUrl.search}`
  
  const response = await fetch(url, {
    method: 'DELETE',
    headers: {
      ...Object.fromEntries(request.headers.entries()),
      'host': new URL(API_BASE_URL).host,
    },
  })
  
  const data = await response.text()
  
  return new NextResponse(data, {
    status: response.status,
    headers: {
      'Content-Type': response.headers.get('Content-Type') || 'application/json',
    },
  })
}

export async function OPTIONS() {
  if (PROXY_DISABLED) {
    return new NextResponse(
      JSON.stringify({ 
        error: 'API proxy is disabled', 
        message: 'Please use direct API calls with NEXT_PUBLIC_API_URL' 
      }), 
      {
        status: 501,
        headers: { 'Content-Type': 'application/json' },
      }
    )
  }
  // Handle CORS preflight requests
  return new NextResponse(null, {
    status: 200,
    headers: {
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type, Authorization',
      'Access-Control-Max-Age': '86400',
    },
  })
}