#!/usr/bin/env python3
"""
Integration tests for the lite API
"""
import pytest
import requests
import time
import json
from pathlib import Path
from PIL import Image, ImageDraw
import tempfile
import os

API_BASE = "http://localhost:8000/api/v1"

@pytest.fixture
def test_image():
    """Create a test image with a 3x3 grid of colored squares"""
    img_size = 300
    grid_size = 3
    cell_size = img_size // grid_size
    
    img = Image.new('RGB', (img_size, img_size), 'white')
    draw = ImageDraw.Draw(img)
    
    colors = [
        '#FF0000', '#00FF00', '#0000FF',
        '#FFFF00', '#FF00FF', '#00FFFF',
        '#FFA500', '#800080', '#008000'
    ]
    
    for i in range(grid_size):
        for j in range(grid_size):
            x1 = j * cell_size + 10
            y1 = i * cell_size + 10
            x2 = (j + 1) * cell_size - 10
            y2 = (i + 1) * cell_size - 10
            
            color = colors[i * grid_size + j]
            draw.rectangle([x1, y1, x2, y2], fill=color)
    
    # Save to temporary file
    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
        img.save(f, 'PNG')
        yield f.name
    
    # Cleanup
    os.unlink(f.name)


class TestLiteAPI:
    def test_health_check(self):
        """Test health endpoint"""
        response = requests.get(f"{API_BASE.replace('/api/v1', '')}/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
    
    def test_extraction_workflow(self, test_image):
        """Test complete extraction workflow"""
        # 1. Submit extraction job
        with open(test_image, 'rb') as f:
            files = {'file': f}
            data = {
                'grid_rows': 3,
                'grid_cols': 3
            }
            response = requests.post(f"{API_BASE}/extractions/", files=files, data=data)
        
        assert response.status_code == 200
        job_data = response.json()
        assert 'jobId' in job_data
        assert job_data['status'] == 'processing'
        
        job_id = job_data['jobId']
        
        # 2. Poll job status
        max_attempts = 30
        for _ in range(max_attempts):
            response = requests.get(f"{API_BASE}/extractions/{job_id}")
            assert response.status_code == 200
            
            status_data = response.json()
            if status_data['status'] == 'completed':
                break
            elif status_data['status'] == 'failed':
                pytest.fail(f"Job failed: {status_data.get('error')}")
            
            time.sleep(1)
        else:
            pytest.fail("Job timed out")
        
        # 3. Get results
        response = requests.get(f"{API_BASE}/extractions/{job_id}/results")
        assert response.status_code == 200
        
        results = response.json()
        assert results['jobId'] == job_id
        assert results['status'] == 'completed'
        assert results['gridInfo']['rows'] == 3
        assert results['gridInfo']['cols'] == 3
        assert len(results['icons']) == 9
        
        # 4. Verify icon structure
        for icon in results['icons']:
            assert 'name' in icon
            assert 'position' in icon
            assert 'downloadUrls' in icon
            assert 'png' in icon['downloadUrls']
            assert 0 <= icon['position']['row'] < 3
            assert 0 <= icon['position']['col'] < 3
        
        # 5. Test icon download
        first_icon = results['icons'][0]
        icon_response = requests.get(first_icon['downloadUrls']['png'])
        assert icon_response.status_code == 200
        assert icon_response.headers['content-type'] == 'image/png'
    
    def test_auto_detection(self, test_image):
        """Test grid auto-detection"""
        with open(test_image, 'rb') as f:
            files = {'file': f}
            # Don't specify grid size
            response = requests.post(f"{API_BASE}/extractions/", files=files)
        
        assert response.status_code == 200
        job_data = response.json()
        job_id = job_data['jobId']
        
        # Wait for completion
        for _ in range(30):
            response = requests.get(f"{API_BASE}/extractions/{job_id}")
            if response.json()['status'] == 'completed':
                break
            time.sleep(1)
        
        # Check results
        response = requests.get(f"{API_BASE}/extractions/{job_id}/results")
        assert response.status_code == 200
        
        results = response.json()
        # Auto-detection should find 3x3 grid
        assert results['gridInfo']['rows'] == 3
        assert results['gridInfo']['cols'] == 3
    
    def test_invalid_job_id(self):
        """Test handling of invalid job ID"""
        response = requests.get(f"{API_BASE}/extractions/invalid-job-id")
        assert response.status_code == 404
        assert "not found" in response.json()['detail'].lower()
    
    def test_results_before_completion(self, test_image):
        """Test getting results before job completion"""
        with open(test_image, 'rb') as f:
            files = {'file': f}
            response = requests.post(f"{API_BASE}/extractions/", files=files)
        
        job_id = response.json()['jobId']
        
        # Immediately try to get results
        response = requests.get(f"{API_BASE}/extractions/{job_id}/results")
        assert response.status_code == 400
        assert "not completed" in response.json()['detail'].lower()
    
    def test_file_size_limit(self):
        """Test file size limit enforcement"""
        # Create a large dummy file
        with tempfile.NamedTemporaryFile(suffix='.png') as f:
            # Write 60MB of data (over the 50MB limit)
            f.write(b'0' * (60 * 1024 * 1024))
            f.flush()
            
            with open(f.name, 'rb') as upload_file:
                files = {'file': upload_file}
                response = requests.post(f"{API_BASE}/extractions/", files=files)
            
            # Should be rejected
            # Note: FastAPI might handle this at a different level
            assert response.status_code in [413, 422, 400]
    
    def test_concurrent_jobs(self, test_image):
        """Test handling multiple concurrent jobs"""
        job_ids = []
        
        # Submit 3 jobs
        for _ in range(3):
            with open(test_image, 'rb') as f:
                files = {'file': f}
                response = requests.post(f"{API_BASE}/extractions/", files=files)
                assert response.status_code == 200
                job_ids.append(response.json()['jobId'])
        
        # All jobs should process successfully
        for job_id in job_ids:
            for _ in range(30):
                response = requests.get(f"{API_BASE}/extractions/{job_id}")
                if response.json()['status'] in ['completed', 'failed']:
                    break
                time.sleep(1)
            
            assert response.json()['status'] == 'completed'


if __name__ == "__main__":
    pytest.main([__file__, "-v"])