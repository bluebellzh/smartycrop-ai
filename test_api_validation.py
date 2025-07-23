#!/usr/bin/env python3
"""Test API validation to debug 422 error"""

import requests
import json

# Test with minimal data
def test_minimal():
    """Test with minimal required data"""
    token = "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI5ODA1NTg2Mi00NGJhLTQxYWQtOTE5OS1mNzM4OTI3MTdlZGQiLCJ0eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzUzMjI4MTI2fQ.KGCxqWJxGCsHbNIFJkc0zGWQWy8D8ECQzXOQ_nxYpYA"  # From browser
    
    # Create minimal file
    files = {
        'file': ('test.png', b'fake png data', 'image/png')
    }
    
    headers = {
        'Authorization': token
    }
    
    # Test 1: Just file, no other params
    print("Test 1: Minimal (just file)")
    response = requests.post(
        'http://localhost:8000/api/v1/extractions/',
        files=files,
        headers=headers
    )
    print(f"Status: {response.status_code}")
    if response.status_code != 200:
        print(json.dumps(response.json(), indent=2))
    print("-" * 50)

def test_with_mode():
    """Test with mode parameter"""
    token = "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI5ODA1NTg2Mi00NGJhLTQxYWQtOTE5OS1mNzM4OTI3MTdlZGQiLCJ0eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzUzMjI4MTI2fQ.KGCxqWJxGCsHbNIFJkc0zGWQWy8D8ECQzXOQ_nxYpYA"
    
    # Create file and data
    files = {
        'file': ('test.png', b'fake png data', 'image/png')
    }
    
    data = {
        'mode': 'icon',  # Try with default mode first
        'export_formats': 'png'
    }
    
    headers = {
        'Authorization': token
    }
    
    # Test 2: With mode=icon
    print("Test 2: With mode=icon")
    response = requests.post(
        'http://localhost:8000/api/v1/extractions/',
        files=files,
        data=data,
        headers=headers
    )
    print(f"Status: {response.status_code}")
    if response.status_code != 200:
        print(json.dumps(response.json(), indent=2))
    print("-" * 50)
    
    # Test 3: With mode=object
    print("Test 3: With mode=object")
    data['mode'] = 'object'
    
    # Need to recreate files for new request
    files = {
        'file': ('test.png', b'fake png data', 'image/png')
    }
    
    response = requests.post(
        'http://localhost:8000/api/v1/extractions/',
        files=files,
        data=data,
        headers=headers
    )
    print(f"Status: {response.status_code}")
    if response.status_code != 200:
        print(json.dumps(response.json(), indent=2))
    print("-" * 50)

def test_with_all_params():
    """Test with all parameters"""
    token = "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI5ODA1NTg2Mi00NGJhLTQxYWQtOTE5OS1mNzM4OTI3MTdlZGQiLCJ0eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzUzMjI4MTI2fQ.KGCxqWJxGCsHbNIFJkc0zGWQWy8D8ECQzXOQ_nxYpYA"
    
    files = {
        'file': ('test.png', b'fake png data', 'image/png')
    }
    
    data = {
        'mode': 'icon',
        'export_formats': 'png,svg',
        'grid_rows': '2',
        'grid_cols': '2'
    }
    
    headers = {
        'Authorization': token
    }
    
    print("Test 4: With all params")
    response = requests.post(
        'http://localhost:8000/api/v1/extractions/',
        files=files,
        data=data,
        headers=headers
    )
    print(f"Status: {response.status_code}")
    if response.status_code != 200:
        print(json.dumps(response.json(), indent=2))

if __name__ == "__main__":
    print("Testing API validation...")
    print("=" * 50)
    test_minimal()
    test_with_mode()
    test_with_all_params()