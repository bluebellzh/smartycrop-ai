export interface GridConfig {
  rows: number
  cols: number
  customGridLines?: GridLines
}

export enum ProcessingMode {
  ICON_EXTRACTION = 'icon',
  PORTRAIT_REMOVAL = 'portrait',
  OBJECT_SEGMENTATION = 'object'
}

export interface GridLine {
  position: number // 0-100 percentage
  id: string
}

export interface GridLines {
  horizontal: GridLine[]
  vertical: GridLine[]
}

export interface ExtractionJob {
  jobId: string
  status: 'pending' | 'processing' | 'completed' | 'failed'
  progress?: number
  createdAt: string
  updatedAt: string
  estimatedCompletion?: string
  resultUrl?: string
  error?: string
}

export interface ExtractionResult {
  jobId: string
  status: string
  mode: string
  gridInfo?: {
    rows: number
    cols: number
    detectedBackground: {
      color: string
      type: string
    }
  }
  icons?: Array<{
    name: string
    position: { row: number; col: number }
    downloadUrls: {
      png?: string
      svg?: string
    }
  }>
  downloadUrls: {
    zipAll?: string
    spriteSheet?: string
    processed?: string
  }
  // For portrait/object modes - the processed image without background
  processedImage?: {
    url: string
    metadata?: {
      width: number
      height: number
      format: string
    }
  }
  processedImageUrl?: string
  // Final image URL after background is applied
  finalImageUrl?: string
}

export type BackgroundType = 'color' | 'gradient' | 'pattern' | 'image'

export interface BackgroundConfig {
  type: BackgroundType
  value?: string
  gradientStart?: string
  gradientEnd?: string
  gradientDirection?: 'vertical' | 'horizontal' | 'diagonal'
  patternType?: 'stripes' | 'dots' | 'grid'
  patternColor?: string
  patternSize?: number
  imageFile?: File
  imageBlur?: number
}

export interface BackgroundRemovalResult {
  jobId: string
  processedImageUrl: string
  metadata?: {
    width: number
    height: number
    format: string
  }
}

export interface BackgroundApplicationResult {
  jobId: string
  finalImageUrl: string
  metadata?: {
    backgroundType: BackgroundType
    processingTime: number
  }
}