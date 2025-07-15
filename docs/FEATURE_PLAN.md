# Icon Extractor Pro - Feature Enhancement Plan

## Overview

This document outlines the planned enhancements to transform Icon Extractor into a comprehensive image processing tool with support for portrait removal, object segmentation, and background replacement.

## Core Features

### 1. Processing Modes

The application will support four distinct processing modes:

```typescript
enum ProcessingMode {
  ICON_EXTRACTION = 'icon',        // Current feature - Extract icons from sprite sheets
  PORTRAIT_REMOVAL = 'portrait',   // New - Remove background from portraits (人像抠图)
  OBJECT_SEGMENTATION = 'object',  // New - Segment and extract objects (物体分割)
  BACKGROUND_REPLACE = 'background' // New - Replace image backgrounds (背景替换)
}
```

### 2. Background Replacement

Specialized support for ID photo backgrounds with preset colors:

- **White** (#FFFFFF) - Standard white background
- **Blue** (#438EDB) - Official ID photo blue
- **Red** (#C41E3A) - Passport photo red
- **Gray** (#A8A8A8) - Professional gray
- **Custom** - Color picker for custom backgrounds

### 3. Internationalization

Full support for English (default) and Chinese languages:

- Language switcher in navigation menu
- All UI text properly translated
- Persistent language preference in localStorage
- Automatic language detection based on browser settings

## Design System Updates

### Glass Morphism Effects

Modern glass morphism design for cards and overlays:

```scss
.glass-card {
  background: rgba(255, 255, 255, 0.25);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.18);
  border-radius: 16px;
  box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.15);
}
```

### Neumorphism Elements

Soft, modern buttons with depth:

```scss
.neo-button {
  background: #e0e5ec;
  border-radius: 12px;
  box-shadow: 9px 9px 16px #a3b1c6, -9px -9px 16px #ffffff;
}
```

### Smooth Animations

- Mode switching with 3D rotation effect
- Processing pulse animation
- Result reveal with scale and fade
- Hover states with transform effects

## User Interface Updates

### 1. Mode Selector

Grid layout with icon representation for each mode:
- Responsive: 2 columns on mobile, 4 on desktop
- Neo-morphic button design
- Clear visual icons for each mode

### 2. Enhanced Upload Area

- Glass morphism card design
- Drag-and-drop with visual feedback
- File type and size validation
- Support for JPG, PNG, WEBP up to 10MB

### 3. Background Color Selector

- Visual color swatches
- Preset colors for common use cases
- Custom color picker option
- Real-time preview

### 4. Results Display

- Responsive grid layout
- Individual download options
- Batch download capability
- Background preview for replacement mode

## Technical Implementation

### Frontend Architecture

```
src/
├── components/
│   ├── ModeSelector.tsx
│   ├── BackgroundSelector.tsx
│   └── LanguageSwitcher.tsx
├── i18n/
│   ├── index.ts
│   └── locales/
│       ├── en/translation.json
│       └── zh/translation.json
└── types/
    └── processing.ts
```

### Dependencies

- **i18next**: Internationalization framework
- **react-i18next**: React bindings for i18n
- **i18next-browser-languagedetector**: Automatic language detection

### Integration Points

1. **Image Processing**: Extend existing processing pipeline to support new modes
2. **State Management**: Update Zustand stores for mode selection and background options
3. **API Updates**: Modify endpoints to accept processing mode parameter
4. **WebSocket**: Extend real-time updates for new processing types

## Mobile Responsiveness

All new features are designed mobile-first:

- Touch-friendly tap targets (minimum 44px)
- Responsive grid layouts
- Optimized for portrait and landscape orientations
- Progressive enhancement for larger screens

## Performance Considerations

- Maintain existing performance optimizations
- No additional heavy dependencies
- Lazy load mode-specific components
- Efficient state management for language switching

## Implementation Timeline

### Phase 1: Core UI Updates (Week 1)
- [ ] Implement mode selector component
- [ ] Update upload area with new design
- [ ] Add glass morphism and neumorphism styles

### Phase 2: New Features (Week 2)
- [ ] Implement background replacement UI
- [ ] Add portrait/object mode placeholders
- [ ] Create background color selector

### Phase 3: Internationalization (Week 3)
- [ ] Set up i18n infrastructure
- [ ] Create translation files
- [ ] Implement language switcher
- [ ] Update all components with translations

### Phase 4: Integration & Testing (Week 4)
- [ ] Integrate with backend processing
- [ ] Test all modes end-to-end
- [ ] Mobile responsiveness testing
- [ ] Performance optimization

## Future Considerations

While not in the current scope, these features could be considered for future releases:

1. **Advanced Editing**: Edge refinement tools for better cutouts
2. **Batch Processing**: Process multiple images simultaneously
3. **Cloud Storage**: Save processed images to cloud services
4. **API Access**: Provide API for third-party integrations
5. **More Languages**: Add support for additional languages based on user demand

## Conclusion

This plan focuses on extending Icon Extractor's capabilities while maintaining its simplicity and performance. The new features address common image processing needs, particularly for Asian markets with ID photo requirements, while the modern design system ensures a delightful user experience across all devices.