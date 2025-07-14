#!/usr/bin/env python3
"""
Migration script to move files from local storage to S3
"""
import os
import sys
import argparse
from pathlib import Path
import boto3
from botocore.exceptions import NoCredentialsError

def migrate_files(source_dir, bucket_name, s3_client=None):
    """
    Migrate files from local storage to S3
    
    Args:
        source_dir: Local directory path
        bucket_name: S3 bucket name
        s3_client: Optional S3 client (for testing)
    """
    source_path = Path(source_dir)
    if not source_path.exists():
        print(f"❌ Source directory not found: {source_dir}")
        return False
    
    # Initialize S3 client if not provided
    if s3_client is None:
        try:
            s3_client = boto3.client('s3')
        except NoCredentialsError:
            print("❌ AWS credentials not found. Please configure AWS CLI or set environment variables.")
            return False
    
    # Count files
    files = list(source_path.rglob("*"))
    file_count = sum(1 for f in files if f.is_file())
    
    print(f"📁 Found {file_count} files to migrate")
    
    # Migrate each file
    migrated = 0
    failed = 0
    
    for file_path in files:
        if file_path.is_file():
            # Calculate S3 key (relative path from source)
            relative_path = file_path.relative_to(source_path)
            s3_key = str(relative_path)
            
            try:
                # Upload to S3
                print(f"⬆️  Uploading {s3_key}...", end="")
                s3_client.upload_file(
                    str(file_path),
                    bucket_name,
                    s3_key
                )
                print(" ✅")
                migrated += 1
            except Exception as e:
                print(f" ❌ Error: {e}")
                failed += 1
    
    # Summary
    print(f"\n📊 Migration complete!")
    print(f"✅ Successfully migrated: {migrated} files")
    if failed > 0:
        print(f"❌ Failed: {failed} files")
    
    return failed == 0

def main():
    parser = argparse.ArgumentParser(description="Migrate local storage to S3")
    parser.add_argument("--source", required=True, help="Source directory path")
    parser.add_argument("--bucket", required=True, help="S3 bucket name")
    parser.add_argument("--profile", help="AWS profile to use")
    parser.add_argument("--endpoint-url", help="S3 endpoint URL (for S3-compatible services)")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be migrated without doing it")
    
    args = parser.parse_args()
    
    if args.dry_run:
        print("🔍 DRY RUN MODE - No files will be uploaded")
        source_path = Path(args.source)
        if source_path.exists():
            files = list(source_path.rglob("*"))
            file_count = sum(1 for f in files if f.is_file())
            print(f"Would migrate {file_count} files from {args.source} to s3://{args.bucket}")
            for f in files[:10]:  # Show first 10 files
                if f.is_file():
                    print(f"  - {f.relative_to(source_path)}")
            if file_count > 10:
                print(f"  ... and {file_count - 10} more files")
        return
    
    # Configure AWS session if profile specified
    if args.profile:
        boto3.setup_default_session(profile_name=args.profile)
    
    # Create S3 client with custom endpoint if specified
    client_args = {}
    if args.endpoint_url:
        client_args['endpoint_url'] = args.endpoint_url
    
    s3_client = boto3.client('s3', **client_args)
    
    # Run migration
    success = migrate_files(args.source, args.bucket, s3_client)
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()