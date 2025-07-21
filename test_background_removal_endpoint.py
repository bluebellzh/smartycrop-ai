#!/usr/bin/env python3
"""
Test the background removal endpoint with portrait.jpeg

This script tests the improved background removal implementation by:
1. Uploading portrait.jpeg to the API
2. Monitoring the job progress
3. Downloading and analyzing the result
4. Comparing quality metrics
"""

import requests
import time
import json
from pathlib import Path
from PIL import Image
import numpy as np
import io
import base64
from datetime import datetime


class BackgroundRemovalTester:
    def __init__(self, api_base_url="http://localhost:8000"):
        self.api_base_url = api_base_url
        self.headers = {"accept": "application/json"}
        
    def test_portrait_removal(self, image_path: str):
        """Test background removal on a portrait image"""
        print(f"🎯 Testing Background Removal API")
        print(f"📸 Image: {image_path}")
        print("=" * 60)
        
        # Step 1: Upload the image
        print("\n1️⃣ Uploading image...")
        job_data = self._upload_image(image_path)
        
        if not job_data:
            print("❌ Failed to create job")
            return False
            
        job_id = job_data.get("id")
        print(f"✅ Job created: {job_id}")
        
        # Step 2: Poll for completion
        print("\n2️⃣ Processing...")
        result = self._poll_job_status(job_id)
        
        if not result:
            print("❌ Job failed or timed out")
            return False
            
        # Step 3: Download and analyze result
        print("\n3️⃣ Analyzing results...")
        self._analyze_result(result, image_path)
        
        return True
    
    def _upload_image(self, image_path: str):
        """Upload image and create background removal job"""
        
        # Read image file
        with open(image_path, 'rb') as f:
            files = {'file': (Path(image_path).name, f, 'image/jpeg')}
            
            # Create extraction job with background removal
            response = requests.post(
                f"{self.api_base_url}/api/v1/extractions/remove-background",
                files=files,
                data={
                    'export_formats': 'png',
                    'processing_step': 'REMOVE'  # Just remove background
                }
            )
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"❌ Upload failed: {response.status_code}")
            print(f"Response: {response.text}")
            return None
    
    def _poll_job_status(self, job_id: str, max_wait: int = 60):
        """Poll job status until completion"""
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            response = requests.get(
                f"{self.api_base_url}/api/v1/extractions/{job_id}",
                headers=self.headers
            )
            
            if response.status_code == 200:
                job_data = response.json()
                status = job_data.get("status")
                progress = job_data.get("progress", 0)
                
                print(f"\r⏳ Status: {status} | Progress: {progress:.1f}%", end="", flush=True)
                
                if status == "completed":
                    print("\n✅ Processing completed!")
                    return job_data
                elif status == "failed":
                    print(f"\n❌ Processing failed: {job_data.get('error_message')}")
                    return None
                    
            time.sleep(2)
        
        print("\n⏰ Timeout waiting for job completion")
        return None
    
    def _analyze_result(self, job_data: dict, original_path: str):
        """Download and analyze the processed image"""
        
        # Get result URL
        intermediate_result = job_data.get("intermediate_result", {})
        preview_url = intermediate_result.get("preview_url")
        
        if not preview_url:
            print("❌ No preview URL found")
            return
            
        # Download processed image
        print(f"📥 Downloading result...")
        response = requests.get(preview_url)
        
        if response.status_code != 200:
            print(f"❌ Failed to download result: {response.status_code}")
            return
            
        # Save result
        output_path = "portrait_background_removed.png"
        with open(output_path, 'wb') as f:
            f.write(response.content)
        print(f"💾 Saved: {output_path}")
        
        # Analyze quality
        self._analyze_quality(response.content, original_path)
        
        # Print processing details
        print("\n📊 Processing Details:")
        print(f"   • Processing time: {job_data.get('processing_time_ms', 0)}ms")
        print(f"   • Model info: {intermediate_result.get('processing_details', 'N/A')}")
        
    def _analyze_quality(self, processed_data: bytes, original_path: str):
        """Analyze the quality of background removal"""
        
        # Load images
        processed_img = Image.open(io.BytesIO(processed_data))
        original_img = Image.open(original_path)
        
        print("\n🔍 Quality Analysis:")
        print(f"   • Original size: {original_img.size}")
        print(f"   • Processed size: {processed_img.size}")
        print(f"   • Mode: {processed_img.mode}")
        
        if processed_img.mode == "RGBA":
            # Analyze alpha channel
            alpha = np.array(processed_img)[:, :, 3]
            
            # Calculate metrics
            transparent_pixels = np.sum(alpha == 0)
            opaque_pixels = np.sum(alpha == 255)
            edge_pixels = np.sum((alpha > 0) & (alpha < 255))
            total_pixels = alpha.size
            
            transparency_ratio = transparent_pixels / total_pixels
            edge_ratio = edge_pixels / total_pixels
            opaque_ratio = opaque_pixels / total_pixels
            
            print(f"\n📈 Alpha Channel Metrics:")
            print(f"   • Background removed: {transparency_ratio:.1%}")
            print(f"   • Subject preserved: {opaque_ratio:.1%}")
            print(f"   • Edge pixels: {edge_ratio:.1%}")
            
            # Edge quality assessment
            print(f"\n🎨 Edge Quality:")
            if edge_ratio < 0.01:
                print("   ⚠️  Very few edge pixels - might be too harsh")
            elif edge_ratio < 0.05:
                print("   ✅ Good - smooth transitions")
            else:
                print("   ⚠️  Many edge pixels - might be rough")
                
            # Check for common issues
            print(f"\n🔎 Quality Checks:")
            
            # Check if too much was removed
            if opaque_ratio < 0.1:
                print("   ⚠️  Very little subject remaining - might be over-removed")
            else:
                print("   ✅ Subject well preserved")
                
            # Check edge smoothness
            edge_variance = np.var(alpha[edge_pixels > 0]) if edge_pixels.any() else 0
            if edge_variance > 5000:
                print("   ✅ Smooth edge transitions detected")
            else:
                print("   ⚠️  Edges might be too uniform")
                
            # Save edge visualization
            self._save_edge_visualization(alpha)
            
        else:
            print("   ⚠️  No alpha channel found - background removal may have failed")
    
    def _save_edge_visualization(self, alpha_channel: np.ndarray):
        """Create and save an edge visualization"""
        # Create edge mask
        edges = ((alpha_channel > 10) & (alpha_channel < 245)).astype(np.uint8) * 255
        
        # Save edge visualization
        edge_img = Image.fromarray(edges, mode='L')
        edge_img.save("portrait_edges_visualization.png")
        print(f"\n🖼️  Edge visualization saved: portrait_edges_visualization.png")


