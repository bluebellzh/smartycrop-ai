/**
 * Image Storage Service using IndexedDB for client-side caching
 * Provides automatic caching, offline access, and gallery management
 */

export interface ImageMetadata {
  key: string
  jobId?: string
  styleCode?: string
  styleName?: string
  templateCode?: string
  userId: string
  timestamp: number
  type: 'original' | 'styled' | 'hd' | 'preview' | 'background_removed'
  backgroundOption?: Record<string, unknown>
  url?: string
  size?: number
  width?: number
  height?: number
  model?: string
  prompt?: string
  cost?: number
}

export interface StoredImage {
  key: string
  blob: Blob
  metadata: ImageMetadata
  lastAccessed: number
}

export interface StorageInfo {
  used: number
  quota: number
  imageCount: number
  oldestImage?: Date
  newestImage?: Date
}

class ImageStorageService {
  private dbName = 'smartycrop_images'
  private dbVersion = 1
  private storeName = 'images'
  private metadataStore = 'metadata'
  private db: IDBDatabase | null = null
  private maxStorageSize = 500 * 1024 * 1024 // 500MB limit
  private maxImageAge = 30 * 24 * 60 * 60 * 1000 // 30 days
  
  constructor() {
    this.initDB()
  }

  private async initDB(): Promise<IDBDatabase> {
    return new Promise((resolve, reject) => {
      if (this.db) {
        resolve(this.db)
        return
      }

      const request = indexedDB.open(this.dbName, this.dbVersion)

      request.onerror = () => {
        console.error('Failed to open IndexedDB:', request.error)
        reject(request.error)
      }

      request.onsuccess = () => {
        this.db = request.result
        resolve(this.db)
      }

      request.onupgradeneeded = (event) => {
        const db = (event.target as IDBOpenDBRequest).result

        // Create images store
        if (!db.objectStoreNames.contains(this.storeName)) {
          const imageStore = db.createObjectStore(this.storeName, { keyPath: 'key' })
          imageStore.createIndex('userId', 'metadata.userId', { unique: false })
          imageStore.createIndex('type', 'metadata.type', { unique: false })
          imageStore.createIndex('styleCode', 'metadata.styleCode', { unique: false })
          imageStore.createIndex('timestamp', 'metadata.timestamp', { unique: false })
          imageStore.createIndex('jobId', 'metadata.jobId', { unique: false })
          imageStore.createIndex('lastAccessed', 'lastAccessed', { unique: false })
        }
      }
    })
  }

  /**
   * Generate a unique key for an image
   */
  private generateKey(userId: string, jobId: string, type: string, suffix?: string): string {
    const parts = [userId, jobId, type]
    if (suffix) parts.push(suffix)
    return parts.join('_')
  }

  /**
   * Save an image to IndexedDB with metadata
   */
  async saveImage(
    key: string, 
    imageBlob: Blob, 
    metadata: ImageMetadata
  ): Promise<boolean> {
    try {
      const db = await this.initDB()
      
      // Check storage quota before saving
      const storageInfo = await this.getStorageInfo()
      if (storageInfo.used + imageBlob.size > this.maxStorageSize) {
        // Try to free up space by removing old images
        await this.cleanupOldImages()
        
        // Check again
        const newInfo = await this.getStorageInfo()
        if (newInfo.used + imageBlob.size > this.maxStorageSize) {
          console.warn('Storage quota exceeded, removing least recently used images')
          await this.evictLRU(imageBlob.size)
        }
      }

      const storedImage: StoredImage = {
        key,
        blob: imageBlob,
        metadata: {
          ...metadata,
          size: imageBlob.size,
          timestamp: metadata.timestamp || Date.now()
        },
        lastAccessed: Date.now()
      }

      return new Promise((resolve, reject) => {
        const transaction = db.transaction([this.storeName], 'readwrite')
        const store = transaction.objectStore(this.storeName)
        const request = store.put(storedImage)

        request.onsuccess = () => {
          console.log(`Image saved to cache: ${key}`)
          resolve(true)
        }

        request.onerror = () => {
          console.error(`Failed to save image: ${key}`, request.error)
          reject(request.error)
        }
      })
    } catch (error) {
      console.error('Error saving image:', error)
      return false
    }
  }

