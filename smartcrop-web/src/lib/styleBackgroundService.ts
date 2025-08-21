/**
 * Extended background service for style results with artistic shadow blobs
 * Includes smart white background removal for styled images
 */

import { BackgroundOption } from '@/components/styles/StyleBackgroundSelector';

export class StyleBackgroundService {
  /**
   * Fetch image as blob to bypass CORS restrictions
   */
  private static async fetchImageAsBlob(imageUrl: string): Promise<string> {
    try {
      // Build full URL if it's a relative path
      let fullUrl = imageUrl;
      if (imageUrl.startsWith('/api/')) {
        const apiBase = process.env.NEXT_PUBLIC_API_URL?.replace('/api/v1', '') || 'http://localhost:8000';
        fullUrl = `${apiBase}${imageUrl}`;
      }
      
      // For backend URLs, we need to ensure we have the token
      const headers: HeadersInit = {
        'Accept': 'image/*',
      };
      const token = typeof window !== 'undefined' ? localStorage.getItem('access_token') : null;
      
      if (token && (fullUrl.includes('localhost:8000') || fullUrl.includes('/api/'))) {
        headers['Authorization'] = `Bearer ${token}`;
      }
      
      const response = await fetch(fullUrl, {
        headers,
        mode: 'cors',
        credentials: 'omit', // Don't send credentials for image fetching
        cache: 'no-cache'
      });
      
      if (!response.ok) {
        throw new Error(`Failed to fetch image: ${response.status} ${response.statusText}`);
      }
      
      const blob = await response.blob();
      return URL.createObjectURL(blob);
    } catch (error) {
      console.error('Error fetching image as blob:', error);
      // If CORS fails, try using the image directly without fetching as blob
      // This works if the server sends proper CORS headers
      return imageUrl;
    }
  }

