import Script from 'next/script'
import Link from 'next/link'
import { ChevronRight } from 'lucide-react'

export interface BreadcrumbItem {
  name: string
  url?: string
}

interface BreadcrumbsProps {
  items: BreadcrumbItem[]
  className?: string
}

export function Breadcrumbs({ items, className = '' }: BreadcrumbsProps) {
  // Generate structured data for breadcrumbs
  const structuredData = {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    "itemListElement": items.map((item, index) => ({
      "@type": "ListItem",
      "position": index + 1,
      "name": item.name,
      "item": item.url ? `https://smartycrop.com${item.url}` : undefined
    }))
  }

  return (
    <>
      <Script
        id="breadcrumb-schema"
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify(structuredData)
        }}
      />
      <nav 
        aria-label="Breadcrumb"
        className={`flex items-center space-x-1 text-sm text-gray-500 ${className}`}
      >
        <Link 
          href="/"
          className="hover:text-gray-700 transition-colors"
          aria-label="Home"
        >
          Home
        </Link>
        {items.map((item, index) => (
          <div key={index} className="flex items-center space-x-1">
            <ChevronRight className="w-4 h-4 text-gray-400" />
            {item.url ? (
              <Link 
                href={item.url}
                className="hover:text-gray-700 transition-colors"
              >
                {item.name}
              </Link>
            ) : (
              <span className="text-gray-700 font-medium">{item.name}</span>
            )}
          </div>
        ))}
      </nav>
    </>
  )
}