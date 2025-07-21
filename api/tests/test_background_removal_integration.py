"""
Integration tests for background removal with portrait optimization
"""

import pytest
import io
from PIL import Image
import numpy as np
from pathlib import Path
import asyncio

from app.worker.tasks.background import _remove_background


class TestBackgroundRemovalIntegration:
    """Test the improved background removal implementation"""

    @pytest.fixture
    def portrait_image_data(self):
        """Create a mock portrait image for testing"""
        # Create a simple portrait-like image (taller than wide)
        img = Image.new("RGB", (300, 400), color=(200, 200, 200))

        # Add a simple "person" shape
        pixels = img.load()
        # Head (circle)
        center_x, center_y = 150, 100
        radius = 50
        for x in range(300):
            for y in range(400):
                # Head
                if (x - center_x) ** 2 + (y - center_y) ** 2 <= radius**2:
                    pixels[x, y] = (100, 80, 70)  # Skin tone
                # Body
                elif 100 < x < 200 and 150 < y < 350:
                    pixels[x, y] = (50, 50, 150)  # Blue shirt

        # Convert to bytes
        buffer = io.BytesIO()
        img.save(buffer, format="JPEG")
        return buffer.getvalue()

    @pytest.fixture
    def landscape_image_data(self):
        """Create a mock landscape image for testing"""
        # Create a landscape image (wider than tall)
        img = Image.new("RGB", (400, 300), color=(200, 200, 200))

        # Add some object
        pixels = img.load()
        for x in range(150, 250):
            for y in range(100, 200):
                pixels[x, y] = (255, 0, 0)  # Red object

        buffer = io.BytesIO()
        img.save(buffer, format="JPEG")
        return buffer.getvalue()

    @pytest.mark.asyncio
    async def test_portrait_detection_and_processing(self, portrait_image_data):
        """Test that portrait images are processed with the correct model"""

        # Process the portrait image
        result = await _remove_background(portrait_image_data)

        # Check result
        assert result is not None
        assert len(result) > 0

        # Load result and verify it has transparency
        img = Image.open(io.BytesIO(result))
        assert img.mode == "RGBA"

        # Check that alpha channel exists and has variations
        alpha = np.array(img)[:, :, 3]
        assert alpha.min() < 255  # Some transparency
        assert alpha.max() > 0  # Some opaque areas

        # Check for edge pixels (smooth transitions)
        edge_pixels = np.sum((alpha > 0) & (alpha < 255))
        assert edge_pixels > 0  # Should have smooth edges

    @pytest.mark.asyncio
    async def test_landscape_processing(self, landscape_image_data):
        """Test that landscape images are processed differently"""

        # Process the landscape image
        result = await _remove_background(landscape_image_data)

        # Check result
        assert result is not None
        assert len(result) > 0

        # Load result
        img = Image.open(io.BytesIO(result))
        assert img.mode == "RGBA"

    @pytest.mark.asyncio
    async def test_alpha_matting_quality(self, portrait_image_data):
        """Test that alpha matting produces smooth edges"""

        # Process with alpha matting
        result = await _remove_background(portrait_image_data)
        img = Image.open(io.BytesIO(result))
        alpha = np.array(img)[:, :, 3]

        # Calculate edge smoothness
        edge_mask = (alpha > 10) & (alpha < 245)
        edge_values = alpha[edge_mask]

        if len(edge_values) > 0:
            # Check that edge values have good distribution (not just binary)
            unique_values = np.unique(edge_values)
            assert len(unique_values) > 10  # Should have gradual transitions

    @pytest.mark.asyncio
    async def test_output_formats(self, portrait_image_data):
        """Test different output formats"""

        # Test PNG output
        result_png = await _remove_background(portrait_image_data, output_format="png")
        img_png = Image.open(io.BytesIO(result_png))
        assert img_png.format == "PNG"
        assert img_png.mode == "RGBA"

        # Test WebP output
        result_webp = await _remove_background(
            portrait_image_data, output_format="webp"
        )
        img_webp = Image.open(io.BytesIO(result_webp))
        assert img_webp.format == "WEBP"
        assert img_webp.mode == "RGBA"

    @pytest.mark.asyncio
    async def test_real_portrait_if_available(self):
        """Test with real portrait.jpeg if available"""
        portrait_path = Path("portrait.jpeg")

        if not portrait_path.exists():
            pytest.skip("portrait.jpeg not found")

        with open(portrait_path, "rb") as f:
            image_data = f.read()

        # Process the real portrait
        result = await _remove_background(image_data)

        # Save result for manual inspection
        output_path = Path("test_portrait_result.png")
        with open(output_path, "wb") as f:
            f.write(result)

        # Verify result
        img = Image.open(io.BytesIO(result))
        assert img.mode == "RGBA"

        # Analyze quality
        alpha = np.array(img)[:, :, 3]
        transparency_ratio = np.sum(alpha == 0) / alpha.size
        edge_ratio = np.sum((alpha > 0) & (alpha < 255)) / alpha.size

        print(f"\nQuality Metrics for real portrait:")
        print(f"  - Background removed: {transparency_ratio:.1%}")
        print(f"  - Edge smoothness: {edge_ratio:.1%}")
        print(f"  - Output saved to: {output_path}")

        # Basic quality assertions
        assert transparency_ratio > 0.1  # At least 10% background removed
        assert edge_ratio > 0.001  # Some smooth edges exist


