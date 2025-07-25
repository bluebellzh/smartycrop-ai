import React, { useState } from 'react'
import { Upload, X, Shirt, User } from 'lucide-react'
import { cn } from '@/lib/utils'
import { Button } from '../ui/Button'
import { Card } from '../ui/Card'
import { useTranslation } from 'node_modules/react-i18next'

type ClothingCategory = 'top' | 'bottom' | 'shoes' | 'hat'

interface ClothingItem {
  category: ClothingCategory
  file: File
  preview: string
}

interface ClothingUploaderProps {
  onComplete: (personImage: File, clothingItems: ClothingItem[]) => void
  onBack: () => void
}

const categoryIcons = {
  top: '👔',
  bottom: '👖',
  shoes: '👟',
  hat: '🧢'
}

const categoryLabels = {
  top: 'Top',
  bottom: 'Bottom',
  shoes: 'Shoes',
  hat: 'Hat'
}

export default function ClothingUploader({ onComplete, onBack }: ClothingUploaderProps) {
  const { t } = useTranslation()
  const [personImage, setPersonImage] = useState<{ file: File; preview: string } | null>(null)
  const [clothingItems, setClothingItems] = useState<Record<ClothingCategory, ClothingItem | null>>({
    top: null,
    bottom: null,
    shoes: null,
    hat: null
  })
  const [dragActive, setDragActive] = useState<string | null>(null)

  const handleFileDrop = (e: React.DragEvent, type: 'person' | ClothingCategory) => {
    e.preventDefault()
    setDragActive(null)
    
    const file = e.dataTransfer.files?.[0]
    if (file && file.type.startsWith('image/')) {
      handleFileSelect(file, type)
    }
  }

  const handleFileSelect = (file: File, type: 'person' | ClothingCategory) => {
    const reader = new FileReader()
    reader.onloadend = () => {
      const preview = reader.result as string
      
      if (type === 'person') {
        setPersonImage({ file, preview })
      } else {
        setClothingItems(prev => ({
          ...prev,
          [type]: { category: type, file, preview }
        }))
      }
    }
    reader.readAsDataURL(file)
  }

  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>, type: 'person' | ClothingCategory) => {
    const file = e.target.files?.[0]
    if (file) {
      handleFileSelect(file, type)
    }
  }

  const removeItem = (type: 'person' | ClothingCategory) => {
    if (type === 'person') {
      setPersonImage(null)
    } else {
      setClothingItems(prev => ({
        ...prev,
        [type]: null
      }))
    }
  }

  const handleContinue = () => {
    if (personImage) {
      const items = Object.values(clothingItems).filter(item => item !== null) as ClothingItem[]
      onComplete(personImage.file, items)
    }
  }

  const hasClothingItems = Object.values(clothingItems).some(item => item !== null)

  return (
    <div className="max-w-6xl mx-auto p-6">
      <div className="space-y-8">
        {/* Person Image Upload */}
        <div>
          <h2 className="text-2xl font-semibold mb-4 flex items-center gap-2">
            <User className="w-6 h-6" />
            Upload Your Photo
          </h2>
          <Card
            className={cn(
              "border-2 border-dashed transition-all",
              dragActive === 'person' && "border-primary bg-primary/5",
              personImage && "border-solid"
            )}
            onDragOver={(e) => { e.preventDefault(); setDragActive('person') }}
            onDragLeave={() => setDragActive(null)}
            onDrop={(e) => handleFileDrop(e, 'person')}
          >
            <div className="p-8">
              {personImage ? (
                <div className="relative">
                  <img
                    src={personImage.preview}
                    alt="Person"
                    className="w-full h-96 object-contain rounded-lg"
                  />
                  <Button
                    variant="ghost"
                    size="icon"
                    className="absolute top-2 right-2"
                    onClick={() => removeItem('person')}
                  >
                    <X className="w-4 h-4" />
                  </Button>
                </div>
              ) : (
                <label className="cursor-pointer block">
                  <input
                    type="file"
                    accept="image/*"
                    onChange={(e) => handleFileInput(e, 'person')}
                    className="hidden"
                  />
                  <div className="text-center space-y-4">
                    <div className="w-20 h-20 rounded-full bg-primary/10 flex items-center justify-center mx-auto">
                      <Upload className="w-10 h-10 text-primary" />
                    </div>
                    <div>
                      <p className="text-lg font-medium">Drop your photo here</p>
                      <p className="text-sm text-muted-foreground">or click to browse</p>
                    </div>
                  </div>
                </label>
              )}
            </div>
          </Card>
        </div>

        {/* Clothing Items Upload */}
        <div>
          <h2 className="text-2xl font-semibold mb-4 flex items-center gap-2">
            <Shirt className="w-6 h-6" />
            Upload Clothing Items
          </h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {(Object.keys(categoryIcons) as ClothingCategory[]).map((category) => (
              <Card
                key={category}
                className={cn(
                  "border-2 border-dashed transition-all",
                  dragActive === category && "border-primary bg-primary/5",
                  clothingItems[category] && "border-solid"
                )}
                onDragOver={(e) => { e.preventDefault(); setDragActive(category) }}
                onDragLeave={() => setDragActive(null)}
                onDrop={(e) => handleFileDrop(e, category)}
              >
                <div className="p-4">
                  <div className="text-center mb-2">
                    <span className="text-4xl">{categoryIcons[category]}</span>
                    <p className="font-medium mt-1">{categoryLabels[category]}</p>
                  </div>
                  
                  {clothingItems[category] ? (
                    <div className="relative">
                      <img
                        src={clothingItems[category]!.preview}
                        alt={category}
                        className="w-full h-32 object-contain rounded"
                      />
                      <Button
                        variant="ghost"
                        size="icon"
                        className="absolute -top-2 -right-2 w-6 h-6"
                        onClick={() => removeItem(category)}
                      >
                        <X className="w-3 h-3" />
                      </Button>
                    </div>
                  ) : (
                    <label className="cursor-pointer block">
                      <input
                        type="file"
                        accept="image/*"
                        onChange={(e) => handleFileInput(e, category)}
                        className="hidden"
                      />
                      <div className="border-2 border-dashed border-muted-foreground/25 rounded-lg p-4 hover:border-muted-foreground/50 transition-colors">
                        <Upload className="w-6 h-6 mx-auto text-muted-foreground" />
                        <p className="text-xs text-muted-foreground mt-1">Upload</p>
                      </div>
                    </label>
                  )}
                </div>
              </Card>
            ))}
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex justify-between">
          <Button variant="outline" onClick={onBack}>
            {t('common.back')}
          </Button>
          <Button 
            onClick={handleContinue}
            disabled={!personImage || !hasClothingItems}
          >
            {t('common.continue')}
          </Button>
        </div>
      </div>
    </div>
  )
}