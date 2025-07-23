# Progress UI Design Document

## Overview

This document outlines the design for an enhanced progress tracking UI for the Icon Extractor application. The design focuses on providing clear, contextual feedback to users during the extraction process while hiding unnecessary technical details.

## Design Principles

1. **User-Centric**: Show only information relevant to end users
2. **Mode-Specific**: Adapt messages and visuals based on processing mode
3. **Visual Clarity**: Use animations and progress indicators effectively
4. **Simplicity**: Remove technical jargon and unnecessary details

## Current API Limitations

The current API provides only basic status tracking:
- Status: `PENDING` → `PROCESSING` → `COMPLETED` / `FAILED`
- Progress: Currently only 0%, 50%, or 100%
- No granular progress updates during processing
- WebSocket infrastructure exists but isn't integrated with worker tasks

## UI Components

### 1. Progress Container Structure

```tsx
const ExtractionProgress: React.FC<ExtractionProgressProps> = ({ 
  status, 
  mode,
  detectedIcons,
  processingSpeed,
  objectCount 
}) => {
  const [simulatedProgress, setSimulatedProgress] = useState(0);
  const [elapsedTime, setElapsedTime] = useState(0);
  
  const modeConfig = MODE_PROGRESS_CONFIG[mode];
  const visualConfig = MODE_VISUAL_CONFIG[mode];
  
  // Progress simulation logic (until API provides real progress)
  useEffect(() => {
    if (status === "PROCESSING") {
      const interval = setInterval(() => {
        setSimulatedProgress(prev => Math.min(prev + 2, 95));
        setElapsedTime(prev => prev + 1);
      }, 1000);
      
      return () => clearInterval(interval);
    } else if (status === "COMPLETED") {
      setSimulatedProgress(100);
    }
  }, [status]);

  return (
    <div 
      className="extraction-progress-container"
      data-mode={mode.toLowerCase()}
    >
      {/* Mode icon animation */}
      <div className="mode-icon-container">
        <span className="mode-icon animated">{visualConfig.icon}</span>
      </div>
      
      {/* Mode-specific header */}
      <div className="progress-header">
        <h2>{modeConfig.title}</h2>
        <p className="progress-subtitle">{modeConfig.subtitle}</p>
      </div>

      {/* Progress bar */}
      <div className="progress-section">
        <div className="progress-bar-container">
          <div 
            className="progress-bar" 
            style={{width: `${simulatedProgress}%`}}
          >
            <span className="progress-percentage">{simulatedProgress}%</span>
          </div>
        </div>
        
        {/* Mode-specific status message */}
        <div className="status-message">
          {modeConfig.statusMessages[status]}
        </div>
        
        {/* Mode-specific metrics */}
        {mode === ProcessingMode.ICON_EXTRACTION && status === "PROCESSING" && (
          <div className="extraction-metrics">
            <span className="metric">Icons detected: {detectedIcons || "—"}</span>
            <span className="metric-separator">•</span>
            <span className="metric">Speed: {processingSpeed || "—"} icons/sec</span>
          </div>
        )}
        
        {mode === ProcessingMode.PORTRAIT_REMOVAL && status === "PROCESSING" && (
          <div className="extraction-metrics">
            <span className="metric">Processing high-resolution portrait</span>
          </div>
        )}
        
        {mode === ProcessingMode.OBJECT_SEGMENTATION && status === "PROCESSING" && (
          <div className="extraction-metrics">
            <span className="metric">Objects found: {objectCount || "—"}</span>
          </div>
        )}
        
        {/* Time indicator */}
        <div className="time-info">
          Time elapsed: {formatTime(elapsedTime)}
        </div>
      </div>
    </div>
  );
};
```

### 2. Mode-Specific Configuration

