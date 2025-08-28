'use client'

import Image, { ImageProps } from 'next/image'
import { useState } from 'react'

interface OptimizedImageProps extends Omit<ImageProps, 'src'> {
  src: string
  fallbackSrc?: string
}

/**
 * OptimizedImage component that automatically uses WebP with fallback
 * If a WebP version exists, it will be used. Otherwise, falls back to original format.
 */
export function OptimizedImage({ src, fallbackSrc, alt, ...props }: OptimizedImageProps) {
  const [imgSrc, setImgSrc] = useState(() => {
    // If src already ends with .webp, use it as is
    if (src.endsWith('.webp')) return src
    
    // Try to use WebP version by replacing extension
    const webpSrc = src.replace(/\.(jpg|jpeg|png)$/i, '.webp')
    return webpSrc
  })
  
  const handleError = () => {
    // If WebP fails, fall back to original source or fallbackSrc
    if (!imgSrc.endsWith('.webp')) return
    
    const originalSrc = fallbackSrc || src
    setImgSrc(originalSrc)
  }
  
  return (
    <Image
      {...props}
      src={imgSrc}
      alt={alt}
      onError={handleError}
    />
  )
}