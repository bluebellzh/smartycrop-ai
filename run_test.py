#!/usr/bin/env python3
"""
Simple test runner to validate current implementation
"""
import subprocess
import sys
import os

def main():
    print("🧪 Running tests to validate current implementation")
    print("=" * 60)
    
    # First check if server is running
    print("\n1️⃣ Checking if server is running...")
    try:
        import requests
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            print("✅ Server is running")
            print(f"   Response: {response.json()}")
        else:
            print("❌ Server returned status code:", response.status_code)
            print("   Please start the server first with: ./start-lite.sh")
            return
    except Exception as e:
        print("❌ Server is not running or not accessible")
        print(f"   Error: {e}")
        print("   Please start the server first with: ./start-lite.sh")
        return
    
    # Run the simple test
    print("\n2️⃣ Running simple mode test...")
    print("-" * 60)
    
    # Change to the script directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Run the test
    try:
        result = subprocess.run(
            [sys.executable, "test_modes_simple.py", "--url", "http://localhost:8000"],
            capture_output=True,
            text=True
        )
        
        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
        
        if result.returncode == 0:
            print("\n✅ Test completed successfully")
        else:
            print(f"\n❌ Test failed with return code: {result.returncode}")
    except Exception as e:
        print(f"❌ Failed to run test: {e}")
    
    # Also run quick test
    print("\n3️⃣ Running quick test...")
    print("-" * 60)
    
    try:
        if os.path.exists("quick_test.sh"):
            # Make it executable first
            os.chmod("quick_test.sh", 0o755)
            
            result = subprocess.run(
                ["./quick_test.sh", "lite", "8000"],
                capture_output=True,
                text=True,
                shell=True
            )
            
            print(result.stdout)
            if result.stderr:
                print("STDERR:", result.stderr)
        else:
            print("⚠️  quick_test.sh not found")
    except Exception as e:
        print(f"❌ Failed to run quick test: {e}")

if __name__ == "__main__":
    main()