  /**
   * Retrieve an image by key
   */
  async getImage(key: string): Promise<StoredImage | null> {
    try {
      const db = await this.initDB()
      
      return new Promise((resolve, reject) => {
        const transaction = db.transaction([this.storeName], 'readwrite')
        const store = transaction.objectStore(this.storeName)
        const request = store.get(key)

        request.onsuccess = () => {
          const result = request.result
          if (result) {
            // Update last accessed time
            result.lastAccessed = Date.now()
            store.put(result)
            console.log(`Image retrieved from cache: ${key}`)
            resolve(result)
          } else {
            resolve(null)
          }
        }

        request.onerror = () => {
          console.error(`Failed to retrieve image: ${key}`, request.error)
          reject(request.error)
        }
      })
    } catch (error) {
      console.error('Error retrieving image:', error)
      return null
    }
  }

  /**
   * List user's images with filtering and pagination
   */
  async listImages(
    userId: string, 
    options?: {
      type?: string
      styleCode?: string
      limit?: number
      offset?: number
      sortBy?: 'timestamp' | 'lastAccessed'
      sortOrder?: 'asc' | 'desc'
    }
  ): Promise<StoredImage[]> {
    try {
      const db = await this.initDB()
      const { 
        type, 
        styleCode,
        limit = 50, 
        offset = 0, 
        sortBy = 'timestamp',
        sortOrder = 'desc' 
      } = options || {}

      return new Promise((resolve, reject) => {
        const transaction = db.transaction([this.storeName], 'readonly')
        const store = transaction.objectStore(this.storeName)
        const index = store.index('userId')
        const request = index.getAll(userId)

        request.onsuccess = () => {
          let results = request.result || []
          
          // Filter by type if specified
          if (type) {
            results = results.filter(img => img.metadata.type === type)
          }
          
          // Filter by style code if specified
          if (styleCode) {
            results = results.filter(img => img.metadata.styleCode === styleCode)
          }

          // Sort results
          results.sort((a, b) => {
            const aValue = sortBy === 'timestamp' ? a.metadata.timestamp : a.lastAccessed
            const bValue = sortBy === 'timestamp' ? b.metadata.timestamp : b.lastAccessed
            return sortOrder === 'desc' ? bValue - aValue : aValue - bValue
          })

          // Apply pagination
          const paginatedResults = results.slice(offset, offset + limit)
          
          resolve(paginatedResults)
        }

        request.onerror = () => {
          console.error('Failed to list images:', request.error)
          reject(request.error)
        }
      })
    } catch (error) {
      console.error('Error listing images:', error)
      return []
    }
  }

  /**
   * Delete an image by key
   */
  async deleteImage(key: string): Promise<boolean> {
    try {
      const db = await this.initDB()
      
      return new Promise((resolve, reject) => {
        const transaction = db.transaction([this.storeName], 'readwrite')
        const store = transaction.objectStore(this.storeName)
        const request = store.delete(key)

        request.onsuccess = () => {
          console.log(`Image deleted: ${key}`)
          resolve(true)
        }

        request.onerror = () => {
          console.error(`Failed to delete image: ${key}`, request.error)
          reject(request.error)
        }
      })
    } catch (error) {
      console.error('Error deleting image:', error)
      return false
    }
  }

  /**
   * Delete multiple images
   */
  async deleteImages(keys: string[]): Promise<number> {
    let deletedCount = 0
    for (const key of keys) {
      if (await this.deleteImage(key)) {
        deletedCount++
      }
    }
    return deletedCount
  }

  /**
   * Clean up images older than maxImageAge
   */
  async cleanupOldImages(): Promise<number> {
    try {
      const db = await this.initDB()
      const cutoffTime = Date.now() - this.maxImageAge
      
      return new Promise((resolve, reject) => {
        const transaction = db.transaction([this.storeName], 'readwrite')
        const store = transaction.objectStore(this.storeName)
        const index = store.index('timestamp')
        const range = IDBKeyRange.upperBound(cutoffTime)
        const request = index.openCursor(range)
        
        let deletedCount = 0

        request.onsuccess = (event) => {
          const cursor = (event.target as IDBRequest).result
          if (cursor) {
            store.delete(cursor.primaryKey)
            deletedCount++
            cursor.continue()
          } else {
            console.log(`Cleaned up ${deletedCount} old images`)
            resolve(deletedCount)
          }
        }

        request.onerror = () => {
          console.error('Failed to cleanup old images:', request.error)
          reject(request.error)
        }
      })
    } catch (error) {
      console.error('Error cleaning up old images:', error)
      return 0
    }
  }

