import { ExtractionJob, ExtractionResult } from '@/types'

export const mockJob: ExtractionJob = {
  jobId: 'test-job-123',
  status: 'processing',
  progress: 50,
  createdAt: new Date().toISOString(),
  updatedAt: new Date().toISOString(),
  estimatedCompletion: new Date(Date.now() + 60000).toISOString()
}

export const mockCompletedJob: ExtractionJob = {
  ...mockJob,
  status: 'completed',
  progress: 100
}

export const mockResult: ExtractionResult = {
  jobId: 'test-job-123',
  status: 'completed',
  mode: 'icon',
  gridInfo: {
    rows: 3,
    cols: 3,
    detectedBackground: {
      color: '#FFFFFF',
      type: 'solid'
    }
  },
  icons: [
    {
      name: 'icon_0_0',
      position: { row: 0, col: 0 },
      downloadUrls: {
        png: '/api/download/icon_0_0.png',
        svg: '/api/download/icon_0_0.svg'
      }
    }
  ],
  downloadUrls: {
    zipAll: '/api/download/all.zip',
    spriteSheet: '/api/download/sprite.png'
  }
}

export const createMockFile = (name: string = 'test.png', type: string = 'image/png') => {
  return new File(['test'], name, { type })
}