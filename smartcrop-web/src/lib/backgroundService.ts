/**
 * Simple background service that applies backgrounds to transparent images
 * without going through the complex job creation process
 */

export interface BackgroundConfig {
  type: 'transparent' | 'color' | 'gradient' | 'pattern' | 'image'
  value?: string
  gradientStart?: string
  gradientEnd?: string
  gradientDirection?: 'vertical' | 'horizontal' | 'diagonal'
  patternType?: 'stripes' | 'dots' | 'grid'
  patternColor?: string
  patternSize?: number
  backgroundImage?: File | string
}

export class BackgroundService {
  /**
   * Apply a background to a transparent image directly on the client side
   * This avoids the complexity of the backend job system
   */
  static async applyBackgroundClient(
    imageUrl: string,
    backgroundConfig: BackgroundConfig
  ): Promise<string> {
    return new Promise((resolve, reject) => {
      const canvas = document.createElement('canvas')
      const ctx = canvas.getContext('2d')
      if (!ctx) {
        reject(new Error('Failed to get canvas context'))
        return
      }

      const img = new Image()
      img.crossOrigin = 'anonymous' // Enable CORS
      
      img.onload = () => {
        // Set canvas size to match image
        canvas.width = img.width
        canvas.height = img.height

        // Function to draw the background and foreground
        const drawBackground = () => {
          // Apply background based on type
          switch (backgroundConfig.type) {
            case 'transparent':
              // Do nothing - keep transparent
              break
              
            case 'color':
              ctx.fillStyle = backgroundConfig.value || '#FFFFFF'
              ctx.fillRect(0, 0, canvas.width, canvas.height)
              break
              
            case 'gradient':
              const gradient = backgroundConfig.gradientDirection === 'horizontal'
                ? ctx.createLinearGradient(0, 0, canvas.width, 0)
                : backgroundConfig.gradientDirection === 'diagonal'
                ? ctx.createLinearGradient(0, 0, canvas.width, canvas.height)
                : ctx.createLinearGradient(0, 0, 0, canvas.height)
                
              gradient.addColorStop(0, backgroundConfig.gradientStart || '#FF0000')
              gradient.addColorStop(1, backgroundConfig.gradientEnd || '#0000FF')
              ctx.fillStyle = gradient
              ctx.fillRect(0, 0, canvas.width, canvas.height)
              break
              
            case 'pattern':
              // Simple pattern implementation
              ctx.fillStyle = '#FFFFFF'
              ctx.fillRect(0, 0, canvas.width, canvas.height)
              
              ctx.fillStyle = backgroundConfig.patternColor || '#E0E0E0'
              const size = backgroundConfig.patternSize || 20
              
              if (backgroundConfig.patternType === 'stripes') {
                for (let i = 0; i < canvas.width + canvas.height; i += size * 2) {
                  ctx.save()
                  ctx.translate(0, 0)
                  ctx.rotate(-Math.PI / 4)
                  ctx.fillRect(i, -canvas.height, size, canvas.height * 3)
                  ctx.restore()
                }
              } else if (backgroundConfig.patternType === 'dots') {
                for (let x = 0; x < canvas.width; x += size) {
                  for (let y = 0; y < canvas.height; y += size) {
                    ctx.beginPath()
                    ctx.arc(x + size/2, y + size/2, size/4, 0, Math.PI * 2)
                    ctx.fill()
                  }
                }
              } else if (backgroundConfig.patternType === 'grid') {
                for (let x = 0; x < canvas.width; x += size) {
                  ctx.fillRect(x, 0, 1, canvas.height)
                }
                for (let y = 0; y < canvas.height; y += size) {
                  ctx.fillRect(0, y, canvas.width, 1)
                }
              }
              break
              
            case 'image':
              // Image background will be handled after loading
              break
          }

          // Draw the original image on top
          ctx.drawImage(img, 0, 0)
        }

        // Handle image background if specified
        if (backgroundConfig.type === 'image' && backgroundConfig.backgroundImage) {
          const bgImg = new Image()
          bgImg.crossOrigin = 'anonymous'
          
          bgImg.onload = () => {
            // Draw background image to cover entire canvas
            ctx.drawImage(bgImg, 0, 0, canvas.width, canvas.height)
            // Draw the original image on top
            ctx.drawImage(img, 0, 0)

            // Convert to blob URL
            canvas.toBlob((blob) => {
              if (blob) {
                const url = URL.createObjectURL(blob)
                resolve(url)
              } else {
                reject(new Error('Failed to create blob'))
              }
            }, 'image/png')
          }

          bgImg.onerror = () => {
            reject(new Error('Failed to load background image'))
          }

          // Load the background image
          if (typeof backgroundConfig.backgroundImage === 'string') {
            bgImg.src = backgroundConfig.backgroundImage
          } else {
            // If it's a File object, create object URL
            bgImg.src = URL.createObjectURL(backgroundConfig.backgroundImage)
          }
        } else {
          // For non-image backgrounds, draw and convert immediately
          drawBackground()
          
          // Convert to blob URL
          canvas.toBlob((blob) => {
            if (blob) {
              const url = URL.createObjectURL(blob)
              resolve(url)
            } else {
              reject(new Error('Failed to create blob'))
            }
          }, 'image/png')
        }
      }

      img.onerror = () => {
        reject(new Error('Failed to load image'))
      }

      img.src = imageUrl
    })
  }

  /**
   * Download an image with proper filename
   */
  static async downloadImage(url: string, filename: string) {
    try {
      const response = await fetch(url)
      const blob = await response.blob()
      const downloadUrl = URL.createObjectURL(blob)
      
      const link = document.createElement('a')
      link.href = downloadUrl
      link.download = filename
      link.style.display = 'none'
      document.body.appendChild(link)
      link.click()
      
      setTimeout(() => {
        document.body.removeChild(link)
        URL.revokeObjectURL(downloadUrl)
      }, 100)
    } catch (error) {
      console.error('Download failed:', error)
      throw error
    }
  }
}