  /**
   * Evict least recently used images to free up space
   */
  private async evictLRU(bytesNeeded: number): Promise<number> {
    try {
      const db = await this.initDB()
      let bytesFreed = 0
      let imagesDeleted = 0

      return new Promise((resolve, reject) => {
        const transaction = db.transaction([this.storeName], 'readwrite')
        const store = transaction.objectStore(this.storeName)
        const index = store.index('lastAccessed')
        const request = index.openCursor(null, 'next') // Ascending order (oldest first)

        request.onsuccess = (event) => {
          const cursor = (event.target as IDBRequest).result
          if (cursor && bytesFreed < bytesNeeded) {
            const image = cursor.value as StoredImage
            bytesFreed += image.blob.size
            store.delete(cursor.primaryKey)
            imagesDeleted++
            cursor.continue()
          } else {
            console.log(`Evicted ${imagesDeleted} images, freed ${bytesFreed} bytes`)
            resolve(bytesFreed)
          }
        }

        request.onerror = () => {
          console.error('Failed to evict LRU images:', request.error)
          reject(request.error)
        }
      })
    } catch (error) {
      console.error('Error evicting LRU images:', error)
      return 0
    }
  }

  /**
   * Get storage usage information
   */
  async getStorageInfo(): Promise<StorageInfo> {
    try {
      const db = await this.initDB()
      
      return new Promise((resolve, reject) => {
        const transaction = db.transaction([this.storeName], 'readonly')
        const store = transaction.objectStore(this.storeName)
        const request = store.getAll()

        request.onsuccess = () => {
          const images = request.result || []
          let totalSize = 0
          let oldestTimestamp = Date.now()
          let newestTimestamp = 0

          images.forEach(img => {
            totalSize += img.blob.size
            if (img.metadata.timestamp < oldestTimestamp) {
              oldestTimestamp = img.metadata.timestamp
            }
            if (img.metadata.timestamp > newestTimestamp) {
              newestTimestamp = img.metadata.timestamp
            }
          })

          resolve({
            used: totalSize,
            quota: this.maxStorageSize,
            imageCount: images.length,
            oldestImage: images.length > 0 ? new Date(oldestTimestamp) : undefined,
            newestImage: images.length > 0 ? new Date(newestTimestamp) : undefined
          })
        }

        request.onerror = () => {
          console.error('Failed to get storage info:', request.error)
          reject(request.error)
        }
      })
    } catch (error) {
      console.error('Error getting storage info:', error)
      return {
        used: 0,
        quota: this.maxStorageSize,
        imageCount: 0
      }
    }
  }

  /**
   * Clear all images for a user
   */
  async clearUserImages(userId: string): Promise<number> {
    const images = await this.listImages(userId)
    const keys = images.map(img => img.key)
    return this.deleteImages(keys)
  }

  /**
   * Export images as a downloadable archive
   */
  async exportImages(_userId: string): Promise<Blob> {
    // Implementation would create a zip file of all user images
    // This requires a zip library like JSZip
    throw new Error('Export functionality not yet implemented')
  }
}

// Singleton instance
let instance: ImageStorageService | null = null

export function getImageStorage(): ImageStorageService {
  if (!instance) {
    instance = new ImageStorageService()
  }
  return instance
}

// Helper function to cache an image from URL
export async function cacheImageFromURL(
  url: string,
  metadata: Partial<ImageMetadata>
): Promise<boolean> {
  try {
    const response = await fetch(url)
    if (!response.ok) throw new Error(`Failed to fetch: ${response.statusText}`)
    
    const blob = await response.blob()
    const storage = getImageStorage()
    
    const fullMetadata: ImageMetadata = {
      key: metadata.key || `cached_${Date.now()}`,
      userId: metadata.userId || 'anonymous',
      timestamp: Date.now(),
      type: metadata.type || 'styled',
      url,
      size: blob.size,
      ...metadata
    }
    
    return await storage.saveImage(fullMetadata.key, blob, fullMetadata)
  } catch (error) {
    console.error('Error caching image from URL:', error)
    return false
  }
}