```typescript
const MODE_PROGRESS_CONFIG = {
  [ProcessingMode.ICON_EXTRACTION]: {
    title: "Extracting icons from your image...",
    subtitle: "Our AI is analyzing your image and extracting individual icons.",
    statusMessages: {
      PENDING: "Preparing to process your icon layout...",
      PROCESSING: "AI is extracting icons from your image...",
      COMPLETED: "Icon extraction complete!",
      FAILED: "Icon extraction failed. Please try again."
    }
  },
  
  [ProcessingMode.PORTRAIT_REMOVAL]: {
    title: "Removing background from your portrait...",
    subtitle: "Our AI is intelligently removing the background while preserving portrait details.",
    statusMessages: {
      PENDING: "Preparing portrait processing...",
      PROCESSING: "AI is removing the background from your portrait...",
      COMPLETED: "Portrait background removal complete!",
      FAILED: "Portrait processing failed. Please try again."
    }
  },
  
  [ProcessingMode.OBJECT_SEGMENTATION]: {
    title: "Segmenting objects from your image...",
    subtitle: "Our AI is identifying and extracting objects with precision.",
    statusMessages: {
      PENDING: "Preparing object segmentation...",
      PROCESSING: "AI is segmenting objects from your image...",
      COMPLETED: "Object segmentation complete!",
      FAILED: "Object segmentation failed. Please try again."
    }
  }
};

const MODE_VISUAL_CONFIG = {
  [ProcessingMode.ICON_EXTRACTION]: {
    primaryColor: '#4F8EF7',
    secondaryColor: '#6BA3F5',
    icon: '🎯'
  },
  [ProcessingMode.PORTRAIT_REMOVAL]: {
    primaryColor: '#9C27B0',
    secondaryColor: '#BA68C8',
    icon: '👤'
  },
  [ProcessingMode.OBJECT_SEGMENTATION]: {
    primaryColor: '#FF6B6B',
    secondaryColor: '#FF8787',
    icon: '📦'
  }
};
```

### 3. Styling

```scss
.extraction-progress-container {
  max-width: 600px;
  margin: 0 auto;
  padding: 3rem 2rem;
  text-align: center;
  
  .mode-icon-container {
    margin-bottom: 2rem;
    
    .mode-icon {
      font-size: 4rem;
      display: inline-block;
      
      &.animated {
        animation: bounce 2s ease-in-out infinite;
      }
    }
  }
  
  .progress-header {
    margin-bottom: 2rem;
    
    h2 {
      font-size: 1.75rem;
      color: #1a1a1a;
      margin-bottom: 0.5rem;
    }
    
    .progress-subtitle {
      color: #666;
      font-size: 1rem;
      line-height: 1.5;
    }
  }
  
  .progress-section {
    margin: 2rem 0;
    
    .progress-bar-container {
      height: 32px;
      background: #f0f0f0;
      border-radius: 16px;
      overflow: hidden;
      margin-bottom: 1.5rem;
      box-shadow: inset 0 2px 4px rgba(0,0,0,0.1);
      
      .progress-bar {
        height: 100%;
        transition: width 0.5s ease;
        display: flex;
        align-items: center;
        justify-content: flex-end;
        padding-right: 12px;
        position: relative;
        overflow: hidden;
        
        .progress-percentage {
          color: white;
          font-weight: 600;
          font-size: 16px;
          text-shadow: 0 1px 2px rgba(0,0,0,0.2);
          z-index: 1;
        }
        
        // Animated stripes
        &::before {
          content: '';
          position: absolute;
          top: 0;
          left: 0;
          right: 0;
          bottom: 0;
          background-image: linear-gradient(
            45deg,
            rgba(255,255,255,0.15) 25%,
            transparent 25%,
            transparent 50%,
            rgba(255,255,255,0.15) 50%,
            rgba(255,255,255,0.15) 75%,
            transparent 75%,
            transparent
          );
          background-size: 40px 40px;
          animation: slideProgress 1s linear infinite;
        }
      }
    }
    
    .status-message {
      font-size: 1.125rem;
      color: #555;
      margin-bottom: 1rem;
      min-height: 1.5rem;
    }
    
    .extraction-metrics {
      font-size: 0.875rem;
      color: #777;
      margin-bottom: 1rem;
      
      .metric-separator {
        margin: 0 0.75rem;
        color: #ccc;
      }
    }
    
    .time-info {
      font-size: 0.875rem;
      color: #888;
    }
  }
}

// Mode-specific progress bar colors
.extraction-progress-container {
  &[data-mode="icon"] {
    .progress-bar {
      background: linear-gradient(90deg, #4F8EF7 0%, #6BA3F5 100%);
    }
  }
  
  &[data-mode="portrait"] {
    .progress-bar {
      background: linear-gradient(90deg, #9C27B0 0%, #BA68C8 100%);
    }
  }
  
  &[data-mode="object"] {
    .progress-bar {
      background: linear-gradient(90deg, #FF6B6B 0%, #FF8787 100%);
    }
  }
}

// Animations
@keyframes bounce {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}

@keyframes slideProgress {
  0% { background-position: 0 0; }
  100% { background-position: 40px 0; }
}
```

