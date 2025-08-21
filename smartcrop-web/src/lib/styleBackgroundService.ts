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
   * Remove white background from styled images by preserving only dark line art
   * This approach focuses on keeping the line art rather than removing white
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
        
        // NEW APPROACH: Preserve only dark pixels (line art)
        // This inverts our logic - instead of removing white, we keep dark
        const darkThreshold = 180; // Pixels darker than this are considered line art
        const edgeThreshold = 220; // Pixels between dark and edge might be anti-aliasing
        
        // First pass: Mark pixels to keep
        const pixelsToKeep = new Uint8Array(data.length / 4);
        
        for (let i = 0; i < data.length; i += 4) {
          const r = data[i];
          const g = data[i + 1];
          const b = data[i + 2];
          const alpha = data[i + 3];
          const pixelIndex = i / 4;
          
          // Calculate pixel darkness
          const brightness = (r + g + b) / 3;
          
          // Determine if this is line art
          if (brightness < darkThreshold) {
            // Definitely line art - keep it
            pixelsToKeep[pixelIndex] = 1;
          } else if (brightness < edgeThreshold) {
            // Might be anti-aliasing on edges - check neighbors
            pixelsToKeep[pixelIndex] = 2; // Mark for edge checking
          } else {
            // Too bright - definitely background
            pixelsToKeep[pixelIndex] = 0;
          }
        }
        
        // Second pass: Check edge pixels (marked as 2)
        const width = canvas.width;
        const height = canvas.height;
        
        for (let y = 0; y < height; y++) {
          for (let x = 0; x < width; x++) {
            const idx = y * width + x;
            
            if (pixelsToKeep[idx] === 2) {
              // Check if any neighbor is definitely line art
              let hasLineArtNeighbor = false;
              
              for (let dy = -1; dy <= 1; dy++) {
                for (let dx = -1; dx <= 1; dx++) {
                  if (dx === 0 && dy === 0) continue;
                  
                  const nx = x + dx;
                  const ny = y + dy;
                  
                  if (nx >= 0 && nx < width && ny >= 0 && ny < height) {
                    const nIdx = ny * width + nx;
                    if (pixelsToKeep[nIdx] === 1) {
                      hasLineArtNeighbor = true;
                      break;
                    }
                  }
                }
                if (hasLineArtNeighbor) break;
              }
              
              // Keep edge pixel only if it's connected to line art
              pixelsToKeep[idx] = hasLineArtNeighbor ? 1 : 0;
            }
          }
        }
        
        // Third pass: Apply the mask with smooth alpha transitions
        for (let i = 0; i < data.length; i += 4) {
          const pixelIndex = i / 4;
          
          if (pixelsToKeep[pixelIndex] === 0) {
            // Make background completely transparent
            data[i + 3] = 0;
          } else {
            // Keep line art, but adjust alpha based on darkness
            const brightness = (data[i] + data[i + 1] + data[i + 2]) / 3;
            
            if (brightness < darkThreshold) {
              // Full opacity for dark pixels
              data[i + 3] = data[i + 3];
            } else {
              // Smooth fade for edge pixels
              const fadeRange = edgeThreshold - darkThreshold;
              const fadeFactor = 1 - ((brightness - darkThreshold) / fadeRange);
              data[i + 3] = Math.floor(data[i + 3] * fadeFactor);
            }
          }
        }
        
        // Fourth pass: Remove isolated pixels (noise removal)
        const cleanedData = new Uint8ClampedArray(data);
        
        for (let y = 1; y < height - 1; y++) {
          for (let x = 1; x < width - 1; x++) {
            const idx = (y * width + x) * 4;
            
            if (data[idx + 3] > 0) { // If pixel is not transparent
              // Count non-transparent neighbors
              let neighbors = 0;
              
              for (let dy = -1; dy <= 1; dy++) {
                for (let dx = -1; dx <= 1; dx++) {
                  if (dx === 0 && dy === 0) continue;
                  
                  const nIdx = ((y + dy) * width + (x + dx)) * 4;
                  if (data[nIdx + 3] > 0) {
                    neighbors++;
                  }
                }
              }
              
              // Remove isolated pixels (less than 2 neighbors)
              if (neighbors < 2) {
                cleanedData[idx + 3] = 0;
              }
            }
          }
        }
        
        // Put the cleaned image data back
        const cleanedImageData = new ImageData(cleanedData, canvas.width, canvas.height);
        ctx.putImageData(cleanedImageData, 0, 0);
        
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
      offsetX: 0,
      offsetY: 0,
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
    
    // Position center more to the left and slightly lower
    const centerX = width * 0.55;  // 55% from left (moved left)
    const centerY = height * 0.75; // 75% from top (slightly lower)
    
    // Create multiple soft layers for watercolor effect with lower opacity for softer look
    const layers = [
      { scale: 1.4, opacity: 0.08, offsetX: -60, offsetY: -50 },
      { scale: 1.3, opacity: 0.10, offsetX: -45, offsetY: -40 },
      { scale: 1.2, opacity: 0.12, offsetX: -30, offsetY: -30 },
      { scale: 1.1, opacity: 0.14, offsetX: -15, offsetY: -20 },
      { scale: 1.0, opacity: 0.16, offsetX: 0, offsetY: -10 },
      { scale: 0.9, opacity: 0.18, offsetX: 15, offsetY: 0 },
      { scale: 0.8, opacity: 0.20, offsetX: 30, offsetY: 10 },
      { scale: 0.7, opacity: 0.22, offsetX: 45, offsetY: 20 },
    ];
    
    // Draw multiple soft layers
    layers.forEach((layer, layerIndex) => {
      const layerRadius = Math.min(width, height) * 0.5 * layer.scale * shadowConfig.scale;  // Increased from 0.35 to 0.5
      const layerCenterX = centerX + layer.offsetX;
      const layerCenterY = centerY + layer.offsetY;
      
      // Create very soft gradient for each layer
      const gradient = ctx.createRadialGradient(
        layerCenterX, layerCenterY, 0,
        layerCenterX - layerRadius * 0.3, layerCenterY - layerRadius * 0.3, layerRadius * 1.5
      );
      
      // Very soft watercolor-like transitions
      gradient.addColorStop(0, `rgba(160, 160, 160, ${layer.opacity})`);
      gradient.addColorStop(0.15, `rgba(165, 165, 165, ${layer.opacity * 0.85})`);
      gradient.addColorStop(0.3, `rgba(170, 170, 170, ${layer.opacity * 0.7})`);
      gradient.addColorStop(0.45, `rgba(175, 175, 175, ${layer.opacity * 0.55})`);
      gradient.addColorStop(0.6, `rgba(180, 180, 180, ${layer.opacity * 0.4})`);
      gradient.addColorStop(0.75, `rgba(185, 185, 185, ${layer.opacity * 0.25})`);
      gradient.addColorStop(0.9, `rgba(190, 190, 190, ${layer.opacity * 0.1})`);
      gradient.addColorStop(1, 'rgba(195, 195, 195, 0)');
      
      ctx.fillStyle = gradient;
      ctx.globalAlpha = 1.0;
      
      // Create irregular organic shape for each layer
      ctx.beginPath();
      
      const points = 16; // More points for smoother curves
      const angleStep = (Math.PI * 2) / points;
      
      for (let i = 0; i <= points; i++) {
        const angle = i * angleStep;
        
        // Complex variations for organic watercolor shape
        const noise1 = Math.sin(angle * 2 + layerIndex) * 0.1;
        const noise2 = Math.cos(angle * 3 - layerIndex * 0.5) * 0.08;
        const noise3 = Math.sin(angle * 5 + layerIndex * 0.3) * 0.05;
        const variation = noise1 + noise2 + noise3;
        
        // Asymmetric stretch toward top-left
        const stretchAngle = angle - Math.PI * 0.75; // -135 degrees (top-left)
        const stretchFactor = 1 + 0.4 * Math.max(0, Math.cos(stretchAngle));
        
        const radiusVariation = layerRadius * (1 + variation) * stretchFactor;
        const x = layerCenterX + Math.cos(angle) * radiusVariation;
        const y = layerCenterY + Math.sin(angle) * radiusVariation;
        
        if (i === 0) {
          ctx.moveTo(x, y);
        } else {
          // Smooth cubic curves for very soft edges
          const prevAngle = (i - 1) * angleStep;
          const nextAngle = angle;
          const midAngle = (prevAngle + nextAngle) / 2;
          
          const cp1Radius = layerRadius * (1 + Math.sin(midAngle * 4) * 0.1) * stretchFactor;
          const cp1x = layerCenterX + Math.cos(midAngle) * cp1Radius * 1.2;
          const cp1y = layerCenterY + Math.sin(midAngle) * cp1Radius * 1.2;
          
          ctx.quadraticCurveTo(cp1x, cp1y, x, y);
        }
      }
      
      ctx.closePath();
      
      // Apply stronger blur for watercolor-like soft edges
      ctx.filter = `blur(${12 + layerIndex * 3}px)`;
      ctx.fill();
      ctx.filter = 'none';
      
      console.log(`[Shadow Debug] Layer ${layerIndex + 1} rendered with opacity ${layer.opacity}`);
    });
    
    // Add final ambient layer for overall softness (larger coverage)
    const ambientGradient = ctx.createRadialGradient(
      centerX - width * 0.2, centerY - height * 0.15, 0,
      centerX + width * 0.1, centerY, Math.min(width, height) * 0.7
    );
    ambientGradient.addColorStop(0, 'rgba(150, 150, 150, 0.08)');
    ambientGradient.addColorStop(0.5, 'rgba(160, 160, 160, 0.05)');
    ambientGradient.addColorStop(1, 'rgba(170, 170, 170, 0)');
    
    ctx.fillStyle = ambientGradient;
    ctx.globalAlpha = 1.0;
    ctx.fillRect(0, 0, width, height);
    
    ctx.restore();
    console.log('[Shadow Debug] Shadow blob rendering complete - all layers applied');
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