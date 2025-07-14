#!/usr/bin/env python3
"""Test lite API with custom grid lines"""

import requests
import json
import time
from pathlib import Path

# API base URL
BASE_URL = "http://localhost:8000"

def test_custom_grid_extraction():
    """Test extraction with custom grid lines"""
    print("🧪 Testing Lite API with custom grid lines")
    print("=" * 50)
    
    # Image file
    image_path = Path("animal_moods.jpeg")
    if not image_path.exists():
        print("❌ Test image not found: animal_moods.jpeg")
        return
    
    # Custom grid lines configuration
    custom_grid_lines = {
        "horizontal": [
            {"id": "h-1", "position": 25.0},  # First horizontal line at 25%
            {"id": "h-2", "position": 50.0},  # Second horizontal line at 50%
            {"id": "h-3", "position": 75.0}   # Third horizontal line at 75%
        ],
        "vertical": [
            {"id": "v-1", "position": 25.0},  # First vertical line at 25%
            {"id": "v-2", "position": 50.0},  # Second vertical line at 50%
            {"id": "v-3", "position": 75.0}   # Third vertical line at 75%
        ]
    }
    
    # Create extraction job
    print("\n📤 Creating extraction job with custom grid lines...")
    with open(image_path, "rb") as f:
        files = {"file": (image_path.name, f, "image/jpeg")}
        data = {
            "grid_rows": 4,
            "grid_cols": 4,
            "custom_grid_lines": json.dumps(custom_grid_lines)
        }
        
        response = requests.post(f"{BASE_URL}/api/v1/extractions/", files=files, data=data)
    
    if response.status_code != 200:
        print(f"❌ Failed to create job: {response.status_code}")
        print(response.text)
        return
    
    job_data = response.json()
    job_id = job_data["jobId"]
    print(f"✅ Job created: {job_id}")
    
    # Poll for completion
    print("\n⏳ Waiting for extraction to complete...")
    max_attempts = 30
    for i in range(max_attempts):
        response = requests.get(f"{BASE_URL}/api/v1/extractions/{job_id}")
        if response.status_code != 200:
            print(f"❌ Failed to get job status: {response.status_code}")
            return
        
        status_data = response.json()
        status = status_data["status"]
        progress = status_data.get("progress", 0)
        
        print(f"   Status: {status}, Progress: {progress}%", end="\r")
        
        if status == "completed":
            print("\n✅ Extraction completed!")
            break
        elif status == "failed":
            print(f"\n❌ Extraction failed: {status_data.get('error', 'Unknown error')}")
            return
        
        time.sleep(1)
    else:
        print("\n❌ Timeout waiting for extraction")
        return
    
    # Get results
    print("\n📥 Fetching results...")
    response = requests.get(f"{BASE_URL}/api/v1/extractions/{job_id}/results")
    if response.status_code != 200:
        print(f"❌ Failed to get results: {response.status_code}")
        return
    
    results = response.json()
    print(f"\n✨ Results:")
    print(f"   Grid: {results['gridInfo']['rows']}x{results['gridInfo']['cols']}")
    print(f"   Icons extracted: {len(results['icons'])}")
    print(f"   Background: {results['gridInfo']['detectedBackground']['type']}")
    
    # Check if custom grid lines were used
    # Read the metadata file to verify
    metadata_path = Path(f"storage/results/{job_id}/metadata.json")
    if metadata_path.exists():
        with open(metadata_path) as f:
            metadata = json.load(f)
        
        if "custom_grid_lines" in metadata:
            print(f"\n✅ Custom grid lines were used in extraction!")
            print(f"   Extraction method: {metadata.get('extraction_method', 'unknown')}")
        else:
            print(f"\n⚠️  Custom grid lines may not have been used")
            print(f"   Extraction method: {metadata.get('extraction_method', 'unknown')}")
    
    print("\n✨ Test completed successfully!")

if __name__ == "__main__":
    test_custom_grid_extraction()