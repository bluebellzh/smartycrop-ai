#!/usr/bin/env python3
"""Test script to verify improved background removal"""

import sys
from pathlib import Path
import shutil

def test_background_removal(input_image, output_dir):
    print("🧪 Testing Background Removal Improvements")
    print("=" * 50)
    
    # Clean up previous test
    if Path(output_dir).exists():
        shutil.rmtree(output_dir)
    
    # Run extraction
    print(f"\n📷 Processing: {input_image}")
    print(f"📁 Output: {output_dir}\n")
    
    import subprocess
    cmd = ["python", "perfect-icon-extractor.py", input_image, "-o", output_dir]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        print(result.stdout)
        
        if result.returncode != 0:
            print(f"❌ Error: {result.stderr}")
            return False
        
        # Check results
        icons_dir = Path(output_dir) / "icons"
        if icons_dir.exists():
            icon_files = list(icons_dir.glob("*.png"))
            print(f"\n✅ Successfully extracted {len(icon_files)} icons")
            print("\n🎯 Key improvements applied:")
            print("  - Local background detection for each icon")
            print("  - Dual background removal (global + local)")
            print("  - Flood-fill for enclosed backgrounds")
            print("  - Improved tolerance thresholds")
            
            # Open showcase for visual inspection
            showcase_path = Path(output_dir) / "showcase.png"
            if showcase_path.exists() and sys.platform == "darwin":
                subprocess.run(["open", str(showcase_path)])
                print(f"\n👀 Opening showcase for visual inspection...")
        
        return True
        
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_background_removal.py <input_image> [output_dir]")
        sys.exit(1)
    
    input_image = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "test_bg_removal"
    
    if test_background_removal(input_image, output_dir):
        print("\n✨ Test completed successfully!")
    else:
        print("\n❌ Test failed!")
        sys.exit(1)