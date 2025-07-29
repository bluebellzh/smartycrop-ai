# SmartCrop Web - Next.js 15 Frontend

Modern, responsive frontend for IconExtractor built with Next.js 15, React 19, and Tailwind CSS.

## Overview

SmartCrop Web is the new frontend application for IconExtractor, providing a professional UI for AI-powered image processing with three main modes:
- **Icon Extraction**: Extract icons from grids and sprite sheets
- **Portrait Background Removal**: Remove backgrounds from portraits
- **Object Segmentation**: Extract objects from complex backgrounds

## Tech Stack

- **Framework**: Next.js 15.4.3 with App Router
- **UI Library**: React 19.1.0
- **Styling**: Tailwind CSS v4 with custom design system
- **Components**: Radix UI primitives with custom styling
- **Animations**: Framer Motion
- **State Management**: React Context API
- **Authentication**: JWT-based with automatic token refresh

## Features

- 🎨 **Professional Marketing Homepage**: Animated hero section with mode showcases
- 🔐 **Authentication System**: Email/password and OAuth support
- 💳 **Payment Integration**: Points system with Stripe integration
- 📊 **User Dashboard**: Profile management, usage statistics, payment history
- 🎯 **Three Processing Modes**: Icon, Portrait, and Object extraction
- 🎨 **Background Options**: Custom backgrounds for portrait mode
- 📱 **Responsive Design**: Mobile-first approach with adaptive layouts
- ⚡ **Real-time Updates**: WebSocket integration for processing status
- 🌐 **Internationalization**: Multi-language support (English, Chinese)

## Getting Started

### Prerequisites

- Node.js 20+
- npm or yarn
- Backend API running on port 8000

### Installation

```bash
# Install dependencies
npm install

# Configure environment file
# The .env file contains all configuration
vim .env
```

**Note**: The project uses a single `.env` file instead of multiple environment-specific files (like `.env.local`, `.env.development`, etc.). The `.env` file contains all configuration options with comments indicating which values to use for development vs production.

```bash
# Update environment variables
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1  # For production: https://api.smartcrop.ai/api/v1
NEXT_PUBLIC_SITE_URL=http://localhost:3000       # For production: https://app.smartcrop.ai
```

### Development

```bash
# Run development server
npm run dev

# Build for production
npm run build

# Start production server
npm start

# Run linting
npm run lint
```

## Docker Development

The frontend is configured to run in Docker as part of the main application:

```bash
# Start with Docker Compose
docker-compose up -d frontend

# View logs
docker-compose logs -f frontend

# Access at http://localhost:3000
```

See [Frontend Docker Documentation](../docs/FRONTEND_DOCKER.md) for detailed Docker configuration.

## Project Structure

```
smartcrop-web/
├── src/
│   ├── app/                    # Next.js App Router pages
│   │   ├── layout.tsx         # Root layout with providers
│   │   ├── page.tsx           # Homepage
│   │   ├── extract/           # Extraction flow pages
│   │   ├── dashboard/         # User dashboard
│   │   ├── admin/             # Admin panel
│   │   └── api/               # API route handlers
│   ├── components/
│   │   ├── ui/                # Reusable UI components
│   │   ├── marketing/         # Marketing page components
│   │   ├── admin/             # Admin components
│   │   └── extract/           # Extraction flow components
│   ├── contexts/              # React contexts
│   ├── hooks/                 # Custom React hooks
│   ├── lib/                   # Utility functions
│   ├── types/                 # TypeScript type definitions
│   └── i18n/                  # Internationalization
├── public/                    # Static assets
├── Dockerfile                 # Multi-stage Docker build
└── next.config.ts            # Next.js configuration
```

## Key Components

### Authentication
- `AuthContext`: Global authentication state management
- `useAuth`: Hook for accessing auth state and methods
- Automatic token refresh with axios interceptors

### UI Components
- Built on Radix UI primitives
- Custom design system with consistent styling
- Accessible and keyboard navigable

### Processing Flow
1. **Mode Selection**: Choose between Icon, Portrait, or Object mode
2. **Image Upload**: Drag-and-drop or file selection
3. **Configuration**: Mode-specific options (grid, background, etc.)
4. **Processing**: Real-time status updates via WebSocket
5. **Results**: Download individual files or bulk ZIP

## Configuration

### Environment Variables

```env
# API Configuration
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1

# Site Configuration  
NEXT_PUBLIC_SITE_URL=http://localhost:3000

# Feature Flags (optional)
NEXT_PUBLIC_ENABLE_OAUTH=true
NEXT_PUBLIC_ENABLE_PAYMENTS=true
```

### Next.js Configuration

Key settings in `next.config.ts`:
- Image optimization for API-served images
- TypeScript and ESLint configuration
- Development server binding for Docker

## Common Issues

### Port Conflicts
If port 3000 is already in use:
```bash
# Find process using port
lsof -i :3000

# Kill the process
kill <PID>
```

### Missing Dependencies
If you see errors about missing UI components:
```bash
# Ensure all dependencies are installed
npm ci

# Rebuild if necessary
npm run build
```

### Docker Volume Issues
If changes aren't reflected in Docker:
- Ensure `/app/.next` is NOT in volume mounts
- Restart the container after changes

## Migration from Old Frontend

If migrating from the previous Vite-based frontend:

1. **Update API calls**: New endpoints use `/api/v1` prefix
2. **Update authentication**: New JWT-based system
3. **Component migration**: Most components have been rewritten
4. **Routing**: Update from React Router to Next.js App Router
5. **State management**: Context API instead of Zustand

## Development Tips

1. **Hot Reload**: Works automatically in development
2. **Type Safety**: Use TypeScript for all new code
3. **Component Library**: Check existing UI components before creating new ones
4. **API Integration**: Use the provided hooks for API calls
5. **Error Handling**: Implement proper error boundaries
6. **Performance**: Use Next.js Image component for images

## Contributing

1. Follow the existing code style
2. Write meaningful commit messages
3. Add tests for new features
4. Update documentation as needed
5. Ensure all linting passes

## Resources

- [Next.js Documentation](https://nextjs.org/docs)
- [Tailwind CSS](https://tailwindcss.com/docs)
- [Radix UI](https://www.radix-ui.com/docs/primitives)
- [Framer Motion](https://www.framer.com/motion/)

## Support

For issues or questions:
- Check [Frontend Docker Documentation](../docs/FRONTEND_DOCKER.md)
- Review [API Documentation](http://localhost:8000/docs)
- Open an issue in the repository