# Icon Extractor Frontend

A modern React frontend for the Icon Extractor service, featuring manual grid input functionality and intuitive user interface for extracting icons from grid layouts.

## Features

### 🎯 Manual Grid Configuration
- **Intuitive grid input interface** - Specify grid dimensions (e.g., 3x3, 4x4)
- **Visual feedback** - Live grid overlay on uploaded images
- **Fine-tuning** - Drag grid lines to adjust positions
- **Preset options** - Quick selection for common grid sizes (2x2, 3x3, 4x4, etc.)
- **Auto-detect override** - Start with auto-detection but manually adjust as needed

### 🖼️ Smart Image Upload
- **Drag & drop interface** - Easy file uploading
- **Format support** - PNG, JPEG, GIF, WebP up to 50MB
- **Live preview** - See your image before processing
- **Error handling** - Clear feedback for invalid files

### ⚡ Real-time Processing
- **Job status polling** - Live updates during processing
- **Progress tracking** - Visual progress bar and step indicators
- **Error recovery** - Graceful error handling with retry options

### 📦 Results Management
- **Individual downloads** - Download specific icons
- **Bulk downloads** - ZIP files for all or selected icons
- **Multiple formats** - PNG and SVG export options
- **Sprite sheets** - Combined image output option

## User Flow

1. **Upload Image** → Grid configuration → Processing → Results
2. **Clear workflow** with progress indicators
3. **Back navigation** to previous steps
4. **Start new** extraction from any point

## Technology Stack

- **React 18** with TypeScript
- **Tailwind CSS** for styling
- **Radix UI** for accessible components
- **Vite** for fast development
- **React Dropzone** for file uploads
- **Axios** for API communication
- **React Hot Toast** for notifications

## Development

### Prerequisites
- Node.js 18+ 
- npm or yarn

### Installation
```bash
cd frontend
npm install
```

### Development Server
```bash
npm run dev
```

### Build for Production
```bash
npm run build
```

### Lint Code
```bash
npm run lint
```

## API Integration

The frontend communicates with the FastAPI backend through:

- `POST /api/v1/extractions/upload` - Submit extraction jobs
- `GET /api/v1/extractions/{job_id}` - Poll job status
- `GET /api/v1/extractions/{job_id}/results` - Get extraction results

## Component Architecture

### Core Components
- **App.tsx** - Main application orchestrator
- **ImageUploader** - File upload with drag & drop
- **GridConfigurator** - Manual grid configuration interface
- **ProcessingStatus** - Real-time job status display
- **ResultsDisplay** - Results grid with download options

### UI Components
- **Button, Card, Input, Label** - Reusable UI primitives
- Built with Tailwind CSS and Radix UI primitives
- Consistent design system with CSS custom properties

### Hooks
- **useExtractionJob** - API communication and job management
- Handles file uploads, polling, and result retrieval

## Grid Configuration Features

### Visual Grid Overlay
- Semi-transparent grid lines over the uploaded image
- Draggable handles for fine-tuning line positions
- Real-time preview of grid cells
- Toggle-able grid guides for better visibility

### Preset Grid Sizes
- Common layouts: 2x2, 3x3, 4x4, 2x5, 5x2, 1x5, 5x1
- One-click selection with visual icons
- Automatic grid line generation

### Manual Input
- Number inputs for rows and columns (1-20 range)
- Real-time validation and clamping
- Grid line regeneration on value changes

### Auto-Detection Integration
- API call to backend for automatic grid detection
- Override capability for manual adjustment
- Visual indicator for auto-detected vs manual grids

## Styling & Design

### Design System
- **CSS Custom Properties** for theming
- **Tailwind CSS** for utility-first styling
- **Responsive design** for mobile and desktop
- **Dark/light mode** support (via CSS variables)

### Animations
- **Smooth transitions** for state changes
- **Loading spinners** for async operations
- **Grid pulse animation** for visual feedback
- **Hover effects** for interactive elements

## Error Handling

- **File validation** - Size and format checking
- **API error handling** - Network and server errors
- **User feedback** - Toast notifications and error states
- **Retry mechanisms** - Failed job recovery

## Accessibility

- **Keyboard navigation** - Full keyboard support
- **Screen reader support** - Proper ARIA labels
- **Focus management** - Logical tab order
- **Color contrast** - WCAG compliant colors

## Performance

- **Code splitting** - Lazy loading for optimal bundles
- **Image optimization** - Efficient preview handling
- **Polling optimization** - Smart job status updates
- **Bundle optimization** - Tree shaking and minification