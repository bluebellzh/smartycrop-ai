#!/usr/bin/env python3
"""
Test script for AI-powered portrait refinement
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from api.portrait_ai_refinement import PortraitAIRefinement, RefinementConfig, ModelBackend
from PIL import Image
import numpy as np
import matplotlib.pyplot as plt

def test_ai_refinement():
    """Test the AI refinement with your portrait image"""
    
    # Use the portrait test image
    input_path = "portrait_test.png"
    
    if not os.path.exists(input_path):
        print(f"❌ Test image not found: {input_path}")
        print("Please ensure portrait_test.png exists in the current directory")
        return
    
    print("🚀 Starting AI-powered portrait refinement test...")
    
    # Load image
    image = Image.open(input_path)
    print(f"✅ Loaded image: {image.size}, mode: {image.mode}")
    
    # Create different configurations to test
    configs = [
        {
            "name": "BiRefNet (Recommended)",
            "config": RefinementConfig(
                model_backend=ModelBackend.BIREFNET,
                background_removal_aggressive=True,
                edge_refinement_strength=0.95,
                refinement_iterations=3,
                hair_detail_preservation=0.9
            )
        },
        {
            "name": "Enhanced RemBG",
            "config": RefinementConfig(
                model_backend=ModelBackend.RMBG_ENHANCED,
                background_removal_aggressive=True,
                edge_refinement_strength=0.98,
                use_iterative_refinement=True,
                refinement_iterations=2
            )
        }
    ]
    
    # Test each configuration
    results = []
    
    for cfg in configs:
        print(f"\n📊 Testing configuration: {cfg['name']}")
        
        try:
            # Create processor
            processor = PortraitAIRefinement(cfg['config'])
            
            # Process image
            refined = processor.refine_portrait(image)
            
            # Save result
            output_name = f"ai_refined_{cfg['name'].lower().replace(' ', '_').replace('(', '').replace(')', '')}.png"
            refined.save(output_name)
            print(f"✅ Saved: {output_name}")
            
            results.append({
                "name": cfg['name'],
                "image": refined,
                "success": True
            })
            
        except Exception as e:
            print(f"❌ Error with {cfg['name']}: {e}")
            results.append({
                "name": cfg['name'],
                "image": None,
                "success": False,
                "error": str(e)
            })
    
    # Create comparison visualization
    if any(r['success'] for r in results):
        create_comparison_figure(image, results)
    
    print("\n✅ Test complete!")

def create_comparison_figure(original, results):
    """Create a comparison figure showing all results"""
    
    successful_results = [r for r in results if r['success']]
    
    if not successful_results:
        print("No successful results to display")
        return
    
    # Create figure
    num_cols = len(successful_results) + 1
    fig, axes = plt.subplots(1, num_cols, figsize=(5 * num_cols, 6))
    
    if num_cols == 1:
        axes = [axes]
    
    # Show original
    axes[0].imshow(original)
    axes[0].set_title("Original", fontsize=14, fontweight='bold')
    axes[0].axis('off')
    
    # Show results
    for i, result in enumerate(successful_results, 1):
        axes[i].imshow(result['image'])
        axes[i].set_title(result['name'], fontsize=14, fontweight='bold')
        axes[i].axis('off')
    
    plt.tight_layout()
    plt.savefig('ai_refinement_comparison.png', dpi=150, bbox_inches='tight')
    print("✅ Saved comparison: ai_refinement_comparison.png")
    plt.show()

def test_specific_hair_region():
    """Test refinement focusing on the hair region specifically"""
    
    input_path = "portrait_test.png"
    
    if not os.path.exists(input_path):
        print(f"❌ Test image not found: {input_path}")
        return
    
    print("\n🔍 Testing hair-specific refinement...")
    
    # Load image
    image = Image.open(input_path)
    img_array = np.array(image)
    
    # Extract alpha channel
    if img_array.shape[2] == 4:
        alpha = img_array[:, :, 3]
    else:
        print("❌ Image must have alpha channel")
        return
    
    # Create hair-focused configuration
    hair_config = RefinementConfig(
        model_backend=ModelBackend.BIREFNET,
        background_removal_aggressive=True,
        edge_refinement_strength=0.98,
        hair_detail_preservation=0.95,
        refinement_iterations=4,
        confidence_threshold=0.7
    )
    
    # Process
    processor = PortraitAIRefinement(hair_config)
    refined = processor.refine_portrait(image)
    
    # Save
    refined.save("ai_refined_hair_focus.png")
    print("✅ Saved: ai_refined_hair_focus.png")
    
    # Create detailed comparison
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    
    # Original
    axes[0, 0].imshow(image)
    axes[0, 0].set_title("Original")
    axes[0, 0].axis('off')
    
    # Original alpha
    axes[0, 1].imshow(alpha, cmap='gray')
    axes[0, 1].set_title("Original Alpha")
    axes[0, 1].axis('off')
    
    # Refined
    axes[0, 2].imshow(refined)
    axes[0, 2].set_title("AI Refined")
    axes[0, 2].axis('off')
    
    # Refined alpha
    refined_array = np.array(refined)
    refined_alpha = refined_array[:, :, 3]
    axes[1, 0].imshow(refined_alpha, cmap='gray')
    axes[1, 0].set_title("Refined Alpha")
    axes[1, 0].axis('off')
    
    # Difference map
    diff = np.abs(refined_alpha.astype(float) - alpha.astype(float))
    axes[1, 1].imshow(diff, cmap='hot')
    axes[1, 1].set_title("Alpha Difference")
    axes[1, 1].axis('off')
    
    # Hair region focus (top 60% of image)
    h = alpha.shape[0]
    hair_region = int(h * 0.6)
    
    # Zoom on hair region
    axes[1, 2].imshow(refined_array[:hair_region, :])
    axes[1, 2].set_title("Hair Region (Refined)")
    axes[1, 2].axis('off')
    
    plt.tight_layout()
    plt.savefig('ai_hair_refinement_analysis.png', dpi=150, bbox_inches='tight')
    print("✅ Saved analysis: ai_hair_refinement_analysis.png")
    plt.show()

if __name__ == "__main__":
    # Run main test
    test_ai_refinement()
    
    # Run hair-specific test
    test_specific_hair_region()
    
    print("\n🎉 All tests completed!")
    print("\nCheck the following output files:")
    print("- ai_refined_*.png (individual results)")
    print("- ai_refinement_comparison.png (side-by-side comparison)")
    print("- ai_hair_refinement_analysis.png (detailed analysis)")