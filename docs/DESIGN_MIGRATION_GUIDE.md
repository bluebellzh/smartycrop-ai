# Design Migration Guide

## Overview

This guide provides step-by-step instructions for implementing the design overhaul from the current interface to the new modern design.

## Migration Steps

### Phase 1: Backend API Updates

#### 1.1 Update Processing Modes
```python
# Update the mode enum to remove 'background' and rename logic
class ProcessingMode(str, Enum):
    ICON = "icon"
    PORTRAIT = "portrait"  # Renamed from "background"
    OBJECT = "object"
```

#### 1.2 Add Unified Background Support
```python
# Add background options to all processing endpoints
class BackgroundOptions(BaseModel):
    type: Literal["transparent", "color", "blur"] = "transparent"
    color: Optional[str] = None  # Hex color when type="color"
    blur_strength: Optional[int] = None  # 1-10 when type="blur"

class ProcessingRequest(BaseModel):
    mode: ProcessingMode
    background: BackgroundOptions = BackgroundOptions()
    output_format: str = "png"
    quality: int = 95
```

#### 1.3 Update Processing Logic
- Modify all processing functions to accept background options
- Apply background after main processing (extraction/segmentation)
- Ensure consistent background application across all modes

### Phase 2: Frontend UI Updates

#### 2.1 Install Dependencies
```bash
npm install @heroicons/react clsx tailwind-merge
```

#### 2.2 Update Tailwind Config
```javascript
// tailwind.config.js
module.exports = {
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#EFF6FF',
          500: '#3B82F6',
          600: '#2563EB',
          700: '#1D4ED8',
        },
        purple: {
          500: '#8B5CF6',
          600: '#7C3AED',
        }
      },
      animation: {
        'fade-in': 'fadeIn 0.3s ease-in-out',
        'slide-up': 'slideUp 0.3s ease-out',
      }
    }
  }
}
```

#### 2.3 Create New Components

##### ModeSelector Component
```tsx
// components/ModeSelector.tsx
import { useState } from 'react';
import { clsx } from 'clsx';

interface Mode {
  id: 'icon' | 'object' | 'portrait';
  title: string;
  description: string;
  icon: string;
}

const modes: Mode[] = [
  {
    id: 'icon',
    title: 'Icon Extract',
    description: 'Extract icons from layouts',
    icon: '🎯'
  },
  {
    id: 'object',
    title: 'Object Segmentation',
    description: 'Extract objects from images',
    icon: '📦'
  },
  {
    id: 'portrait',
    title: 'Portrait Removal',
    description: 'Remove portrait backgrounds',
    icon: '👤'
  }
];

export function ModeSelector({ onSelect, selected }) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
      {modes.map((mode) => (
        <button
          key={mode.id}
          onClick={() => onSelect(mode.id)}
          className={clsx(
            'p-8 rounded-2xl bg-white transition-all duration-200',
            'hover:transform hover:-translate-y-1 hover:shadow-lg',
            'cursor-pointer flex flex-col items-center gap-4',
            selected === mode.id && 'ring-2 ring-blue-500 bg-blue-50'
          )}
        >
          <span className="text-5xl">{mode.icon}</span>
          <h3 className="text-lg font-semibold">{mode.title}</h3>
          <p className="text-sm text-gray-600">{mode.description}</p>
        </button>
      ))}
    </div>
  );
}
```

