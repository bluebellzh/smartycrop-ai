# UI/UX Specifications

## Component Library

### 1. Mode Selection Cards

#### Visual Design
```css
/* Base card styles */
.mode-card {
  width: 280px;
  height: 200px;
  padding: 32px;
  background: #FFFFFF;
  border: 2px solid transparent;
  border-radius: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  transition: all 0.2s ease;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 16px;
}

/* Hover state */
.mode-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

/* Selected state */
.mode-card.selected {
  border-color: #3B82F6;
  background: #EFF6FF;
}

/* Icon container */
.mode-icon {
  width: 64px;
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 48px;
}

/* Text styles */
.mode-title {
  font-size: 18px;
  font-weight: 600;
  color: #111827;
  margin-bottom: 4px;
}

.mode-description {
  font-size: 14px;
  color: #6B7280;
  text-align: center;
}
```

#### Component Structure
```jsx
<div className="mode-card">
  <div className="mode-icon">🎯</div>
  <h3 className="mode-title">Icon Extract</h3>
  <p className="mode-description">Extract icons from layouts</p>
</div>
```

### 2. Upload Zone

#### Design Specifications
- **Default State**: Dashed border, subtle background
- **Hover State**: Solid border, darker background
- **Dragging State**: Blue border, blue tinted background
- **Error State**: Red border, error message

```css
/* Upload zone styles */
.upload-zone {
  width: 100%;
  max-width: 600px;
  height: 300px;
  border: 2px dashed #D1D5DB;
  border-radius: 16px;
  background: #F9FAFB;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 16px;
  transition: all 0.2s ease;
  cursor: pointer;
}

.upload-zone:hover {
  border-color: #9CA3AF;
  background: #F3F4F6;
}

.upload-zone.dragging {
  border-color: #3B82F6;
  border-style: solid;
  background: #EFF6FF;
}

.upload-zone.error {
  border-color: #EF4444;
  background: #FEF2F2;
}

/* Upload icon */
.upload-icon {
  width: 48px;
  height: 48px;
  color: #6B7280;
}

/* Upload text */
.upload-text {
  font-size: 16px;
  font-weight: 500;
  color: #374151;
}

.upload-subtext {
  font-size: 14px;
  color: #6B7280;
}
```

### 3. Progress Indicator

#### Linear Progress Bar
```css
.progress-container {
  width: 100%;
  max-width: 400px;
  margin: 0 auto;
}

.progress-bar {
  width: 100%;
  height: 8px;
  background: #E5E7EB;
  border-radius: 9999px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #8B5CF6 0%, #3B82F6 100%);
  border-radius: 9999px;
  transition: width 0.3s ease;
}

.progress-text {
  margin-top: 12px;
  text-align: center;
  font-size: 14px;
  color: #6B7280;
}
```

### 4. Background Options

#### Radio Button Group
```css
.bg-options-container {
  width: 100%;
  max-width: 400px;
  background: #FFFFFF;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.bg-option {
  display: flex;
  align-items: center;
  padding: 16px;
  border-radius: 8px;
  cursor: pointer;
  transition: background 0.2s ease;
}

.bg-option:hover {
  background: #F9FAFB;
}

.bg-radio {
  width: 20px;
  height: 20px;
  border: 2px solid #D1D5DB;
  border-radius: 50%;
  margin-right: 12px;
  position: relative;
}

.bg-radio.selected {
  border-color: #3B82F6;
}

.bg-radio.selected::after {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 10px;
  height: 10px;
  background: #3B82F6;
  border-radius: 50%;
}

.bg-label {
  font-size: 16px;
  color: #374151;
  flex: 1;
}

.color-preview {
  width: 24px;
  height: 24px;
  border-radius: 4px;
  border: 1px solid #E5E7EB;
}
```

### 5. Buttons

