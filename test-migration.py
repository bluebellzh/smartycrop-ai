#!/usr/bin/env python3
"""
Test script to check migration compatibility
"""
import os
import sys
import subprocess

def run_command(cmd, cwd=None):
    """Run a command and return the result"""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd)
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def main():
    print("Testing migration compatibility...")
    
    # Set environment variables
    os.environ['DATABASE_URL'] = 'postgresql://postgres:admin123@postgres:5432/iconextractor'
    
    # Change to project directory
    project_dir = "/Users/haiyanzhang/dev/iconExtractor"
    os.chdir(project_dir)
    
    # Stop existing containers
    print("Stopping existing containers...")
    success, stdout, stderr = run_command("docker-compose -f docker-compose.production.yml down --volumes")
    if not success:
        print(f"Warning: Failed to stop containers: {stderr}")
    
    # Start PostgreSQL
    print("Starting PostgreSQL...")
    success, stdout, stderr = run_command("docker-compose -f docker-compose.production.yml up -d postgres")
    if not success:
        print(f"Error starting PostgreSQL: {stderr}")
        return False
    
    # Wait for PostgreSQL to be ready
    print("Waiting for PostgreSQL...")
    import time
    time.sleep(10)
    
    # Test migration
    print("Running migration...")
    success, stdout, stderr = run_command("docker-compose -f docker-compose.production.yml run --rm api python -m alembic upgrade head")
    
    if success:
        print("✅ Migration completed successfully!")
        print(f"Output: {stdout}")
        return True
    else:
        print(f"❌ Migration failed: {stderr}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)