##### UploadZone Component
```tsx
// components/UploadZone.tsx
import { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { CloudArrowUpIcon } from '@heroicons/react/24/outline';

export function UploadZone({ onUpload }) {
  const onDrop = useCallback((acceptedFiles) => {
    if (acceptedFiles.length > 0) {
      onUpload(acceptedFiles[0]);
    }
  }, [onUpload]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg', '.webp']
    },
    maxFiles: 1
  });

  return (
    <div
      {...getRootProps()}
      className={clsx(
        'w-full max-w-2xl mx-auto h-64 rounded-2xl',
        'border-2 border-dashed transition-all duration-200',
        'flex flex-col items-center justify-center gap-4',
        'cursor-pointer bg-gray-50',
        isDragActive
          ? 'border-blue-500 bg-blue-50'
          : 'border-gray-300 hover:border-gray-400'
      )}
    >
      <input {...getInputProps()} />
      <CloudArrowUpIcon className="w-12 h-12 text-gray-400" />
      <p className="text-lg font-medium text-gray-700">
        {isDragActive ? 'Drop your image here' : 'Drop your image here'}
      </p>
      <p className="text-sm text-gray-500">or click to browse</p>
      <p className="text-xs text-gray-400">Supports: JPG, PNG, WEBP</p>
    </div>
  );
}
```

##### BackgroundOptions Component
```tsx
// components/BackgroundOptions.tsx
import { useState } from 'react';
import { clsx } from 'clsx';

interface BackgroundOption {
  type: 'transparent' | 'color' | 'blur';
  label: string;
  preview?: string;
}

const options: BackgroundOption[] = [
  { type: 'transparent', label: 'Transparent' },
  { type: 'color', label: 'White', preview: '#FFFFFF' },
  { type: 'color', label: 'Black', preview: '#000000' },
  { type: 'color', label: 'Custom Color' },
  { type: 'blur', label: 'Blur Original' }
];

export function BackgroundOptions({ onSelect }) {
  const [selected, setSelected] = useState('transparent');
  const [customColor, setCustomColor] = useState('#3B82F6');

  const handleSelect = (option: BackgroundOption) => {
    setSelected(option.type);
    onSelect({
      type: option.type,
      color: option.preview || (option.type === 'color' ? customColor : undefined)
    });
  };

  return (
    <div className="w-full max-w-md mx-auto bg-white rounded-2xl p-6 shadow-lg">
      <h3 className="text-lg font-semibold mb-4">Choose Background</h3>
      <div className="space-y-3">
        {options.map((option) => (
          <label
            key={`${option.type}-${option.label}`}
            className={clsx(
              'flex items-center p-4 rounded-lg cursor-pointer',
              'transition-colors duration-200 hover:bg-gray-50'
            )}
          >
            <input
              type="radio"
              name="background"
              checked={selected === option.type && (!option.preview || option.preview === customColor)}
              onChange={() => handleSelect(option)}
              className="w-5 h-5 text-blue-500"
            />
            <span className="ml-3 flex-1">{option.label}</span>
            {option.preview && (
              <div
                className="w-6 h-6 rounded border border-gray-300"
                style={{ backgroundColor: option.preview }}
              />
            )}
            {option.type === 'color' && !option.preview && (
              <input
                type="color"
                value={customColor}
                onChange={(e) => setCustomColor(e.target.value)}
                className="w-6 h-6 border-0"
              />
            )}
          </label>
        ))}
      </div>
      <button className="w-full mt-6 py-3 px-6 bg-gradient-to-r from-purple-500 to-blue-500 text-white font-semibold rounded-full hover:shadow-lg transform hover:-translate-y-0.5 transition-all duration-200">
        Apply & Download
      </button>
    </div>
  );
}
```

