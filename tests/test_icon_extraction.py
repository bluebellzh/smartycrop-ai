#!/usr/bin/env python3
"""
Automated test suite for icon extraction functionality
"""
import pytest
import numpy as np
from PIL import Image, ImageDraw
import tempfile
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from perfect_icon_extractor import PerfectIconExtractor
from simple_icon_extractor import SimpleIconExtractor


class TestIconExtraction:
    """Test suite for icon extraction"""
    
    @pytest.fixture
    def test_grids(self):
        """Create various test grid images"""
        grids = {}
        
        # 3x3 grid with colored squares
        img_3x3 = Image.new('RGB', (300, 300), 'white')
        draw = ImageDraw.Draw(img_3x3)
        colors = ['red', 'green', 'blue', 'yellow', 'purple', 'cyan', 'orange', 'pink', 'brown']
        for i in range(3):
            for j in range(3):
                x1, y1 = j * 100 + 10, i * 100 + 10
                x2, y2 = (j + 1) * 100 - 10, (i + 1) * 100 - 10
                draw.rectangle([x1, y1, x2, y2], fill=colors[i * 3 + j])
        grids['3x3'] = img_3x3
        
        # 4x3 grid with icons and transparent background
        img_4x3 = Image.new('RGBA', (400, 300), (255, 255, 255, 0))
        draw = ImageDraw.Draw(img_4x3)
        for i in range(3):
            for j in range(4):
                x1, y1 = j * 100 + 20, i * 100 + 20
                x2, y2 = (j + 1) * 100 - 20, (i + 1) * 100 - 20
                # Draw circles as icons
                draw.ellipse([x1, y1, x2, y2], fill=(100 + j * 40, 100 + i * 40, 200))
        grids['4x3'] = img_4x3
        
        # 2x2 grid with complex shapes
        img_2x2 = Image.new('RGB', (200, 200), '#f0f0f0')
        draw = ImageDraw.Draw(img_2x2)
        # Top-left: star
        draw.polygon([(50, 20), (65, 45), (90, 45), (70, 65), (80, 90), (50, 75), (20, 90), (30, 65), (10, 45), (35, 45)], fill='red')
        # Top-right: diamond
        draw.polygon([(150, 30), (170, 50), (150, 70), (130, 50)], fill='blue')
        # Bottom-left: triangle
        draw.polygon([(30, 190), (70, 190), (50, 130)], fill='green')
        # Bottom-right: hexagon
        draw.regular_polygon((150, 150, 40), 6, fill='purple')
        grids['2x2'] = img_2x2
        
        # 1x4 horizontal strip
        img_1x4 = Image.new('RGB', (400, 100), 'black')
        draw = ImageDraw.Draw(img_1x4)
        for i in range(4):
            x1, y1 = i * 100 + 15, 15
            x2, y2 = (i + 1) * 100 - 15, 85
            draw.rectangle([x1, y1, x2, y2], fill=f'#{i*60:02x}{i*60:02x}ff')
        grids['1x4'] = img_1x4
        
        return grids
    
    def test_perfect_extractor_auto_detection(self, test_grids, tmp_path):
        """Test auto-detection of grid size"""
        extractor = PerfectIconExtractor()
        
        # Test 3x3 grid
        img_path = tmp_path / "test_3x3.png"
        test_grids['3x3'].save(img_path)
        
        results = extractor.extract_icons(str(img_path), str(tmp_path / "output_3x3"))
        
        # Check metadata
        metadata_path = tmp_path / "output_3x3" / "metadata.json"
        assert metadata_path.exists()
        
        import json
        with open(metadata_path) as f:
            metadata = json.load(f)
        
        assert metadata['grid']['rows'] == 3
        assert metadata['grid']['cols'] == 3
        assert metadata['extracted'] == 9
        assert len(metadata['results']) == 9
    
    def test_perfect_extractor_specified_grid(self, test_grids, tmp_path):
        """Test with specified grid size"""
        extractor = PerfectIconExtractor(grid_size=(3, 4))
        
        # Test 4x3 grid
        img_path = tmp_path / "test_4x3.png"
        test_grids['4x3'].save(img_path)
        
        results = extractor.extract_icons(str(img_path), str(tmp_path / "output_4x3"))
        
        # Check extracted icons
        icons_dir = tmp_path / "output_4x3" / "icons"
        assert icons_dir.exists()
        
        icon_files = list(icons_dir.glob("*.png"))
        assert len(icon_files) == 12  # 3 rows x 4 cols
    
    def test_simple_extractor(self, test_grids, tmp_path):
        """Test simple extractor with known grid"""
        extractor = SimpleIconExtractor(rows=2, cols=2)
        
        img_path = tmp_path / "test_2x2.png"
        test_grids['2x2'].save(img_path)
        
        extractor.extract_icons(str(img_path), str(tmp_path / "output_2x2"))
        
        # Check outputs
        icons_dir = tmp_path / "output_2x2" / "icons"
        assert icons_dir.exists()
        assert len(list(icons_dir.glob("*.png"))) == 4
        
        # Check showcase
        showcase_path = tmp_path / "output_2x2" / "showcase.png"
        assert showcase_path.exists()
    
    def test_background_detection(self, tmp_path):
        """Test background color detection"""
        # Create image with colored background
        img = Image.new('RGB', (300, 300), '#ff6b6b')
        draw = ImageDraw.Draw(img)
        
        # Add icons on colored background
        for i in range(3):
            for j in range(3):
                x = j * 100 + 50
                y = i * 100 + 50
                draw.ellipse([x-30, y-30, x+30, y+30], fill='white')
        
        img_path = tmp_path / "test_colored_bg.png"
        img.save(img_path)
        
        extractor = PerfectIconExtractor()
        extractor.extract_icons(str(img_path), str(tmp_path / "output_colored"))
        
        # Check metadata for background info
        import json
        with open(tmp_path / "output_colored" / "metadata.json") as f:
            metadata = json.load(f)
        
        assert metadata['background']['type'] == 'colored'
        bg_color = metadata['background']['color']
        assert bg_color[0] > 200  # Red channel should be high
    
    def test_non_square_icons(self, test_grids, tmp_path):
        """Test extraction of non-square icon arrangements"""
        extractor = PerfectIconExtractor()
        
        # Test 1x4 horizontal strip
        img_path = tmp_path / "test_1x4.png"
        test_grids['1x4'].save(img_path)
        
        results = extractor.extract_icons(str(img_path), str(tmp_path / "output_1x4"))
        
        import json
        with open(tmp_path / "output_1x4" / "metadata.json") as f:
            metadata = json.load(f)
        
        assert metadata['grid']['rows'] == 1
        assert metadata['grid']['cols'] == 4
        assert metadata['extracted'] == 4
    
    def test_edge_cases(self, tmp_path):
        """Test edge cases and error handling"""
        extractor = PerfectIconExtractor()
        
        # Empty image
        empty_img = Image.new('RGB', (100, 100), 'white')
        empty_path = tmp_path / "empty.png"
        empty_img.save(empty_path)
        
        results = extractor.extract_icons(str(empty_path), str(tmp_path / "output_empty"))
        
        # Should still create output structure
        assert (tmp_path / "output_empty" / "metadata.json").exists()
        
        # Single pixel image
        tiny_img = Image.new('RGB', (1, 1), 'red')
        tiny_path = tmp_path / "tiny.png"
        tiny_img.save(tiny_path)
        
        results = extractor.extract_icons(str(tiny_path), str(tmp_path / "output_tiny"))
        assert (tmp_path / "output_tiny" / "metadata.json").exists()
    
    def test_icon_quality(self, test_grids, tmp_path):
        """Test that extracted icons maintain quality"""
        extractor = PerfectIconExtractor()
        
        # Create high-quality test image
        img = Image.new('RGB', (600, 600), 'white')
        draw = ImageDraw.Draw(img)
        
        # Draw detailed icons
        for i in range(3):
            for j in range(3):
                x = j * 200 + 100
                y = i * 200 + 100
                # Draw concentric circles
                for r in range(80, 20, -20):
                    color = (255 - r*2, r*2, 128)
                    draw.ellipse([x-r, y-r, x+r, y+r], fill=color)
        
        img_path = tmp_path / "test_quality.png"
        img.save(img_path, quality=95)
        
        extractor.extract_icons(str(img_path), str(tmp_path / "output_quality"))
        
        # Check that icons were extracted
        icons_dir = tmp_path / "output_quality" / "icons"
        icon_files = list(icons_dir.glob("*.png"))
        assert len(icon_files) == 9
        
        # Check icon dimensions
        for icon_file in icon_files:
            icon = Image.open(icon_file)
            # Icons should be roughly square and of reasonable size
            assert abs(icon.width - icon.height) < icon.width * 0.2
            assert icon.width > 50  # Minimum size
    
    @pytest.mark.parametrize("grid_size,expected", [
        ((2, 2), 4),
        ((3, 3), 9),
        ((4, 4), 16),
        ((1, 5), 5),
        ((5, 1), 5),
    ])
    def test_various_grid_sizes(self, grid_size, expected, tmp_path):
        """Test various grid configurations"""
        rows, cols = grid_size
        cell_size = 100
        
        img = Image.new('RGB', (cols * cell_size, rows * cell_size), 'white')
        draw = ImageDraw.Draw(img)
        
        for i in range(rows):
            for j in range(cols):
                x1 = j * cell_size + 10
                y1 = i * cell_size + 10
                x2 = (j + 1) * cell_size - 10
                y2 = (i + 1) * cell_size - 10
                color = (
                    (i * 255) // max(rows - 1, 1),
                    (j * 255) // max(cols - 1, 1),
                    128
                )
                draw.rectangle([x1, y1, x2, y2], fill=color)
        
        img_path = tmp_path / f"test_{rows}x{cols}.png"
        img.save(img_path)
        
        extractor = SimpleIconExtractor(rows=rows, cols=cols)
        extractor.extract_icons(str(img_path), str(tmp_path / f"output_{rows}x{cols}"))
        
        icons_dir = tmp_path / f"output_{rows}x{cols}" / "icons"
        assert len(list(icons_dir.glob("*.png"))) == expected


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])