#### Primary Button
```css
.btn-primary {
  padding: 12px 24px;
  background: linear-gradient(135deg, #8B5CF6 0%, #3B82F6 100%);
  color: #FFFFFF;
  font-size: 16px;
  font-weight: 600;
  border: none;
  border-radius: 9999px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn-primary:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4);
}

.btn-primary:active {
  transform: translateY(0);
}

.btn-primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  transform: none;
}
```

#### Secondary Button
```css
.btn-secondary {
  padding: 12px 24px;
  background: #FFFFFF;
  color: #374151;
  font-size: 16px;
  font-weight: 600;
  border: 2px solid #E5E7EB;
  border-radius: 9999px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn-secondary:hover {
  background: #F9FAFB;
  border-color: #D1D5DB;
}
```

## Layout Specifications

### Container Widths
- **Max Width**: 1200px
- **Padding**: 24px (mobile), 48px (desktop)
- **Content Max Width**: 800px for forms

### Grid System
```css
.mode-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
  margin: 48px 0;
}

@media (max-width: 768px) {
  .mode-grid {
    grid-template-columns: 1fr;
    gap: 16px;
    margin: 24px 0;
  }
}
```

### Spacing Scale
```css
/* Spacing variables */
:root {
  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-5: 20px;
  --space-6: 24px;
  --space-8: 32px;
  --space-10: 40px;
  --space-12: 48px;
  --space-16: 64px;
  --space-20: 80px;
  --space-24: 96px;
}
```

## Animation Specifications

### Transitions
```css
/* Standard transitions */
.transition-all {
  transition: all 0.2s ease;
}

.transition-transform {
  transition: transform 0.2s ease;
}

.transition-colors {
  transition: background-color 0.2s ease, 
              border-color 0.2s ease, 
              color 0.2s ease;
}
```

### Loading Animation
```css
@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

.loading-pulse {
  animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.loading-spin {
  animation: spin 1s linear infinite;
}
```

## Typography Scale

```css
/* Font sizes */
.text-xs { font-size: 12px; line-height: 16px; }
.text-sm { font-size: 14px; line-height: 20px; }
.text-base { font-size: 16px; line-height: 24px; }
.text-lg { font-size: 18px; line-height: 28px; }
.text-xl { font-size: 20px; line-height: 28px; }
.text-2xl { font-size: 24px; line-height: 32px; }
.text-3xl { font-size: 30px; line-height: 36px; }
.text-4xl { font-size: 36px; line-height: 40px; }

/* Font weights */
.font-normal { font-weight: 400; }
.font-medium { font-weight: 500; }
.font-semibold { font-weight: 600; }
.font-bold { font-weight: 700; }
```

## Color Usage Guidelines

### Primary Actions
- Buttons: Gradient (#8B5CF6 → #3B82F6)
- Links: #3B82F6
- Selected states: #3B82F6

### Neutral Elements
- Backgrounds: #FFFFFF, #F9FAFB, #F3F4F6
- Borders: #E5E7EB, #D1D5DB
- Text: #111827 (primary), #374151 (secondary), #6B7280 (tertiary)

### Semantic Colors
- Success: #10B981
- Error: #EF4444
- Warning: #F59E0B
- Info: #3B82F6

## Responsive Breakpoints

```css
/* Mobile first approach */
/* Default: Mobile (< 768px) */

/* Tablet */
@media (min-width: 768px) {
  /* Tablet styles */
}

/* Desktop */
@media (min-width: 1024px) {
  /* Desktop styles */
}

/* Large Desktop */
@media (min-width: 1280px) {
  /* Large desktop styles */
}
```

## Accessibility Checklist

- ✅ All interactive elements have focus states
- ✅ Color contrast ratio ≥ 4.5:1 for normal text
- ✅ Color contrast ratio ≥ 3:1 for large text
- ✅ All images have alt text
- ✅ Form inputs have associated labels
- ✅ Error messages are announced to screen readers
- ✅ Keyboard navigation works throughout
- ✅ Touch targets are at least 44x44px
- ✅ Loading states are announced
- ✅ Success/error states have appropriate ARIA labels