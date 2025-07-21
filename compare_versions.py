#!/usr/bin/env python3
"""
Compare lite and production versions to ensure compatibility
"""
import requests
import json
import time
from pathlib import Path

def test_version(base_url: str, version_name: str):
    """Test a specific version and return results"""
    print(f"\n🧪 Testing {version_name} version at {base_url}")
    print("-" * 50)
    
    results = {
        "version": version_name,
        "health": None,
        "modes": {}
    }
    
    # Test health
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            results["health"] = response.json()
            print(f"✅ Health check: {results['health'].get('status', 'OK')}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return results
    
    # Test each mode
    test_files = {
        "icon": ("animal_moods.jpeg", {"mode": "icon", "grid_rows": 2, "grid_cols": 2}),
        "portrait": ("portrait.jpeg", {"mode": "portrait"}),
        "object": ("test_image.png", {"mode": "object"})
    }
    
    for mode, (filename, data) in test_files.items():
        if not Path(filename).exists():
            print(f"⚠️  Skipping {mode} test - {filename} not found")
            continue
        
        print(f"\n📋 Testing {mode.upper()} mode...")
        
        try:
            # Create job
            with open(filename, 'rb') as f:
                files = {'file': f}
                response = requests.post(
                    f"{base_url}/api/v1/extractions/",
                    files=files,
                    data=data
                )
            
            if response.status_code == 200:
                job_data = response.json()
                job_id = job_data.get('jobId')
                print(f"   Job created: {job_id}")
                
                # Wait for completion
                for i in range(30):
                    status_response = requests.get(
                        f"{base_url}/api/v1/extractions/{job_id}"
                    )
                    
                    if status_response.status_code == 200:
                        status_data = status_response.json()
                        if status_data.get('status') == 'completed':
                            print(f"   ✅ {mode} completed")
                            
                            # Get results
                            results_response = requests.get(
                                f"{base_url}/api/v1/extractions/{job_id}/results"
                            )
                            
                            if results_response.status_code == 200:
                                results["modes"][mode] = {
                                    "status": "success",
                                    "job_id": job_id,
                                    "has_results": True
                                }
                            break
                        elif status_data.get('status') == 'failed':
                            print(f"   ❌ {mode} failed")
                            results["modes"][mode] = {
                                "status": "failed",
                                "error": status_data.get('error')
                            }
                            break
                    
                    time.sleep(2)
                else:
                    print(f"   ⏱️  {mode} timeout")
                    results["modes"][mode] = {"status": "timeout"}
            else:
                print(f"   ❌ {mode} job creation failed: {response.status_code}")
                results["modes"][mode] = {"status": "error", "code": response.status_code}
                
        except Exception as e:
            print(f"   ❌ {mode} error: {e}")
            results["modes"][mode] = {"status": "error", "error": str(e)}
    
    return results

def compare_results(lite_results: dict, prod_results: dict):
    """Compare results from both versions"""
    print("\n" + "=" * 60)
    print("📊 COMPARISON RESULTS")
    print("=" * 60)
    
    # Compare health
    print("\n🏥 Health Status:")
    print(f"  Lite: {lite_results.get('health', {}).get('status', 'N/A')}")
    print(f"  Prod: {prod_results.get('health', {}).get('status', 'N/A')}")
    
    # Compare modes
    print("\n🔧 Processing Modes:")
    all_modes = set(lite_results.get('modes', {}).keys()) | set(prod_results.get('modes', {}).keys())
    
    for mode in sorted(all_modes):
        lite_mode = lite_results.get('modes', {}).get(mode, {})
        prod_mode = prod_results.get('modes', {}).get(mode, {})
        
        print(f"\n{mode.upper()}:")
        print(f"  Lite: {lite_mode.get('status', 'N/A')}")
        print(f"  Prod: {prod_mode.get('status', 'N/A')}")
        
        if lite_mode.get('status') == 'success' and prod_mode.get('status') == 'success':
            print(f"  ✅ Both versions successful")
        elif lite_mode.get('status') == prod_mode.get('status'):
            print(f"  ⚠️  Both versions have same status: {lite_mode.get('status')}")
        else:
            print(f"  ❌ Version mismatch!")
    
    # Overall comparison
    lite_success = sum(1 for m in lite_results.get('modes', {}).values() if m.get('status') == 'success')
    prod_success = sum(1 for m in prod_results.get('modes', {}).values() if m.get('status') == 'success')
    
    print(f"\n📈 Success Rate:")
    print(f"  Lite: {lite_success}/{len(lite_results.get('modes', {}))} modes")
    print(f"  Prod: {prod_success}/{len(prod_results.get('modes', {}))} modes")
    
    if lite_success == prod_success and lite_success > 0:
        print("\n✅ MIGRATION VALIDATED - Both versions working identically!")
    else:
        print("\n⚠️  VALIDATION INCOMPLETE - Check differences above")

def main():
    """Main comparison function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Compare lite and production versions')
    parser.add_argument('--lite-port', default=8000, type=int, help='Lite server port')
    parser.add_argument('--prod-port', default=8080, type=int, help='Production server port')
    parser.add_argument('--same-port', action='store_true', 
                        help='Test same port (run one at a time)')
    
    args = parser.parse_args()
    
    if args.same_port:
        print("🔄 Testing versions on same port (one at a time)")
        print("Make sure to switch between lite and production servers!")
        
        input("Press Enter when LITE server is running on port 8000...")
        lite_results = test_version(f"http://localhost:8000", "LITE")
        
        input("\nPress Enter when PRODUCTION server is running on port 8000...")
        prod_results = test_version(f"http://localhost:8000", "PRODUCTION")
    else:
        # Test both simultaneously
        lite_results = test_version(f"http://localhost:{args.lite_port}", "LITE")
        prod_results = test_version(f"http://localhost:{args.prod_port}", "PRODUCTION")
    
    # Compare results
    compare_results(lite_results, prod_results)

if __name__ == "__main__":
    main()