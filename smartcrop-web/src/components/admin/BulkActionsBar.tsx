'use client'

import { useState } from 'react'
import { Card } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { X, Ban, CheckCircle, DollarSign } from 'lucide-react'

interface BulkActionsBarProps {
  selectedCount: number
  onBulkAction: (action: 'suspend' | 'activate' | 'adjust_points', parameters?: { adjustment?: number }) => Promise<void>
  onClearSelection: () => void
}

export function BulkActionsBar({ selectedCount, onBulkAction, onClearSelection }: BulkActionsBarProps) {
  const [pointsAdjustment, setPointsAdjustment] = useState('')
  const [loading, setLoading] = useState(false)

  const handleBulkAction = async (action: 'suspend' | 'activate' | 'adjust_points') => {
    setLoading(true)
    try {
      if (action === 'adjust_points') {
        const points = parseInt(pointsAdjustment)
        if (isNaN(points)) {
          alert('Please enter a valid number for points adjustment')
          return
        }
        await onBulkAction(action, { adjustment: points })
        setPointsAdjustment('')
      } else {
        await onBulkAction(action)
      }
    } catch (error) {
      console.error('Bulk action failed:', error)
      alert('Bulk action failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <Card className="p-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <span className="text-sm font-medium">
            {selectedCount} user{selectedCount !== 1 ? 's' : ''} selected
          </span>
          
          <div className="flex items-center gap-2">
            <Button
              onClick={() => handleBulkAction('suspend')}
              disabled={loading}
              variant="outline"
              size="sm"
              className="text-red-600 hover:text-red-700"
            >
              <Ban className="h-4 w-4 mr-1" />
              Suspend
            </Button>
            
            <Button
              onClick={() => handleBulkAction('activate')}
              disabled={loading}
              variant="outline"
              size="sm"
              className="text-green-600 hover:text-green-700"
            >
              <CheckCircle className="h-4 w-4 mr-1" />
              Activate
            </Button>
            
            <div className="flex items-center gap-2">
              <Input
                type="number"
                placeholder="Points"
                value={pointsAdjustment}
                onChange={(e) => setPointsAdjustment(e.target.value)}
                className="w-24 h-8"
              />
              <Button
                onClick={() => handleBulkAction('adjust_points')}
                disabled={loading || !pointsAdjustment}
                variant="outline"
                size="sm"
                className="text-purple-600 hover:text-purple-700"
              >
                <DollarSign className="h-4 w-4 mr-1" />
                Adjust Points
              </Button>
            </div>
          </div>
        </div>
        
        <Button
          onClick={onClearSelection}
          variant="ghost"
          size="sm"
        >
          <X className="h-4 w-4 mr-1" />
          Clear Selection
        </Button>
      </div>
    </Card>
  )
}