#### 2.4 Update Main App Flow
```tsx
// App.tsx
import { useState } from 'react';
import { ModeSelector } from './components/ModeSelector';
import { UploadZone } from './components/UploadZone';
import { ProcessingStatus } from './components/ProcessingStatus';
import { BackgroundOptions } from './components/BackgroundOptions';
import { ResultDisplay } from './components/ResultDisplay';

function App() {
  const [step, setStep] = useState(1);
  const [mode, setMode] = useState(null);
  const [file, setFile] = useState(null);
  const [jobId, setJobId] = useState(null);
  const [result, setResult] = useState(null);

  const handleModeSelect = (selectedMode) => {
    setMode(selectedMode);
    setStep(2);
  };

  const handleUpload = async (uploadedFile) => {
    setFile(uploadedFile);
    setStep(3);
    
    // Start processing
    const formData = new FormData();
    formData.append('file', uploadedFile);
    formData.append('mode', mode);
    
    const response = await fetch('/api/v1/process/upload', {
      method: 'POST',
      body: formData
    });
    
    const data = await response.json();
    setJobId(data.job_id);
    
    // Poll for results
    pollForResults(data.job_id);
  };

  const handleBackgroundSelect = async (background) => {
    // Apply background and download
    const response = await fetch(`/api/v1/process/${jobId}/apply-background`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ background })
    });
    
    const data = await response.json();
    setResult(data);
    setStep(5);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-purple-50">
      <div className="container mx-auto px-4 py-12">
        {/* Progress Steps */}
        <div className="flex justify-center mb-12">
          <div className="flex items-center gap-4">
            {[1, 2, 3, 4, 5].map((i) => (
              <div
                key={i}
                className={clsx(
                  'w-10 h-10 rounded-full flex items-center justify-center',
                  'text-sm font-medium transition-colors duration-200',
                  i <= step
                    ? 'bg-blue-500 text-white'
                    : 'bg-gray-200 text-gray-500'
                )}
              >
                {i}
              </div>
            ))}
          </div>
        </div>

        {/* Step Content */}
        <div className="max-w-4xl mx-auto">
          {step === 1 && (
            <div>
              <h1 className="text-3xl font-bold text-center mb-8">
                Select Processing Mode
              </h1>
              <ModeSelector onSelect={handleModeSelect} selected={mode} />
            </div>
          )}

          {step === 2 && (
            <div>
              <h2 className="text-2xl font-semibold text-center mb-8">
                Upload Your Image
              </h2>
              <UploadZone onUpload={handleUpload} />
            </div>
          )}

          {step === 3 && (
            <ProcessingStatus jobId={jobId} onComplete={() => setStep(4)} />
          )}

          {step === 4 && (
            <div>
              <h2 className="text-2xl font-semibold text-center mb-8">
                Choose Background
              </h2>
              <BackgroundOptions onSelect={handleBackgroundSelect} />
            </div>
          )}

          {step === 5 && (
            <ResultDisplay result={result} onNewImage={() => setStep(1)} />
          )}
        </div>
      </div>
    </div>
  );
}
```

### Phase 3: Testing & Refinement

#### 3.1 Test Checklist
- [ ] All three modes work correctly
- [ ] Background options apply to all modes
- [ ] File upload works on desktop and mobile
- [ ] Progress indicators update correctly
- [ ] Download functionality works
- [ ] Error states display properly
- [ ] Mobile responsive design
- [ ] Keyboard navigation
- [ ] Screen reader compatibility

#### 3.2 Performance Optimization
- Lazy load heavy components
- Optimize image loading
- Implement proper caching
- Minimize bundle size

#### 3.3 Browser Testing
- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)
- Mobile browsers

### Phase 4: Deployment

#### 4.1 Environment Updates
```bash
# Update environment variables
REACT_APP_API_URL=https://api.iconextractor.com
REACT_APP_MAX_FILE_SIZE=10485760  # 10MB
```

#### 4.2 Build Optimization
```bash
# Production build
npm run build

# Analyze bundle
npm run analyze
```

#### 4.3 Deployment Steps
1. Deploy backend API changes first
2. Test API endpoints
3. Deploy frontend changes
4. Monitor for errors
5. Gradual rollout if needed

## Rollback Plan

If issues occur:
1. Revert frontend deployment
2. Keep API backward compatible
3. Monitor error rates
4. Fix issues and redeploy

## Success Metrics

- Page load time < 3s
- Time to first interaction < 1s
- Smooth animations (60 fps)
- Zero accessibility violations
- Mobile usage > 40%
- User completion rate > 80%