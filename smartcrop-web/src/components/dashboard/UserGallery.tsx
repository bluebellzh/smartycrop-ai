'use client'

import { useState, useEffect, useCallback } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { 
  Images, 
  Download, 
  Trash2, 
  Filter, 
  Search, 
  Grid3x3, 
  List,
  Calendar,
  Clock,
  HardDrive,
  ChevronLeft,
  ChevronRight,
  Loader2,
  Sparkles,
  Eye,
  MoreVertical,
  CheckCircle2,
  Circle
} from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu'
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
  DialogFooter,
} from '@/components/ui/dialog'
import { toast } from '@/lib/toast'
import { cn } from '@/lib/utils'
import { useAuth } from '@/contexts/AuthContext'
import { 
  getImageStorage, 
  type StoredImage, 
  type StorageInfo 
} from '@/lib/imageStorage'

interface UserGalleryProps {
  className?: string
}

type ViewMode = 'grid' | 'list'
type FilterType = 'all' | 'styled' | 'original' | 'hd'
type SortBy = 'date' | 'name' | 'size'

const styleNameMap: Record<string, string> = {
  'one-line': 'One-Line Drawing',
  'watercolor': 'Watercolor Painting',
  'oil-painting': 'Oil Painting',
  'pencil-sketch': 'Pencil Sketch',
  'digital-art': 'Digital Art',
  'anime': 'Anime Style',
  'photorealistic': 'Photorealistic',
  'abstract': 'Abstract Art'
}

