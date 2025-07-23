import { NextRequest } from 'next/server'

export async function GET(
  request: NextRequest,
  props: { params: Promise<{ type: string }> }
) {
  const params = await props.params
  const { type } = params
  const searchParams = request.nextUrl.searchParams
  const width = searchParams.get('w') || '600'
  const height = searchParams.get('h') || '400'
  
  // Define colors for different placeholder types
  const placeholderConfigs: Record<string, { bg: string; text: string; label: string }> = {
    'icon-before': { bg: '4B5563', text: 'E5E7EB', label: 'Icon Grid' },
    'icon-after': { bg: '6366F1', text: 'FFFFFF', label: 'Extracted Icons' },
    'portrait-before': { bg: '6B7280', text: 'F3F4F6', label: 'Portrait with BG' },
    'portrait-after': { bg: '8B5CF6', text: 'FFFFFF', label: 'Portrait Removed' },
    'object-before': { bg: '9CA3AF', text: 'F9FAFB', label: 'Object in Scene' },
    'object-after': { bg: 'EC4899', text: 'FFFFFF', label: 'Object Extracted' },
  }
  
  const config = placeholderConfigs[type] || { bg: 'D1D5DB', text: '374151', label: 'Demo' }
  
  // Create SVG placeholder
  const svg = `
    <svg width="${width}" height="${height}" xmlns="http://www.w3.org/2000/svg">
      <rect width="${width}" height="${height}" fill="#${config.bg}"/>
      <text x="50%" y="50%" font-family="Inter, sans-serif" font-size="24" fill="#${config.text}" text-anchor="middle" dy=".3em">
        ${config.label}
      </text>
    </svg>
  `
  
  return new Response(svg, {
    headers: {
      'Content-Type': 'image/svg+xml',
      'Cache-Control': 'public, max-age=31536000, immutable',
    },
  })
}