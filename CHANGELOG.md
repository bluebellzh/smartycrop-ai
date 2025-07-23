# Changelog

All notable changes to Icon Extractor Pro will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.2.0] - 2024-07-23

### Added
- **User Authentication System**: Complete user management with JWT-based authentication
- **Points-Based Billing**: Pay-per-use system with points deducted only after successful extraction
- **OAuth Integration**: Login with Google, Facebook, and Apple
- **Subscription Plans**: Monthly subscriptions with included points
- **Payment Integration**: Stripe integration for purchasing points and subscriptions
- **User Dashboard**: View usage statistics, transaction history, and manage account
- **API Key Management**: Create and manage API keys for programmatic access
- **Automatic UI Updates**: Points balance refreshes automatically after extraction

### Changed
- **Points Deduction Timing**: Points are now deducted only after successful job completion
- **Anonymous Access**: Still available but results are watermarked
- **Database Schema**: Added user management tables (users, subscriptions, payments, points_transactions)
- **API Authentication**: Now supports both JWT tokens and API keys
- **Frontend**: Added login/register flows and user dashboard

### Fixed
- Fixed 422 errors when submitting extractions with multipart/form-data
- Fixed JWT token validation to use standard "sub" claim
- Fixed database transaction management issues
- Fixed import errors for PointsTransaction model in worker
- Fixed Content-Type header handling for file uploads

### Technical Details
- Migrated from FastAPI simple auth to comprehensive user management
- Added Alembic for database migrations
- Consolidated requirements files into single requirements.txt
- Improved error handling and validation
- Added proper async/await patterns throughout

## [2.1.0] - 2024-01-15

### Added
- Background removal and replacement features
- Two-phase processing for portrait/object modes
- Support for custom backgrounds (color, gradient, pattern, image)
- WebSocket support for real-time job updates
- Batch processing capabilities

### Changed
- Improved AI model performance with ONNX optimization
- Enhanced edge detection for better extraction quality
- Reduced memory usage with smart model loading

### Fixed
- Memory leaks in long-running worker processes
- Edge artifacts in portrait mode
- Grid detection accuracy improvements

## [2.0.0] - 2023-11-01

### Added
- AI-powered extraction modes (portrait, object)
- Production-optimized extractor with ONNX models
- Kubernetes deployment support
- Prometheus metrics integration
- Advanced grid customization

### Changed
- Complete rewrite of extraction engine
- Migrated from OpenCV-only to AI-enhanced processing
- Improved API structure and error handling

### Breaking Changes
- API endpoints restructured under /api/v1
- Changed extraction job schema
- Updated webhook payload format

## [1.0.0] - 2023-06-01

### Initial Release
- Basic icon extraction from grid layouts
- PNG and SVG export formats
- Simple API with API key authentication
- Docker deployment support
- Basic web interface