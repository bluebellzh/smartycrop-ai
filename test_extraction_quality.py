#!/usr/bin/env python3
"""
Test Icon Extraction Quality
============================
Comprehensive test to diagnose extraction quality issues
"""

import sys
import os
import numpy as np
from PIL import Image
from pathlib import Path

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

def test_extraction_quality(image_path: str = None):
    """Test extraction quality with different settings"""
    print("🔬 Testing Icon Extraction Quality...")
    print("=" * 60)
    
    try:
        # Import the PureAIIconExtractor
        from pure_ai_icon_extractor import PureAIIconExtractor
        print("✅ PureAIIconExtractor imported successfully")
        
        # If no image provided, use a test image if available
        if image_path is None:
            # Look for test images in storage uploads
            storage_uploads = Path("storage/uploads")
            if storage_uploads.exists():
                for upload_dir in storage_uploads.iterdir():
                    if upload_dir.is_dir():
                        for img_file in upload_dir.glob("*"):
                            if img_file.suffix.lower() in ['.png', '.jpg', '.jpeg']:
                                image_path = str(img_file)
                                break
                        if image_path:
                            break
        
        if not image_path or not Path(image_path).exists():
            print("❌ No test image found. Please provide a path to an image.")
            print("💡 Usage: python test_extraction_quality.py path/to/image.png")
            return False
        
        print(f"📷 Using test image: {image_path}")
        
        # Test with different quality levels
        quality_levels = ["fast", "balanced", "high_quality", "ultra"]
        output_base = Path("extraction_quality_test")
        output_base.mkdir(exist_ok=True)
        
        for quality in quality_levels:
            print(f"\n🎨 Testing with quality: {quality}")
            print("-" * 40)
            
            try:
                # Create extractor with specific quality
                extractor = PureAIIconExtractor(
                    grid_size=None,  # Auto-detect
                    custom_grid_lines=None,
                    ai_quality=quality
                )
                
                # Extract icons
                output_dir = output_base / f"quality_{quality}"
                results = extractor.extract_icons(image_path, output_dir)
                
                print(f"✅ Extraction completed for {quality}")
                print(f"   📊 Grid detected: {results['extraction_info']['grid']['rows']}x{results['extraction_info']['grid']['cols']}")
                print(f"   🔢 Icons extracted: {results['extraction_info']['total_icons']}")
                print(f"   ⏱️  Processing time: {results['extraction_info']['processing_time']:.2f}s")
                
                if results.get('ai_quality_metrics'):
                    metrics = results['ai_quality_metrics']
                    print(f"   🎯 Avg AI Quality: {metrics.get('avg_ai_quality', 0):.3f}")
                    print(f"   🔍 Avg AI Confidence: {metrics.get('avg_ai_confidence', 0):.3f}")
                    print(f"   ✨ Avg Edge Quality: {metrics.get('avg_ai_edge_quality', 0):.3f}")
                    print(f"   🖤 Black backgrounds removed: {metrics.get('black_backgrounds_removed', 0)}")
                
            except Exception as e:
                print(f"❌ Failed for quality {quality}: {e}")
                import traceback
                traceback.print_exc()
        
        # Test background analysis
        print(f"\n🔍 Testing Background Analysis...")
        print("-" * 40)
        
        try:
            from ai_background_remover import AdvancedBackgroundAnalyzer
            analyzer = AdvancedBackgroundAnalyzer()
            
            # Load image
            img = Image.open(image_path).convert('RGB')
            img_array = np.array(img)
            
            # Analyze background
            analysis = analyzer.analyze_background(img_array)
            
            print(f"📊 Background Analysis Results:")
            print(f"   🎨 Type: {analysis.type.value}")
            print(f"   🎯 Confidence: {analysis.confidence:.3f}")
            print(f"   📈 Complexity: {analysis.complexity_score:.3f}")
            print(f"   🤖 Recommended method: {analysis.recommended_method}")
            print(f"   🌈 Dominant colors: {analysis.dominant_colors[:3]}")
            
            # Check if it's a black background
            is_black = np.mean(analysis.dominant_colors[0] if analysis.dominant_colors else [255, 255, 255]) < 50
            print(f"   🖤 Black background detected: {'YES' if is_black else 'NO'}")
            
        except Exception as e:
            print(f"❌ Background analysis failed: {e}")
        
        print(f"\n📁 Results saved to: {output_base.absolute()}")
        print("💡 Compare the quality results in different folders")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    image_path = sys.argv[1] if len(sys.argv) > 1 else None
    
    success = test_extraction_quality(image_path)
    if success:
        print("\n🎉 Extraction quality test completed!")
    else:
        print("\n💥 Extraction quality test failed!")
        sys.exit(1)