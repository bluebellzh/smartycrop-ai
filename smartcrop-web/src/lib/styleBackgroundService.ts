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
      color: '#E5E5E5',
      opacity: 0.6,
      blur: 80,
      offsetX: 0,
      offsetY: 20,
      scale: 0.9,
    };

    // First, fill with white background
    ctx.fillStyle = '#FFFFFF';
    ctx.fillRect(0, 0, width, height);

    // Create organic blob shape using bezier curves
    ctx.save();
    
    // Calculate center and apply transformations
    const centerX = width / 2 + shadowConfig.offsetX;
    const centerY = height / 2 + shadowConfig.offsetY;
    const radius = Math.min(width, height) * 0.35 * shadowConfig.scale;
    
    // Set shadow properties
    ctx.shadowColor = shadowConfig.color;
    ctx.shadowBlur = shadowConfig.blur;
    ctx.globalAlpha = shadowConfig.opacity;
    
    // Create organic blob path
    ctx.beginPath();
    
    // Generate organic blob using multiple control points
    const points = 8;
    const angleStep = (Math.PI * 2) / points;
    
    for (let i = 0; i <= points; i++) {
      const angle = i * angleStep;
      
      // Add some randomness for organic feel
      const radiusVariation = radius * (0.8 + Math.random() * 0.4);
      const x = centerX + Math.cos(angle) * radiusVariation;
      const y = centerY + Math.sin(angle) * radiusVariation;
      
      if (i === 0) {
        ctx.moveTo(x, y);
      } else {
        // Use quadratic curves for smoother blob
        const cp1x = centerX + Math.cos(angle - angleStep / 2) * radius * 1.2;
        const cp1y = centerY + Math.sin(angle - angleStep / 2) * radius * 1.2;
        ctx.quadraticCurveTo(cp1x, cp1y, x, y);
      }
    }
    
    ctx.closePath();
    ctx.fillStyle = shadowConfig.color;
    ctx.fill();
    
    ctx.restore();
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
              // Simplified shadow for preview
              ctx.fillStyle = '#FFFFFF';
              ctx.fillRect(0, 0, size, size);
              ctx.save();
              ctx.globalAlpha = 0.3;
              ctx.fillStyle = backgroundOption.shadowConfig?.color || '#E5E5E5';
              ctx.beginPath();
              ctx.arc(size/2, size/2 + 10, size * 0.3, 0, Math.PI * 2);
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