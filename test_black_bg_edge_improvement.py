#!/usr/bin/env python3
"""
Test script for improved black background edge detection
"""

import sys
import cv2
import numpy as np
from pathlib import Path
import matplotlib.pyplot as plt
from typing import Dict, List, Tuple

# Add API directory to path
sys.path.insert(0, str(Path(__file__).parent / "api"))

from pure_ai_icon_extractor_enhanced import EnhancedPureAIIconExtractor
from icon_extractor_black_bg_improved import ImprovedBlackBgEdgeDetector
from enhanced_edge_integration import EnhancedEdgeProcessor

# Skip sklearn import if not available
try:
    from sklearn.cluster import KMeans
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("Warning: sklearn not available, some features will be limited")

def create_test_image_with_black_bg(output_path: Path):
    """Create a test image with icons on black background"""
    
    # Create black background
    img = np.zeros((512, 512, 3), dtype=np.uint8)
    
    # Add some test shapes with varying edge qualities
    # White circle
    cv2.circle(img, (128, 128), 60, (255, 255, 255), -1)
    
    # Gray square with soft edges
    square = np.ones((100, 100, 3), dtype=np.uint8) * 180
    # Add gaussian blur for soft edges
    square = cv2.GaussianBlur(square, (15, 15), 5)
    img[180:280, 50:150] = square
    
    # Gradient circle (challenging for edge detection)
    y, x = np.ogrid[-64:64, -64:64]
    mask = x**2 + y**2 <= 60**2
    gradient = np.zeros((128, 128, 3), dtype=np.uint8)
    for i in range(128):
        for j in range(128):
            if mask[i, j]:
                dist = np.sqrt((i-64)**2 + (j-64)**2)
                intensity = int(255 * (1 - dist/60))
                gradient[i, j] = [intensity, intensity, intensity]
    img[50:178, 320:448] = gradient
    
    # Complex shape with fine details
    # Star shape
    pts = np.array([[256, 320], [276, 380], [336, 380], [286, 416], 
                    [306, 476], [256, 440], [206, 476], [226, 416],
                    [176, 380], [236, 380]], np.int32)
    pts = pts.reshape((-1, 1, 2))
    cv2.fillPoly(img, [pts], (200, 200, 200))
    
    cv2.imwrite(str(output_path), img)
    return img

def visualize_edge_detection_comparison(image_path: Path):
    """Compare edge detection methods"""
    
    # Load image
    img = cv2.imread(str(image_path))
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    
    # Initialize detectors
    detector = ImprovedBlackBgEdgeDetector()
    
    # Standard edge detection
    gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)
    edges_standard = cv2.Canny(gray, 50, 150)
    
    # Improved edge detection for black background
    edges_improved = detector.detect_edges_multi_scale(img_rgb, is_black_bg=True)
    
    # Create comparison plot
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    
    # Original
    axes[0, 0].imshow(img_rgb)
    axes[0, 0].set_title("Original Image")
    axes[0, 0].axis('off')
    
    # Standard edges
    axes[0, 1].imshow(edges_standard, cmap='gray')
    axes[0, 1].set_title("Standard Edge Detection")
    axes[0, 1].axis('off')
    
    # Improved edges
    axes[0, 2].imshow(edges_improved, cmap='gray')
    axes[0, 2].set_title("Improved Black BG Edge Detection")
    axes[0, 2].axis('off')
    
    # Edge difference
    edge_diff = np.abs(edges_improved.astype(float) - edges_standard.astype(float))
    axes[1, 0].imshow(edge_diff, cmap='hot')
    axes[1, 0].set_title("Edge Difference (Red = New Edges)")
    axes[1, 0].axis('off')
    
    # Alpha channel comparison
    # Simulate alpha from edges
    _, alpha_standard = cv2.threshold(edges_standard, 127, 255, cv2.THRESH_BINARY)
    alpha_improved = detector.create_edge_enhanced_alpha(img_rgb, alpha_standard, is_black_bg=True)
    
    axes[1, 1].imshow(alpha_standard, cmap='gray')
    axes[1, 1].set_title("Standard Alpha")
    axes[1, 1].axis('off')
    
    axes[1, 2].imshow(alpha_improved, cmap='gray')
    axes[1, 2].set_title("Enhanced Alpha")
    axes[1, 2].axis('off')
    
    plt.tight_layout()
    plt.savefig("black_bg_edge_comparison.png", dpi=150, bbox_inches='tight')
    plt.close()
    
    # Calculate metrics
    metrics = calculate_edge_metrics(edges_standard, edges_improved, alpha_standard, alpha_improved)
    
    return metrics

