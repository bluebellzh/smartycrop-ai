# Build stage
FROM node:20-alpine AS builder

WORKDIR /app

# Accept build arguments for environment variables
ARG NEXT_PUBLIC_API_URL
ARG NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY
ARG NEXT_PUBLIC_APPLE_CLIENT_ID
ARG NEXT_PUBLIC_APPLE_REDIRECT_URI
ARG NEXT_PUBLIC_MONTHLY_POINTS
ARG NEXT_PUBLIC_MONTHLY_PRICE
ARG NEXT_PUBLIC_ANNUAL_PRICE
ARG NEXT_PUBLIC_POINTS_PACKAGE_SMALL
ARG NEXT_PUBLIC_POINTS_PACKAGE_MEDIUM
ARG NEXT_PUBLIC_POINTS_PACKAGE_LARGE
ARG NEXT_PUBLIC_POINTS_PRICE_SMALL
ARG NEXT_PUBLIC_POINTS_PRICE_MEDIUM
ARG NEXT_PUBLIC_POINTS_PRICE_LARGE
ARG NODE_ENV=production

# Copy package files
COPY package*.json ./

# Install all dependencies (including devDependencies for build)
# Don't set NODE_ENV=production here as it prevents devDependencies installation
RUN npm ci

# Copy all files
COPY . .

# Build the application with production environment
ENV NODE_ENV=production
ENV NEXT_PUBLIC_API_URL=${NEXT_PUBLIC_API_URL}
ENV NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY=${NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY}
ENV NEXT_PUBLIC_APPLE_CLIENT_ID=${NEXT_PUBLIC_APPLE_CLIENT_ID}
ENV NEXT_PUBLIC_APPLE_REDIRECT_URI=${NEXT_PUBLIC_APPLE_REDIRECT_URI}
ENV NEXT_PUBLIC_MONTHLY_POINTS=${NEXT_PUBLIC_MONTHLY_POINTS}
ENV NEXT_PUBLIC_MONTHLY_PRICE=${NEXT_PUBLIC_MONTHLY_PRICE}
ENV NEXT_PUBLIC_ANNUAL_PRICE=${NEXT_PUBLIC_ANNUAL_PRICE}
ENV NEXT_PUBLIC_POINTS_PACKAGE_SMALL=${NEXT_PUBLIC_POINTS_PACKAGE_SMALL}
ENV NEXT_PUBLIC_POINTS_PACKAGE_MEDIUM=${NEXT_PUBLIC_POINTS_PACKAGE_MEDIUM}
ENV NEXT_PUBLIC_POINTS_PACKAGE_LARGE=${NEXT_PUBLIC_POINTS_PACKAGE_LARGE}
ENV NEXT_PUBLIC_POINTS_PRICE_SMALL=${NEXT_PUBLIC_POINTS_PRICE_SMALL}
ENV NEXT_PUBLIC_POINTS_PRICE_MEDIUM=${NEXT_PUBLIC_POINTS_PRICE_MEDIUM}
ENV NEXT_PUBLIC_POINTS_PRICE_LARGE=${NEXT_PUBLIC_POINTS_PRICE_LARGE}
RUN npm run build

# Production stage
FROM node:20-alpine AS production

WORKDIR /app

# Set production environment
ENV NODE_ENV=production

# Copy package files
COPY package*.json ./

# Install only production dependencies (now includes TypeScript)
RUN npm ci --only=production

# Copy built application
COPY --from=builder /app/.next ./.next
COPY --from=builder /app/public ./public
COPY --from=builder /app/next.config.ts ./
COPY --from=builder /app/tsconfig.json ./

# Expose port
EXPOSE 3000

# Ensure production mode
ENV NODE_ENV=production

# Start the application explicitly with production command
CMD ["node_modules/.bin/next", "start", "-H", "0.0.0.0"]

# Development stage
FROM node:20-alpine AS development

WORKDIR /app

# Copy package files
COPY package*.json ./

# Install all dependencies
RUN npm ci

# Copy all files
COPY . .

# Expose port
EXPOSE 3000

# Start development server
CMD ["npm", "run", "dev"]