## Information Architecture

### What Users See:
- ✅ Mode-specific title and subtitle
- ✅ Animated progress bar with percentage
- ✅ Contextual status messages
- ✅ Relevant metrics per mode:
  - Icon Extraction: Icons detected, Processing speed
  - Portrait Removal: High-resolution processing indicator
  - Object Segmentation: Objects found count
- ✅ Elapsed time

### What's Hidden from Users:
- ❌ Job ID
- ❌ Quality mode settings
- ❌ Memory usage statistics
- ❌ Technical error details
- ❌ API endpoints and internal status codes

## Mode-Specific Details

### Icon Extraction Mode
- **Theme Color**: Blue (#4F8EF7)
- **Icon**: 🎯
- **Focus**: Grid detection and individual icon extraction
- **Metrics**: Number of icons detected, processing speed

### Portrait Removal Mode
- **Theme Color**: Purple (#9C27B0)
- **Icon**: 👤
- **Focus**: Background removal with portrait detail preservation
- **Metrics**: High-resolution processing indicator

### Object Segmentation Mode
- **Theme Color**: Red (#FF6B6B)
- **Icon**: 📦
- **Focus**: Object detection and segmentation
- **Metrics**: Number of objects found

## Implementation Notes

1. **Progress Simulation**: Since the API doesn't provide granular progress updates, the UI simulates progress by incrementing 2% per second during processing, stopping at 95% until completion.

2. **Time Formatting**: Use a helper function to format elapsed time:
   ```typescript
   const formatTime = (seconds: number): string => {
     if (seconds < 60) return `${seconds}s`;
     const minutes = Math.floor(seconds / 60);
     const remainingSeconds = seconds % 60;
     return `${minutes}m ${remainingSeconds}s`;
   };
   ```

3. **Error Handling**: Failed states should be handled gracefully with clear, actionable error messages.

4. **Responsive Design**: The progress container has a max-width of 600px and centers itself on larger screens.

## Future Enhancements

When the API is updated to provide granular progress tracking:

1. **Multi-Stage Progress**: Show individual stages (Model Loading, Image Analysis, Background Detection, etc.)
2. **Real Progress Updates**: Replace simulated progress with actual progress from WebSocket updates
3. **Detailed Metrics**: Show more granular metrics as they become available
4. **Progress History**: Show completed stages with checkmarks

## Accessibility Considerations

1. **ARIA Labels**: Add appropriate ARIA labels for screen readers
2. **Color Contrast**: Ensure progress bar colors meet WCAG AA standards
3. **Motion Preferences**: Respect `prefers-reduced-motion` for animations
4. **Status Announcements**: Use ARIA live regions for status updates

## Testing Recommendations

1. Test all three modes with different image types
2. Verify progress simulation appears smooth
3. Test error states and recovery
4. Verify responsive behavior on mobile devices
5. Test with slow network connections