export function UserGallery({ className }: UserGalleryProps) {
  const { user } = useAuth()
  const [images, setImages] = useState<StoredImage[]>([])
  const [filteredImages, setFilteredImages] = useState<StoredImage[]>([])
  const [selectedImages, setSelectedImages] = useState<Set<string>>(new Set())
  const [isLoading, setIsLoading] = useState(true)
  const [storageInfo, setStorageInfo] = useState<StorageInfo | null>(null)
  const [viewMode, setViewMode] = useState<ViewMode>('grid')
  const [filterType, setFilterType] = useState<FilterType>('all')
  const [sortBy, setSortBy] = useState<SortBy>('date')
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedImage, setSelectedImage] = useState<StoredImage | null>(null)
  const [isDeleteDialogOpen, setIsDeleteDialogOpen] = useState(false)
  const [isSelectionMode, setIsSelectionMode] = useState(false)
  const [currentPage, setCurrentPage] = useState(1)
  const itemsPerPage = 12

  // Load images from IndexedDB
  const loadImages = useCallback(async () => {
    if (!user) return
    
    setIsLoading(true)
    try {
      const storage = getImageStorage()
      const [userImages, info] = await Promise.all([
        storage.listImages(user.id, { sortBy: 'timestamp', sortOrder: 'desc' }),
        storage.getStorageInfo()
      ])
      
      setImages(userImages)
      setFilteredImages(userImages)
      setStorageInfo(info)
    } catch (error) {
      console.error('Failed to load gallery:', error)
      toast.error('Failed to load your gallery')
    } finally {
      setIsLoading(false)
    }
  }, [user])

  useEffect(() => {
    loadImages()
  }, [loadImages])

  // Filter and sort images
  useEffect(() => {
    let filtered = [...images]
    
    // Apply type filter
    if (filterType !== 'all') {
      filtered = filtered.filter(img => img.metadata.type === filterType)
    }
    
    // Apply search filter
    if (searchQuery) {
      const query = searchQuery.toLowerCase()
      filtered = filtered.filter(img => {
        const meta = img.metadata
        return (
          meta.styleName?.toLowerCase().includes(query) ||
          meta.styleCode?.toLowerCase().includes(query) ||
          meta.prompt?.toLowerCase().includes(query) ||
          meta.jobId?.toLowerCase().includes(query)
        )
      })
    }
    
    // Apply sorting
    filtered.sort((a, b) => {
      switch (sortBy) {
        case 'name':
          return (a.metadata.styleName || '').localeCompare(b.metadata.styleName || '')
        case 'size':
          return (b.metadata.size || 0) - (a.metadata.size || 0)
        case 'date':
        default:
          return b.metadata.timestamp - a.metadata.timestamp
      }
    })
    
    setFilteredImages(filtered)
    setCurrentPage(1)
  }, [images, filterType, searchQuery, sortBy])

  // Pagination
  const totalPages = Math.ceil(filteredImages.length / itemsPerPage)
  const paginatedImages = filteredImages.slice(
    (currentPage - 1) * itemsPerPage,
    currentPage * itemsPerPage
  )

  // Selection handlers
  const toggleSelection = (key: string) => {
    const newSelection = new Set(selectedImages)
    if (newSelection.has(key)) {
      newSelection.delete(key)
    } else {
      newSelection.add(key)
    }
    setSelectedImages(newSelection)
  }

  const selectAll = () => {
    if (selectedImages.size === paginatedImages.length) {
      setSelectedImages(new Set())
    } else {
      setSelectedImages(new Set(paginatedImages.map(img => img.key)))
    }
  }

  // Delete handlers
  const handleDelete = async () => {
    const storage = getImageStorage()
    const toDelete = isSelectionMode ? Array.from(selectedImages) : (selectedImage ? [selectedImage.key] : [])
    
    if (toDelete.length === 0) return
    
    try {
      const deletedCount = await storage.deleteImages(toDelete)
      toast.success(`Deleted ${deletedCount} image${deletedCount > 1 ? 's' : ''}`)
      setSelectedImages(new Set())
      setIsSelectionMode(false)
      setIsDeleteDialogOpen(false)
      setSelectedImage(null)
      loadImages()
    } catch (error) {
      console.error('Failed to delete images:', error)
      toast.error('Failed to delete images')
    }
  }

  // Download handlers
  const downloadImage = async (image: StoredImage) => {
    try {
      const url = URL.createObjectURL(image.blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `${image.metadata.styleCode || 'image'}_${image.metadata.jobId || Date.now()}.png`
      link.click()
      URL.revokeObjectURL(url)
      toast.success('Image downloaded')
    } catch (error) {
      console.error('Failed to download image:', error)
      toast.error('Failed to download image')
    }
  }

  const downloadSelected = async () => {
    for (const key of selectedImages) {
      const image = images.find(img => img.key === key)
      if (image) {
        await downloadImage(image)
      }
    }
  }

  // Format file size
  const formatSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
  }

  // Format date
  const formatDate = (timestamp: number) => {
    const date = new Date(timestamp)
    const now = new Date()
    const diff = now.getTime() - date.getTime()
    const days = Math.floor(diff / (1000 * 60 * 60 * 24))
    
    if (days === 0) return 'Today'
    if (days === 1) return 'Yesterday'
    if (days < 7) return `${days} days ago`
    return date.toLocaleDateString()
  }

  return (
    <Card className={cn("w-full", className)}>
      <CardHeader>
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-gradient-to-br from-purple-500 to-pink-500 rounded-lg">
              <Images className="h-5 w-5 text-white" />
            </div>
            <div>
              <CardTitle>Your Gallery</CardTitle>
              <p className="text-sm text-muted-foreground mt-1">
                {images.length} image{images.length !== 1 ? 's' : ''} saved locally
              </p>
            </div>
          </div>
          
          {storageInfo && (
            <div className="flex items-center gap-4 text-sm text-muted-foreground">
              <div className="flex items-center gap-1">
                <HardDrive className="h-4 w-4" />
                <span>{formatSize(storageInfo.used)} / {formatSize(storageInfo.quota)}</span>
              </div>
              <div className="h-2 w-24 bg-secondary rounded-full overflow-hidden">
                <div 
                  className="h-full bg-gradient-to-r from-purple-500 to-pink-500"
                  style={{ width: `${(storageInfo.used / storageInfo.quota) * 100}%` }}
                />
              </div>
            </div>
          )}
        </div>
      </CardHeader>

      <CardContent className="space-y-4">
        {/* Toolbar */}
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <Input
              placeholder="Search by style, prompt, or ID..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-9"
            />
          </div>
          
          <div className="flex gap-2">
            {/* Filter Dropdown */}
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button variant="outline" size="sm">
                  <Filter className="h-4 w-4 mr-2" />
                  {filterType === 'all' ? 'All Types' : filterType}
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent>
                <DropdownMenuItem onClick={() => setFilterType('all')}>
                  All Types
                </DropdownMenuItem>
                <DropdownMenuItem onClick={() => setFilterType('styled')}>
                  Styled Images
                </DropdownMenuItem>
                <DropdownMenuItem onClick={() => setFilterType('original')}>
                  Original Images
                </DropdownMenuItem>
                <DropdownMenuItem onClick={() => setFilterType('hd')}>
                  HD Images
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>

            {/* Sort Dropdown */}
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button variant="outline" size="sm">
                  <Calendar className="h-4 w-4 mr-2" />
                  Sort
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent>
                <DropdownMenuItem onClick={() => setSortBy('date')}>
                  <Clock className="h-4 w-4 mr-2" />
                  Date
                </DropdownMenuItem>
                <DropdownMenuItem onClick={() => setSortBy('name')}>
                  <Sparkles className="h-4 w-4 mr-2" />
                  Style
                </DropdownMenuItem>
                <DropdownMenuItem onClick={() => setSortBy('size')}>
                  <HardDrive className="h-4 w-4 mr-2" />
                  Size
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>

            {/* View Mode Toggle */}
            <div className="flex rounded-md shadow-sm">
              <Button
                variant={viewMode === 'grid' ? 'default' : 'outline'}
                size="sm"
                onClick={() => setViewMode('grid')}
                className="rounded-r-none"
              >
                <Grid3x3 className="h-4 w-4" />
              </Button>
              <Button
                variant={viewMode === 'list' ? 'default' : 'outline'}
                size="sm"
                onClick={() => setViewMode('list')}
                className="rounded-l-none"
              >
                <List className="h-4 w-4" />
              </Button>
            </div>

            {/* Selection Mode Toggle */}
            <Button
              variant={isSelectionMode ? 'default' : 'outline'}
              size="sm"
              onClick={() => {
                setIsSelectionMode(!isSelectionMode)
                setSelectedImages(new Set())
              }}
            >
              {isSelectionMode ? <CheckCircle2 className="h-4 w-4" /> : <Circle className="h-4 w-4" />}
            </Button>
          </div>
        </div>

        {/* Selection Actions */}
        {isSelectionMode && selectedImages.size > 0 && (
          <div className="flex items-center justify-between p-3 bg-secondary/50 rounded-lg">
            <div className="flex items-center gap-3">
              <span className="text-sm font-medium">
                {selectedImages.size} selected
              </span>
              <Button
                variant="ghost"
                size="sm"
                onClick={selectAll}
              >
                {selectedImages.size === paginatedImages.length ? 'Deselect All' : 'Select All'}
              </Button>
            </div>
            <div className="flex gap-2">
              <Button
                variant="outline"
                size="sm"
                onClick={downloadSelected}
              >
                <Download className="h-4 w-4 mr-2" />
                Download
              </Button>
              <Button
                variant="destructive"
                size="sm"
                onClick={() => setIsDeleteDialogOpen(true)}
              >
                <Trash2 className="h-4 w-4 mr-2" />
                Delete
              </Button>
            </div>
          </div>
        )}

        {/* Gallery Content */}
        {isLoading ? (
          <div className="flex items-center justify-center py-12">
            <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
          </div>
        ) : filteredImages.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-12 text-center">
            <div className="p-3 bg-secondary rounded-full mb-4">
              <Images className="h-8 w-8 text-muted-foreground" />
            </div>
            <h3 className="font-semibold mb-2">No images found</h3>
            <p className="text-sm text-muted-foreground max-w-sm">
              {searchQuery || filterType !== 'all' 
                ? 'Try adjusting your filters or search query'
                : 'Your generated images will appear here automatically'}
            </p>
          </div>
        ) : (
          <>
            {viewMode === 'grid' ? (
              <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-4">
                <AnimatePresence mode="popLayout">
                  {paginatedImages.map((image, index) => (
                    <motion.div
                      key={image.key}
                      initial={{ opacity: 0, scale: 0.9 }}
                      animate={{ opacity: 1, scale: 1 }}
                      exit={{ opacity: 0, scale: 0.9 }}
                      transition={{ delay: index * 0.05 }}
                      className="group relative aspect-square rounded-lg overflow-hidden bg-secondary/20 hover:shadow-lg transition-all"
                    >
                      {/* Selection Checkbox */}
                      {isSelectionMode && (
                        <div className="absolute top-2 left-2 z-10">
                          <button
                            onClick={() => toggleSelection(image.key)}
                            className={cn(
                              "p-1 rounded-md transition-colors",
                              selectedImages.has(image.key) 
                                ? "bg-primary text-primary-foreground" 
                                : "bg-background/80 backdrop-blur"
                            )}
                          >
                            {selectedImages.has(image.key) ? (
                              <CheckCircle2 className="h-5 w-5" />
                            ) : (
                              <Circle className="h-5 w-5" />
                            )}
                          </button>
                        </div>
                      )}

                      {/* Image */}
                      <img
                        src={URL.createObjectURL(image.blob)}
                        alt={image.metadata.styleName || 'Generated image'}
                        className="w-full h-full object-cover cursor-pointer"
                        onClick={() => !isSelectionMode && setSelectedImage(image)}
                      />
                      
                      {/* Overlay Info */}
                      <div className="absolute inset-0 bg-gradient-to-t from-black/70 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity">
                        <div className="absolute bottom-0 left-0 right-0 p-3 text-white">
                          <p className="text-sm font-medium truncate">
                            {styleNameMap[image.metadata.styleCode || ''] || image.metadata.styleName || 'Untitled'}
                          </p>
                          <p className="text-xs opacity-80">
                            {formatDate(image.metadata.timestamp)}
                          </p>
                        </div>
                      </div>
                      
                      {/* Actions */}
                      {!isSelectionMode && (
                        <div className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity">
                          <DropdownMenu>
                            <DropdownMenuTrigger asChild>
                              <Button variant="secondary" size="icon" className="h-8 w-8">
                                <MoreVertical className="h-4 w-4" />
                              </Button>
                            </DropdownMenuTrigger>
                            <DropdownMenuContent>
                              <DropdownMenuItem onClick={() => setSelectedImage(image)}>
                                <Eye className="h-4 w-4 mr-2" />
                                View Details
                              </DropdownMenuItem>
                              <DropdownMenuItem onClick={() => downloadImage(image)}>
                                <Download className="h-4 w-4 mr-2" />
                                Download
                              </DropdownMenuItem>
                              <DropdownMenuSeparator />
                              <DropdownMenuItem 
                                onClick={() => {
                                  setSelectedImage(image)
                                  setIsDeleteDialogOpen(true)
                                }}
                                className="text-destructive"
                              >
                                <Trash2 className="h-4 w-4 mr-2" />
                                Delete
                              </DropdownMenuItem>
                            </DropdownMenuContent>
                          </DropdownMenu>
                        </div>
                      )}
                      
                      {/* Type Badge */}
                      <div className="absolute top-2 left-2 opacity-0 group-hover:opacity-100 transition-opacity">
                        {!isSelectionMode && (
                          <Badge variant="secondary" className="text-xs">
                            {image.metadata.type}
                          </Badge>
                        )}
                      </div>
                    </motion.div>
                  ))}
                </AnimatePresence>
              </div>
            ) : (
              <div className="space-y-2">
                {paginatedImages.map((image) => (
                  <div
                    key={image.key}
                    className="flex items-center gap-4 p-3 rounded-lg hover:bg-secondary/50 transition-colors"
                  >
                    {isSelectionMode && (
                      <button
                        onClick={() => toggleSelection(image.key)}
                        className={cn(
                          "p-1 rounded-md transition-colors",
                          selectedImages.has(image.key) 
                            ? "bg-primary text-primary-foreground" 
                            : "bg-secondary"
                        )}
                      >
                        {selectedImages.has(image.key) ? (
                          <CheckCircle2 className="h-5 w-5" />
                        ) : (
                          <Circle className="h-5 w-5" />
                        )}
                      </button>
                    )}
                    
                    <img
                      src={URL.createObjectURL(image.blob)}
                      alt={image.metadata.styleName || 'Generated image'}
                      className="w-16 h-16 rounded-lg object-cover cursor-pointer"
                      onClick={() => !isSelectionMode && setSelectedImage(image)}
                    />
                    
                    <div className="flex-1">
                      <p className="font-medium">
                        {styleNameMap[image.metadata.styleCode || ''] || image.metadata.styleName || 'Untitled'}
                      </p>
                      <p className="text-sm text-muted-foreground">
                        {formatDate(image.metadata.timestamp)} • {formatSize(image.metadata.size || 0)}
                      </p>
                    </div>
                    
                    <Badge variant="secondary">
                      {image.metadata.type}
                    </Badge>
                    
                    {!isSelectionMode && (
                      <div className="flex gap-2">
                        <Button
                          variant="ghost"
                          size="icon"
                          onClick={() => downloadImage(image)}
                        >
                          <Download className="h-4 w-4" />
                        </Button>
                        <Button
                          variant="ghost"
                          size="icon"
                          onClick={() => {
                            setSelectedImage(image)
                            setIsDeleteDialogOpen(true)
                          }}
                        >
                          <Trash2 className="h-4 w-4" />
                        </Button>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}
            
            {/* Pagination */}
            {totalPages > 1 && (
              <div className="flex items-center justify-center gap-2 mt-6">
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => setCurrentPage(p => Math.max(1, p - 1))}
                  disabled={currentPage === 1}
                >
                  <ChevronLeft className="h-4 w-4" />
                </Button>
                
                <div className="flex gap-1">
                  {Array.from({ length: totalPages }, (_, i) => i + 1).map(page => (
                    <Button
                      key={page}
                      variant={currentPage === page ? 'default' : 'ghost'}
                      size="sm"
                      onClick={() => setCurrentPage(page)}
                      className="w-8"
                    >
                      {page}
                    </Button>
                  ))}
                </div>
                
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => setCurrentPage(p => Math.min(totalPages, p + 1))}
                  disabled={currentPage === totalPages}
                >
                  <ChevronRight className="h-4 w-4" />
                </Button>
              </div>
            )}
          </>
        )}
      </CardContent>

      {/* Image Details Dialog */}
      <Dialog open={!!selectedImage && !isDeleteDialogOpen} onOpenChange={() => setSelectedImage(null)}>
        <DialogContent className="max-w-4xl">
          <DialogHeader>
            <DialogTitle>Image Details</DialogTitle>
          </DialogHeader>
          {selectedImage && (
            <div className="grid md:grid-cols-2 gap-6">
              <div className="aspect-square rounded-lg overflow-hidden bg-secondary/20">
                <img
                  src={URL.createObjectURL(selectedImage.blob)}
                  alt={selectedImage.metadata.styleName || 'Generated image'}
                  className="w-full h-full object-contain"
                />
              </div>
              <div className="space-y-4">
                <div>
                  <h3 className="font-semibold mb-2">Information</h3>
                  <dl className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <dt className="text-muted-foreground">Style:</dt>
                      <dd className="font-medium">
                        {styleNameMap[selectedImage.metadata.styleCode || ''] || selectedImage.metadata.styleName || 'N/A'}
                      </dd>
                    </div>
                    <div className="flex justify-between">
                      <dt className="text-muted-foreground">Type:</dt>
                      <dd className="font-medium capitalize">{selectedImage.metadata.type}</dd>
                    </div>
                    <div className="flex justify-between">
                      <dt className="text-muted-foreground">Size:</dt>
                      <dd className="font-medium">{formatSize(selectedImage.metadata.size || 0)}</dd>
                    </div>
                    <div className="flex justify-between">
                      <dt className="text-muted-foreground">Created:</dt>
                      <dd className="font-medium">
                        {new Date(selectedImage.metadata.timestamp).toLocaleString()}
                      </dd>
                    </div>
                    {selectedImage.metadata.prompt && (
                      <div className="flex flex-col gap-1">
                        <dt className="text-muted-foreground">Prompt:</dt>
                        <dd className="font-medium text-xs p-2 bg-secondary rounded">
                          {selectedImage.metadata.prompt}
                        </dd>
                      </div>
                    )}
                  </dl>
                </div>
                
                <div className="flex gap-2">
                  <Button onClick={() => downloadImage(selectedImage)} className="flex-1">
                    <Download className="h-4 w-4 mr-2" />
                    Download
                  </Button>
                  <Button
                    variant="destructive"
                    onClick={() => setIsDeleteDialogOpen(true)}
                  >
                    <Trash2 className="h-4 w-4" />
                  </Button>
                </div>
              </div>
            </div>
          )}
        </DialogContent>
      </Dialog>

      {/* Delete Confirmation Dialog */}
      <Dialog open={isDeleteDialogOpen} onOpenChange={setIsDeleteDialogOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Delete Images</DialogTitle>
            <DialogDescription>
              {isSelectionMode 
                ? `Are you sure you want to delete ${selectedImages.size} selected image${selectedImages.size > 1 ? 's' : ''}?`
                : 'Are you sure you want to delete this image?'}
              This action cannot be undone.
            </DialogDescription>
          </DialogHeader>
          <DialogFooter>
            <Button variant="outline" onClick={() => setIsDeleteDialogOpen(false)}>
              Cancel
            </Button>
            <Button variant="destructive" onClick={handleDelete}>
              <Trash2 className="h-4 w-4 mr-2" />
              Delete
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </Card>
  )
}