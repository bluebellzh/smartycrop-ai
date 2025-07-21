#!/usr/bin/env python3
"""
Debug migration script to identify and fix enum issues
"""
import os
import sys
import subprocess
import time

def run_command(cmd, cwd=None):
    """Run a command and return the result"""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd)
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def main():
    print("🔍 Debugging migration issues...")
    
    # Set environment variables
    os.environ['DATABASE_URL'] = 'postgresql://postgres:admin123@postgres:5432/iconextractor'
    
    # Change to project directory
    project_dir = "/Users/haiyanzhang/dev/iconExtractor"
    os.chdir(project_dir)
    
    # Stop existing containers and remove volumes
    print("🛑 Stopping all containers and removing volumes...")
    success, stdout, stderr = run_command("docker-compose -f docker-compose.production.yml down --volumes")
    if not success:
        print(f"Warning: Failed to stop containers: {stderr}")
    
    # Remove any existing images to force rebuild
    print("🧹 Cleaning up Docker images...")
    run_command("docker system prune -f")
    
    # Build fresh images
    print("🏗️  Building fresh Docker images...")
    success, stdout, stderr = run_command("docker-compose -f docker-compose.production.yml build --no-cache api")
    if not success:
        print(f"Error building images: {stderr}")
        return False
    
    # Start PostgreSQL
    print("🐘 Starting PostgreSQL...")
    success, stdout, stderr = run_command("docker-compose -f docker-compose.production.yml up -d postgres")
    if not success:
        print(f"Error starting PostgreSQL: {stderr}")
        return False
    
    # Wait for PostgreSQL to be ready
    print("⏳ Waiting for PostgreSQL to be ready...")
    time.sleep(15)
    
    # Check if PostgreSQL is accepting connections
    print("🔍 Checking PostgreSQL connection...")
    success, stdout, stderr = run_command("docker-compose -f docker-compose.production.yml exec -T postgres pg_isready -U postgres")
    if not success:
        print(f"PostgreSQL not ready: {stderr}")
        return False
    
    print("✅ PostgreSQL is ready!")
    
    # Drop and recreate database
    print("🗑️  Dropping and recreating database...")
    success, stdout, stderr = run_command("docker-compose -f docker-compose.production.yml exec -T postgres psql -U postgres -c \"DROP DATABASE IF EXISTS iconextractor;\"")
    if not success:
        print(f"Warning: Failed to drop database: {stderr}")
    
    success, stdout, stderr = run_command("docker-compose -f docker-compose.production.yml exec -T postgres psql -U postgres -c \"CREATE DATABASE iconextractor;\"")
    if not success:
        print(f"Error creating database: {stderr}")
        return False
    
    # Check migration files
    print("📋 Checking migration files...")
    success, stdout, stderr = run_command("docker-compose -f docker-compose.production.yml run --rm api python -m alembic current")
    print(f"Current migration: {stdout}")
    
    success, stdout, stderr = run_command("docker-compose -f docker-compose.production.yml run --rm api python -m alembic show heads")
    print(f"Available heads: {stdout}")
    
    # Run migration with verbose output
    print("🔧 Running migration with verbose output...")
    success, stdout, stderr = run_command("docker-compose -f docker-compose.production.yml run --rm api python -m alembic upgrade head --sql")
    print(f"SQL that would be executed: {stdout}")
    
    # Actually run the migration
    print("🚀 Running actual migration...")
    success, stdout, stderr = run_command("docker-compose -f docker-compose.production.yml run --rm api python -m alembic upgrade head")
    
    if success:
        print("✅ Migration completed successfully!")
        print(f"Output: {stdout}")
        
        # Verify tables were created
        print("🔍 Verifying tables were created...")
        success, stdout, stderr = run_command("docker-compose -f docker-compose.production.yml exec -T postgres psql -U postgres -d iconextractor -c \"\\dt\"")
        print(f"Tables in database: {stdout}")
        
        # Verify enums were created
        print("🔍 Verifying enums were created...")
        success, stdout, stderr = run_command("docker-compose -f docker-compose.production.yml exec -T postgres psql -U postgres -d iconextractor -c \"\\dT\"")
        print(f"Types in database: {stdout}")
        
        return True
    else:
        print(f"❌ Migration failed: {stderr}")
        print(f"Stdout: {stdout}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)