export const organizationSchema = {
  "@context": "https://schema.org",
  "@type": "Organization",
  "name": "SmartyCrop",
  "url": "https://smartycrop.com",
  "logo": "https://smartycrop.com/logo.svg",
  "description": "Professional AI-powered image processing tools for background removal, icon extraction, and object segmentation.",
  "sameAs": [
    "https://twitter.com/smartycrop",
    "https://facebook.com/smartycrop",
    "https://linkedin.com/company/smartycrop"
  ]
}

export const websiteSchema = {
  "@context": "https://schema.org",
  "@type": "WebSite",
  "name": "SmartyCrop",
  "url": "https://smartycrop.com",
  "potentialAction": {
    "@type": "SearchAction",
    "target": {
      "@type": "EntryPoint",
      "urlTemplate": "https://smartycrop.com/search?q={search_term_string}"
    },
    "query-input": "required name=search_term_string"
  }
}

export const softwareApplicationSchema = {
  "@context": "https://schema.org",
  "@type": "SoftwareApplication",
  "name": "SmartyCrop Background Remover",
  "applicationCategory": "DesignApplication",
  "operatingSystem": "Web Browser",
  "offers": {
    "@type": "Offer",
    "price": "0",
    "priceCurrency": "USD"
  },
  "aggregateRating": {
    "@type": "AggregateRating",
    "ratingValue": "4.8",
    "ratingCount": "2451"
  }
}

export function createBlogPostSchema(post: {
  title: string
  description: string
  author: string
  datePublished: string
  dateModified: string
  image?: string
  url: string
}) {
  return {
    "@context": "https://schema.org",
    "@type": "BlogPosting",
    "headline": post.title,
    "description": post.description,
    "author": {
      "@type": "Person",
      "name": post.author
    },
    "datePublished": post.datePublished,
    "dateModified": post.dateModified,
    "image": post.image || "https://smartycrop.com/blog-default.jpg",
    "mainEntityOfPage": {
      "@type": "WebPage",
      "@id": post.url
    },
    "publisher": {
      "@type": "Organization",
      "name": "SmartyCrop",
      "logo": {
        "@type": "ImageObject",
        "url": "https://smartycrop.com/logo.svg"
      }
    }
  }
}

export function createFAQSchema(faqs: Array<{ question: string; answer: string }>) {
  return {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    "mainEntity": faqs.map(faq => ({
      "@type": "Question",
      "name": faq.question,
      "acceptedAnswer": {
        "@type": "Answer",
        "text": faq.answer
      }
    }))
  }
}

export function createHowToSchema(steps: Array<{ name: string; text: string; image?: string }>) {
  return {
    "@context": "https://schema.org",
    "@type": "HowTo",
    "name": "How to Remove Background from Images",
    "description": "Step-by-step guide to remove backgrounds from images using SmartyCrop AI",
    "step": steps.map((step, index) => ({
      "@type": "HowToStep",
      "position": index + 1,
      "name": step.name,
      "text": step.text,
      "image": step.image
    }))
  }
}