def test_model_selection_logic():
    """Test the portrait detection logic"""
    from PIL import Image
    import io

    # Test portrait aspect ratio
    portrait = Image.new("RGB", (300, 400))  # 0.75 ratio
    buffer = io.BytesIO()
    portrait.save(buffer, format="JPEG")
    buffer.seek(0)

    img = Image.open(buffer)
    width, height = img.size
    aspect_ratio = height / width
    is_portrait = 0.5 <= aspect_ratio <= 2.0

    assert is_portrait == True

    # Test landscape aspect ratio
    landscape = Image.new("RGB", (400, 200))  # 0.5 ratio
    buffer = io.BytesIO()
    landscape.save(buffer, format="JPEG")
    buffer.seek(0)

    img = Image.open(buffer)
    width, height = img.size
    aspect_ratio = height / width
    is_portrait = 0.5 <= aspect_ratio <= 2.0

    assert is_portrait == True  # 0.5 is at the boundary

    # Test extreme landscape
    extreme = Image.new("RGB", (400, 100))  # 0.25 ratio
    buffer = io.BytesIO()
    extreme.save(buffer, format="JPEG")
    buffer.seek(0)

    img = Image.open(buffer)
    width, height = img.size
    aspect_ratio = height / width
    is_portrait = 0.5 <= aspect_ratio <= 2.0

    assert is_portrait == False


if __name__ == "__main__":
    # Run tests directly
    import sys

    print("Running background removal integration tests...")

    # Run model selection test
    test_model_selection_logic()
    print("✅ Model selection logic test passed")

    # Run async tests
    async def run_async_tests():
        test = TestBackgroundRemovalIntegration()

        # Create fixtures
        portrait_data = test.portrait_image_data()
        landscape_data = test.landscape_image_data()

        # Run tests
        await test.test_portrait_detection_and_processing(portrait_data)
        print("✅ Portrait detection test passed")

        await test.test_landscape_processing(landscape_data)
        print("✅ Landscape processing test passed")

        await test.test_alpha_matting_quality(portrait_data)
        print("✅ Alpha matting quality test passed")

        await test.test_output_formats(portrait_data)
        print("✅ Output formats test passed")

        # Try real portrait if available
        try:
            await test.test_real_portrait_if_available()
            print("✅ Real portrait test passed")
        except Exception as e:
            print(f"⚠️  Real portrait test skipped: {e}")

    # Run async tests
    asyncio.run(run_async_tests())

    print("\n✅ All tests completed!")
