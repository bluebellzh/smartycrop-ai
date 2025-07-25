import React from 'react'
import { useTranslation } from 'node_modules/react-i18next'
import { ArrowRight, RefreshCw } from 'lucide-react'

interface BackgroundPreviewProps {
  imageUrl: string
  onContinue: () => void
  onReupload: () => void
}

export const BackgroundPreview: React.FC<BackgroundPreviewProps> = ({
  imageUrl,
  onContinue,
  onReupload
}) => {
  const { t } = useTranslation()

  return (
    <div className="max-w-4xl mx-auto">
      <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
        <div className="p-8">
          <h2 className="text-2xl font-semibold text-gray-800 mb-2">
            {t('backgroundPreview.title', 'Background Removed Successfully')}
          </h2>
          <p className="text-gray-600 mb-6">
            {t('backgroundPreview.description', 'Review the result below. If you\'re happy with it, continue to select a new background.')}
          </p>

          {/* Image preview with checkerboard background */}
          <div className="mb-8">
            <div 
              className="relative rounded-lg overflow-hidden mx-auto"
              style={{ 
                maxWidth: '600px',
                backgroundImage: `
                  repeating-conic-gradient(
                    #f3f4f6 0% 25%, 
                    #e5e7eb 0% 50%
                  ) 50% / 20px 20px`,
              }}
            >
              <img
                src={imageUrl}
                alt={t('backgroundPreview.imageAlt', 'Image with background removed')}
                className="w-full h-auto block"
              />
            </div>
          </div>

          {/* Action buttons */}
          <div className="flex gap-4 justify-center">
            <button
              onClick={onReupload}
              className="px-6 py-3 text-gray-700 bg-gray-100 hover:bg-gray-200 rounded-lg font-medium transition-colors duration-200 flex items-center gap-2"
            >
              <RefreshCw className="w-5 h-5" />
              {t('backgroundPreview.reupload', 'Upload Different Image')}
            </button>
            
            <button
              onClick={onContinue}
              className="px-6 py-3 text-white bg-blue-600 hover:bg-blue-700 rounded-lg font-medium transition-colors duration-200 flex items-center gap-2"
            >
              {t('backgroundPreview.continue', 'Continue to Select Background')}
              <ArrowRight className="w-5 h-5" />
            </button>
          </div>
        </div>

        {/* Quality notice */}
        <div className="bg-blue-50 border-t border-blue-100 px-8 py-4">
          <p className="text-sm text-blue-800">
            <span className="font-medium">{t('backgroundPreview.tip', 'Tip:')}</span>{' '}
            {t('backgroundPreview.tipText', 'The checkerboard pattern shows transparent areas. These will be filled with your chosen background.')}
          </p>
        </div>
      </div>
    </div>
  )
}