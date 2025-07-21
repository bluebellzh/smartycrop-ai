#!/usr/bin/env python3
"""Download extracted icons to verify quality"""

import os
import requests
from pathlib import Path

API_KEY = "ik_RxUkvP7rZ3Rn-Cre0aFe7FhgBsYhTSoKXvmiYpDUVso"
BASE_URL = "http://localhost:8000"

# Test extraction ID (from previous test)
extraction_id = "637fc47e-dd0e-4a87-a365-7356b77bfa0b"

def download_icons(extraction_id):
    """Download icons from a completed extraction"""
    
    headers = {"Authorization": f"Bearer {API_KEY}"}
    
    # Get extraction details
    response = requests.get(f"{BASE_URL}/api/v1/extractions/{extraction_id}/", headers=headers)
    
    if response.status_code != 200:
        print(f"Failed to get extraction: {response.status_code}")
        return
        
    data = response.json()
    
    if data['status'] != 'COMPLETED':
        print(f"Extraction not completed: {data['status']}")
        return
    
    # Create output directory
    output_dir = Path(f"downloaded_icons_{extraction_id[:8]}")
    output_dir.mkdir(exist_ok=True)
    
    print(f"Downloading {len(data['results'])} icons to {output_dir}...")
    
    # Download each icon
    for result in data['results']:
        icon_url = result['icon_url']
        icon_name = result['name']
        
        # Download icon
        icon_response = requests.get(f"{BASE_URL}{icon_url}", headers=headers)
        
        if icon_response.status_code == 200:
            icon_path = output_dir / icon_name
            with open(icon_path, 'wb') as f:
                f.write(icon_response.content)
            print(f"✅ Downloaded: {icon_name}")
        else:
            print(f"❌ Failed to download: {icon_name}")

if __name__ == "__main__":
    download_icons(extraction_id)
    print("\nCheck the downloaded_icons folder to verify background removal quality")