def test_with_mock_data():
    """Test with mock response data for development"""
    print("🧪 Running mock test (no API required)")
    
    # Create a simple test image
    test_img = Image.new('RGBA', (100, 100), (255, 0, 0, 255))
    
    # Add transparency gradient
    pixels = test_img.load()
    for y in range(100):
        for x in range(100):
            if x < 30 or x > 70 or y < 30 or y > 70:
                pixels[x, y] = (255, 0, 0, 0)  # Transparent
            elif 30 <= x <= 40 or 60 <= x <= 70 or 30 <= y <= 40 or 60 <= y <= 70:
                pixels[x, y] = (255, 0, 0, 128)  # Semi-transparent
                
    # Save and analyze
    test_data = io.BytesIO()
    test_img.save(test_data, format='PNG')
    
    tester = BackgroundRemovalTester()
    tester._analyze_quality(test_data.getvalue(), "portrait.jpeg")


def main():
    """Main test function"""
    import sys
    
    # Check if API is running
    api_url = "http://localhost:8000"
    if len(sys.argv) > 1:
        api_url = sys.argv[1]
        
    print(f"🌐 API URL: {api_url}")
    
    # Check if portrait.jpeg exists
    if not Path("portrait.jpeg").exists():
        print("❌ portrait.jpeg not found!")
        print("Running mock test instead...")
        test_with_mock_data()
        return
        
    # Test API availability
    try:
        response = requests.get(f"{api_url}/health", timeout=5)
        if response.status_code != 200:
            print("⚠️  API health check failed, but continuing...")
    except requests.exceptions.RequestException as e:
        print(f"❌ Cannot connect to API: {e}")
        print("\n💡 Make sure the API is running:")
        print("   cd api && uvicorn app.main:app --reload")
        print("\nRunning mock test instead...")
        test_with_mock_data()
        return
    
    # Run the test
    tester = BackgroundRemovalTester(api_url)
    success = tester.test_portrait_removal("portrait.jpeg")
    
    if success:
        print("\n✅ Test completed successfully!")
        print("\n📁 Output files:")
        print("   • portrait_background_removed.png - Final result")
        print("   • portrait_edges_visualization.png - Edge quality visualization")
        print("\n🎯 Next steps:")
        print("   1. Check portrait_background_removed.png for quality")
        print("   2. Compare with original portrait.jpeg")
        print("   3. Look at edges visualization for smoothness")
    else:
        print("\n❌ Test failed!")


if __name__ == "__main__":
    main()