def calculate_edge_metrics(edges1: np.ndarray, edges2: np.ndarray, 
                          alpha1: np.ndarray, alpha2: np.ndarray) -> Dict[str, float]:
    """Calculate comparison metrics"""
    
    # Edge detection improvement
    edge_pixels1 = np.sum(edges1 > 0)
    edge_pixels2 = np.sum(edges2 > 0)
    edge_improvement = (edge_pixels2 / edge_pixels1 - 1) * 100 if edge_pixels1 > 0 else 0
    
    # Edge continuity (using connected components)
    num_labels1, _ = cv2.connectedComponents(edges1)
    num_labels2, _ = cv2.connectedComponents(edges2)
    continuity_improvement = (num_labels1 - num_labels2) / num_labels1 * 100 if num_labels1 > 0 else 0
    
    # Alpha coverage
    coverage1 = np.sum(alpha1 > 127) / alpha1.size
    coverage2 = np.sum(alpha2 > 127) / alpha2.size
    coverage_improvement = (coverage2 / coverage1 - 1) * 100 if coverage1 > 0 else 0
    
    # Alpha smoothness
    lap1 = cv2.Laplacian(alpha1, cv2.CV_64F)
    lap2 = cv2.Laplacian(alpha2, cv2.CV_64F)
    smoothness1 = np.std(lap1)
    smoothness2 = np.std(lap2)
    smoothness_improvement = (smoothness1 - smoothness2) / smoothness1 * 100 if smoothness1 > 0 else 0
    
    return {
        'edge_pixels_increase': edge_improvement,
        'edge_continuity_improvement': continuity_improvement,
        'alpha_coverage_increase': coverage_improvement,
        'alpha_smoothness_improvement': smoothness_improvement,
        'total_edge_pixels': edge_pixels2,
        'edge_components': num_labels2
    }

def test_on_real_extraction():
    """Test improved edge detection on real icon extraction"""
    
    # Create test image if it doesn't exist
    test_image = Path("test_black_bg_icons.png")
    if not test_image.exists():
        print("Creating test image with black background...")
        create_test_image_with_black_bg(test_image)
    
    print("Running edge detection comparison...")
    metrics = visualize_edge_detection_comparison(test_image)
    
    print("\n📊 Edge Detection Improvement Metrics:")
    print(f"  • Edge pixels increased by: {metrics['edge_pixels_increase']:.1f}%")
    print(f"  • Edge continuity improved by: {metrics['edge_continuity_improvement']:.1f}%")
    print(f"  • Alpha coverage increased by: {metrics['alpha_coverage_increase']:.1f}%")
    print(f"  • Alpha smoothness improved by: {metrics['alpha_smoothness_improvement']:.1f}%")
    print(f"  • Total edge pixels detected: {metrics['total_edge_pixels']}")
    print(f"  • Connected edge components: {metrics['edge_components']}")
    
    print("\n✅ Comparison visualization saved to: black_bg_edge_comparison.png")
    
    # Test with actual extractor
    print("\n🔧 Testing integration with icon extractor...")
    
    # Initialize enhanced processor
    processor = EnhancedEdgeProcessor()
    
    # Create sample RGBA image
    img_rgb = cv2.cvtColor(cv2.imread(str(test_image)), cv2.COLOR_BGR2RGB)
    h, w = img_rgb.shape[:2]
    
    # Create sample icon with alpha
    icon_rgba = np.zeros((h//2, w//2, 4), dtype=np.uint8)
    icon_rgba[:,:,:3] = cv2.resize(img_rgb, (w//2, h//2))
    icon_rgba[:,:,3] = 255  # Full alpha initially
    
    # Process with enhanced edges
    enhanced_icon = processor.enhance_extraction_with_improved_edges(
        icon_rgba.copy(), is_black_background=True, confidence=0.8
    )
    
    # Get quality report
    quality = processor.get_quality_report()
    print("\n📈 Processing Quality Metrics:")
    for metric, value in quality.items():
        print(f"  • {metric}: {value:.3f}")
    
    # Save results
    cv2.imwrite("enhanced_icon_result.png", cv2.cvtColor(enhanced_icon, cv2.COLOR_RGBA2BGRA))
    print("\n✅ Enhanced icon saved to: enhanced_icon_result.png")

def main():
    """Run all tests"""
    print("🚀 Testing Improved Black Background Edge Detection\n")
    
    try:
        test_on_real_extraction()
        
        print("\n✨ All tests completed successfully!")
        print("\n💡 To integrate into production:")
        print("  1. Import EnhancedEdgeProcessor in pure_ai_icon_extractor_enhanced.py")
        print("  2. Add 'use_improved_edges' parameter to PureAIIconExtractorEnhanced")
        print("  3. Call processor.enhance_extraction_with_improved_edges() in _apply_enhanced_post_processing")
        
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()