  /**
   * Remove white background from styled images
   * This is needed because Runware API outputs with white background
   */
  static async removeWhiteBackground(imageUrl: string): Promise<string> {
    // First, ensure we have a blob URL to avoid CORS issues
    let workingUrl = imageUrl;
    
    if (!imageUrl.startsWith('blob:') && !imageUrl.startsWith('data:')) {
      try {
        workingUrl = await this.fetchImageAsBlob(imageUrl);
      } catch (error) {
        console.error('Failed to fetch image as blob, using original URL:', error);
        // Use the original URL as fallback
        workingUrl = imageUrl;
      }
    }

    return new Promise((resolve, reject) => {
      const canvas = document.createElement('canvas');
      const ctx = canvas.getContext('2d');
      if (!ctx) {
        reject(new Error('Failed to get canvas context'));
        return;
      }

      const img = new Image();
      img.crossOrigin = 'anonymous'; // Enable CORS for the image
      
      img.onload = () => {
        canvas.width = img.width;
        canvas.height = img.height;
        
        // Draw image
        ctx.drawImage(img, 0, 0);
        
        // Get image data
        const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height);
        const data = imageData.data;
        
        // Remove white background
        // Threshold for white detection (adjust if needed)
        const whiteThreshold = 250; // RGB values above this are considered white
        
        for (let i = 0; i < data.length; i += 4) {
          const r = data[i];
          const g = data[i + 1];
          const b = data[i + 2];
          
          // Check if pixel is white or near-white
          if (r > whiteThreshold && g > whiteThreshold && b > whiteThreshold) {
            // Make it transparent
            data[i + 3] = 0;
          } else if (r > 240 && g > 240 && b > 240) {
            // For near-white pixels, reduce opacity based on how white they are
            const whiteness = (r + g + b) / 3;
            const opacity = Math.max(0, 255 - whiteness);
            data[i + 3] = Math.min(data[i + 3], opacity);
          }
        }
        
        // Put the modified image data back
        ctx.putImageData(imageData, 0, 0);
        
        // Convert to blob URL
        canvas.toBlob((blob) => {
          if (blob) {
            const url = URL.createObjectURL(blob);
            resolve(url);
          } else {
            reject(new Error('Failed to create blob'));
          }
        }, 'image/png');
        
        // Clean up the working URL if it's a blob we created
        if (workingUrl !== imageUrl && workingUrl.startsWith('blob:')) {
          URL.revokeObjectURL(workingUrl);
        }
      };

      img.onerror = () => {
        // Clean up the working URL if it's a blob we created
        if (workingUrl !== imageUrl && workingUrl.startsWith('blob:')) {
          URL.revokeObjectURL(workingUrl);
        }
        reject(new Error('Failed to load image'));
      };

      img.src = workingUrl;
    });
  }

  /**
   * Apply an artistic background to a style result image
   * Now includes automatic white background removal
   */
  static async applyBackground(
    imageUrl: string,
    backgroundOption: BackgroundOption
  ): Promise<string> {
    return new Promise(async (resolve, reject) => {
      try {
        // Remove white background from the styled image
        const transparentImageUrl = await this.removeWhiteBackground(imageUrl);
        
        const canvas = document.createElement('canvas');
        const ctx = canvas.getContext('2d');
        if (!ctx) {
          reject(new Error('Failed to get canvas context'));
          return;
        }

        const img = new Image();
        img.crossOrigin = 'anonymous'; // Enable CORS for the image
        
        img.onload = () => {
          // Set canvas size to match image (1024x1024 for style results)
          canvas.width = img.width;
          canvas.height = img.height;

          // Clear canvas
          ctx.clearRect(0, 0, canvas.width, canvas.height);

          // Apply background based on type
          switch (backgroundOption.type) {
            case 'shadow-blob':
              // First fill with white background
              ctx.fillStyle = '#FFFFFF';
              ctx.fillRect(0, 0, canvas.width, canvas.height);
              // Then draw the shadow on top
              this.applyShadowBlob(ctx, canvas.width, canvas.height, backgroundOption.shadowConfig);
              break;
              
            case 'morandi-solid':
              ctx.fillStyle = backgroundOption.value || '#FFFFFF';
              ctx.fillRect(0, 0, canvas.width, canvas.height);
              break;
              
            case 'morandi-gradient':
              if (backgroundOption.gradient) {
                this.applyGradient(ctx, canvas.width, canvas.height, backgroundOption.gradient);
              }
              break;
              
            case 'white':
              ctx.fillStyle = '#FFFFFF';
              ctx.fillRect(0, 0, canvas.width, canvas.height);
              break;
              
            case 'transparent':
              // Do nothing - keep transparent
              break;
          }

          // Draw the transparent image on top
          ctx.drawImage(img, 0, 0);

          // Cleanup temporary URL
          URL.revokeObjectURL(transparentImageUrl);

          // Convert to blob URL
          canvas.toBlob((blob) => {
            if (blob) {
              const url = URL.createObjectURL(blob);
              resolve(url);
            } else {
              reject(new Error('Failed to create blob'));
            }
          }, 'image/png', 0.95);
        };

        img.onerror = () => {
          URL.revokeObjectURL(transparentImageUrl);
          reject(new Error('Failed to load transparent image'));
        };

        img.src = transparentImageUrl;
      } catch (error) {
        reject(error);
      }
    });
  }

  /**
   * Apply an artistic shadow blob effect
   */
  private static applyShadowBlob(
    ctx: CanvasRenderingContext2D,
    width: number,
    height: number,
    config?: {
      color: string;
      opacity: number;
      blur: number;
      offsetX: number;
      offsetY: number;
      scale: number;
    }
  ) {
    const shadowConfig = config || {
      color: '#AAAAAA',
      opacity: 0.7,
      blur: 40,
      offsetX: 0,  // No additional offset needed
      offsetY: 0,  // No additional offset needed
      scale: 0.8,
    };

    console.log('[Shadow Debug] Starting shadow blob rendering', {
      canvasSize: { width, height },
      shadowConfig
    });

    // DO NOT fill with white - keep canvas transparent
    // The white background should be drawn BEFORE calling this function
    // This function ONLY draws the shadow
    
    ctx.save();
    
    // Position center in bottom-right area (but keep it within canvas)
    const centerX = width * 0.65;  // 65% from left
    const centerY = height * 0.65; // 65% from top
    const radius = Math.min(width, height) * 0.3 * shadowConfig.scale;
    
    console.log('[Shadow Debug] Shadow position calculated:', {
      centerX,
      centerY,
      radius,
      boundsLeft: centerX - radius,
      boundsRight: centerX + radius,
      boundsTop: centerY - radius,
      boundsBottom: centerY + radius
    });
    
    // Create simple visible gradient first to test
    const gradient = ctx.createRadialGradient(
      centerX, centerY, 0,
      centerX, centerY, radius
    );
    // Use solid colors first to ensure visibility
    gradient.addColorStop(0, 'rgba(100, 100, 100, 0.8)');  // Dark center
    gradient.addColorStop(0.3, 'rgba(130, 130, 130, 0.6)');
    gradient.addColorStop(0.6, 'rgba(160, 160, 160, 0.4)');
    gradient.addColorStop(0.9, 'rgba(190, 190, 190, 0.2)');
    gradient.addColorStop(1, 'rgba(200, 200, 200, 0)');
    
    console.log('[Shadow Debug] Simple gradient created from center', {
      center: { x: centerX, y: centerY },
      radius: radius
    });
    
    ctx.fillStyle = gradient;
    ctx.globalAlpha = 1.0; // Full opacity to test
    console.log('[Shadow Debug] Setting globalAlpha to: 1.0 (full)');
    
    // Create irregular watercolor blob path
    ctx.beginPath();
    console.log('[Shadow Debug] Starting path for shadow blob');
    
    const points = 12;
    const angleStep = (Math.PI * 2) / points;
    
    const pathPoints = [];
    for (let i = 0; i <= points; i++) {
      const angle = i * angleStep;
      
      // Create watercolor-like variations
      const variation = Math.sin(angle * 3) * 0.15 + Math.cos(angle * 5) * 0.1;
      // Stretch toward top-left for directional spread
      const stretchFactor = 1 + 0.3 * Math.cos(angle - Math.PI * 0.75);
      
      const radiusVariation = radius * (1 + variation) * stretchFactor;
      const x = centerX + Math.cos(angle) * radiusVariation;
      const y = centerY + Math.sin(angle) * radiusVariation;
      
      pathPoints.push({ x, y });
      
      if (i === 0) {
        ctx.moveTo(x, y);
        console.log('[Shadow Debug] MoveTo first point:', { x, y });
      } else {
        // Use quadratic curves for smoother watercolor edges
        const cp1x = centerX + Math.cos(angle - angleStep / 2) * radius * 1.1;
        const cp1y = centerY + Math.sin(angle - angleStep / 2) * radius * 1.1;
        ctx.quadraticCurveTo(cp1x, cp1y, x, y);
      }
    }
    
    console.log('[Shadow Debug] Path points created:', pathPoints.length, 'points');
    console.log('[Shadow Debug] First 3 points:', pathPoints.slice(0, 3));
    
    ctx.closePath();
    ctx.fill();
    console.log('[Shadow Debug] Layer 1 filled');
    
    // Skip Layer 2 for now - let's just get Layer 1 working
    console.log('[Shadow Debug] Skipping Layer 2 - focusing on getting Layer 1 visible');
    
    ctx.restore();
    console.log('[Shadow Debug] Shadow blob rendering complete - context restored');
  }

  /**
   * Apply a gradient background
   */
  private static applyGradient(
    ctx: CanvasRenderingContext2D,
    width: number,
    height: number,
    gradient: {
      start: string;
      end: string;
      direction: 'vertical' | 'horizontal' | 'diagonal';
    }
  ) {
    let linearGradient: CanvasGradient;
    
    switch (gradient.direction) {
      case 'horizontal':
        linearGradient = ctx.createLinearGradient(0, 0, width, 0);
        break;
      case 'diagonal':
        linearGradient = ctx.createLinearGradient(0, 0, width, height);
        break;
      case 'vertical':
      default:
        linearGradient = ctx.createLinearGradient(0, 0, 0, height);
        break;
    }
    
    linearGradient.addColorStop(0, gradient.start);
    linearGradient.addColorStop(1, gradient.end);
    
    ctx.fillStyle = linearGradient;
    ctx.fillRect(0, 0, width, height);
  }

  /**
   * Generate a preview thumbnail with background
   */
  static async generatePreview(
    imageUrl: string,
    backgroundOption: BackgroundOption,
    size: number = 200
  ): Promise<string> {
    return new Promise(async (resolve, reject) => {
      try {
        // First remove white background
        const transparentUrl = await this.removeWhiteBackground(imageUrl);
        
        const canvas = document.createElement('canvas');
        const ctx = canvas.getContext('2d');
        if (!ctx) {
          reject(new Error('Failed to get canvas context'));
          return;
        }

        canvas.width = size;
        canvas.height = size;

        const img = new Image();
        img.crossOrigin = 'anonymous'; // Enable CORS for the image
        
        img.onload = () => {
          // Apply background to preview
          switch (backgroundOption.type) {
            case 'shadow-blob':
              // Watercolor shadow for preview
              ctx.fillStyle = '#FFFFFF';
              ctx.fillRect(0, 0, size, size);
              ctx.save();
              
              // Position in bottom-right
              const shadowCenterX = size * 0.65;
              const shadowCenterY = size * 0.65;
              const shadowRadius = size * 0.35;
              
              // Create gradient for watercolor effect
              const shadowGradient = ctx.createRadialGradient(
                shadowCenterX, shadowCenterY, shadowRadius * 0.2,
                shadowCenterX - shadowRadius * 0.3, shadowCenterY - shadowRadius * 0.3, shadowRadius
              );
              shadowGradient.addColorStop(0, 'rgba(200, 200, 200, 0.25)');
              shadowGradient.addColorStop(0.6, 'rgba(220, 220, 220, 0.15)');
              shadowGradient.addColorStop(1, 'rgba(235, 235, 235, 0)');
              
              ctx.globalAlpha = 0.4;
              ctx.fillStyle = shadowGradient;
              ctx.beginPath();
              ctx.ellipse(shadowCenterX, shadowCenterY, shadowRadius, shadowRadius * 0.9, 0, 0, Math.PI * 2);
              ctx.fill();
              ctx.restore();
              break;
              
            case 'morandi-solid':
              ctx.fillStyle = backgroundOption.value || '#FFFFFF';
              ctx.fillRect(0, 0, size, size);
              break;
              
            case 'morandi-gradient':
              if (backgroundOption.gradient) {
                this.applyGradient(ctx, size, size, backgroundOption.gradient);
              }
              break;
              
            case 'white':
              ctx.fillStyle = '#FFFFFF';
              ctx.fillRect(0, 0, size, size);
              break;
          }

          // Draw scaled image
          const scale = Math.min(size / img.width, size / img.height);
          const scaledWidth = img.width * scale;
          const scaledHeight = img.height * scale;
          const x = (size - scaledWidth) / 2;
          const y = (size - scaledHeight) / 2;
          
          ctx.drawImage(img, x, y, scaledWidth, scaledHeight);
          
          // Cleanup
          URL.revokeObjectURL(transparentUrl);

          // Convert to data URL for preview
          resolve(canvas.toDataURL('image/png'));
        };

        img.onerror = () => {
          URL.revokeObjectURL(transparentUrl);
          reject(new Error('Failed to load image for preview'));
        };

        img.src = transparentUrl;
      } catch (error) {
        reject(error);
      }
    });
  }

  /**
   * Download image with background
   */
  static async downloadWithBackground(
    imageUrl: string,
    backgroundOption: BackgroundOption,
    filename: string
  ) {
    try {
      const processedUrl = await this.applyBackground(imageUrl, backgroundOption);
      
      // Create download link
      const link = document.createElement('a');
      link.href = processedUrl;
      link.download = filename;
      link.style.display = 'none';
      document.body.appendChild(link);
      link.click();
      
      // Cleanup
      setTimeout(() => {
        document.body.removeChild(link);
        URL.revokeObjectURL(processedUrl);
      }, 100);
    } catch (error) {
      console.error('Download with background failed:', error);
      throw error;
    }
  }
}