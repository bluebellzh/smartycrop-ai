# Frontend TypeScript Fixes Needed

The frontend has TypeScript errors that need to be fixed. Here are the main issues:

## 1. Missing Properties in Types

### Issue in `App.tsx` (line 172)
```typescript
// Error: 'backgroundType' does not exist in type '{ width: number; height: number; format: string; }'
```

**Fix**: Update the metadata type to include backgroundType:
```typescript
metadata: {
  width: number;
  height: number;
  format: string;
  backgroundType?: string; // Add this
}
```

## 2. Missing Test Dependencies

### Issues in test files
- `vi` is not defined (should import from 'vitest')
- `beforeEach` is not defined (should import from 'vitest')
- `useTranslation` mock issues

**Fix**: Add imports at the top of test files:
```typescript
import { describe, it, expect, beforeEach, vi } from 'vitest';
```

## 3. Type Mismatches in Tests

### BackgroundSelector.test.tsx
```typescript
// Error: Type 'string' is not assignable to type 'BackgroundConfig'
```

**Fix**: Use proper BackgroundConfig objects instead of strings:
```typescript
const backgroundConfig: BackgroundConfig = {
  type: 'solid',
  color: '#FFFFFF'
};
```

## 4. Missing ProcessingMode Values

### Error: Property 'BACKGROUND_REPLACE' does not exist
The ProcessingMode enum might be missing this value.

**Fix**: Add to the enum:
```typescript
export enum ProcessingMode {
  ICON = 'icon',
  BACKGROUND_REMOVE = 'background_remove',
  BACKGROUND_REPLACE = 'background_replace' // Add this
}
```

## 5. ExtractionResult Type Issues

The ExtractionResult type is missing required properties in tests.

**Fix**: Update mock data to include all required fields:
```typescript
const mockResult: ExtractionResult = {
  jobId: 'test-123',
  status: 'completed',
  mode: ProcessingMode.ICON,
  // ... other required fields
};
```

## Temporary Workaround

Since these are frontend issues unrelated to the icon extraction improvements, the best approach for now is to:

1. **Use API-only builds**: `./build-production-optimized.sh --api-only`
2. **Deploy without frontend**: The API and worker will function perfectly
3. **Fix frontend separately**: These TypeScript issues can be addressed in a separate task

## Quick Deployment

```bash
# Build API only
./build-production-optimized.sh --api-only

# Deploy using the optimized image
docker-compose -f docker-compose.production.yml up -d api celery_worker celery_beat postgres redis

# Or use the deployment script
./deploy-optimized.sh --restart
```

The icon extraction improvements are ready to use even without the frontend!