export interface GridConfig {
  rows: number
  cols: number
  customGridLines?: GridLines
}

export enum ProcessingMode {
  ICON_EXTRACTION = 'icon',
  PORTRAIT_REMOVAL = 'portrait',
  OBJECT_SEGMENTATION = 'object',
  BACKGROUND_REPLACE = 'background'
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
  gridInfo: {
    rows: number
    cols: number
    detectedBackground: {
      color: string
      type: string
    }
  }
  icons: Array<{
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
  }
}