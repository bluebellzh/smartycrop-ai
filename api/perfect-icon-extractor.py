#!/usr/bin/env python3
"""
Perfect Icon Extractor - Handles any grid size with automatic detection
Isolates individual icons without neighboring elements
"""

import numpy as np
from PIL import Image, ImageFilter
import cv2
from pathlib import Path
from scipy import ndimage, signal
from sklearn.cluster import DBSCAN, KMeans
import json
from typing import Dict, List, Tuple, Optional, Set
import logging

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

class PerfectIconExtractor:
    """Extract icons perfectly from any grid layout"""
    
    def __init__(self, grid_size: Optional[Tuple[int, int]] = None):
        self.grid_size = grid_size
        
    def extract_icons(self, image_path: str, output_dir: str = "perfect_icons"):
        """Extract icons with perfect isolation"""
        logger.info("\n🎯 Perfect Icon Extractor")
        logger.info("=" * 50)
        
        # Setup
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        (output_path / "icons").mkdir(exist_ok=True)
        (output_path / "preview").mkdir(exist_ok=True)
        (output_path / "debug").mkdir(exist_ok=True)
        
        # Load image
        img = Image.open(image_path)
        img_array = np.array(img.convert('RGB'))
        
        logger.info(f"📷 Image: {Path(image_path).name}")
        logger.info(f"📐 Size: {img.size}")
        
        # Detect grid
        if self.grid_size:
            rows, cols = self.grid_size
            logger.info(f"📊 Using specified grid: {cols}x{rows}")
        else:
            rows, cols = self._detect_grid_smart(img_array)
            logger.info(f"📊 Auto-detected grid: {cols}x{rows}")
        
        # Validate grid
        if not self._validate_grid(img_array, rows, cols):
            logger.warning("⚠️  Grid validation failed, trying alternative detection...")
            rows, cols = self._detect_grid_alternative(img_array)
            logger.info(f"📊 Alternative grid: {cols}x{rows}")
        
        # Analyze background
        bg_info = self._analyze_background(img_array, rows, cols)
        logger.info(f"🎯 Background: {bg_info['type']} (RGB{tuple(bg_info['color'].astype(int))})")
        
        # Create global mask of all non-background pixels
        global_mask = self._create_global_mask(img_array, bg_info)
        
        # Save debug visualizations
        Image.fromarray((global_mask * 255).astype(np.uint8)).save(
            output_path / "debug" / "global_mask.png")
        
        grid_viz = self._create_grid_visualization(img_array, rows, cols)
        Image.fromarray(grid_viz).save(output_path / "debug" / "grid_layout.png")
        
        # Find individual icons using connected components
        icons = self._find_individual_icons(global_mask, rows, cols)
        logger.info(f"🔍 Found {len(icons)} individual icons")
        logger.info(f"🔍 Global mask has {np.sum(global_mask)} non-background pixels\n")
        
        # Process each icon
        results = []
        names = self._get_names(len(icons), rows, cols)
        
        for idx, icon_info in enumerate(icons):
            name = names[idx]
            logger.info(f"Processing {idx+1}/{len(icons)}: {name}")
            
            # Extract just this icon
            icon_img = self._extract_single_icon(img, img_array, icon_info, bg_info)
            
            if icon_img:
                # Save
                icon_path = output_path / "icons" / f"{name}.png"
                icon_img.save(icon_path, "PNG", optimize=True)
                
                # Create preview showing the extraction area
                preview_img = self._create_extraction_preview(
                    img, icon_info, icon_img)
                preview_img.save(output_path / "preview" / f"{name}_preview.png")
                
                logger.info(f"  ✅ Size: {icon_img.size[0]}x{icon_img.size[1]}")
                results.append({
                    'name': name, 
                    'success': True, 
                    'size': icon_img.size,
                    'grid_pos': icon_info['grid_pos']
                })
            else:
                logger.info(f"  ❌ Failed")
                results.append({
                    'name': name, 
                    'success': False,
                    'grid_pos': icon_info['grid_pos']
                })
        
        # Create showcase
        self._create_showcase(output_path, rows, cols)
        
        # Save metadata
        metadata = {
            'source': Path(image_path).name,
            'grid': {'rows': rows, 'cols': cols},
            'background': {
                'color': bg_info['color'].tolist(),
                'type': bg_info['type']
            },
            'extracted': len([r for r in results if r['success']]),
            'total_cells': rows * cols,
            'results': results
        }
        
        with open(output_path / "metadata.json", 'w') as f:
            json.dump(metadata, f, indent=2)
        
        success = sum(1 for r in results if r['success'])
        logger.info(f"\n✨ Complete! {success}/{len(icons)} icons extracted")
        logger.info(f"📁 Results in: {output_path}/")
        
        return results
    
    def _detect_grid_smart(self, img_array: np.ndarray) -> Tuple[int, int]:
        """Smart grid detection for any layout including non-square grids"""
        h, w = img_array.shape[:2]
        
        # Method 1: Try common grid patterns first
        common_grids = [
            (3, 4), (4, 3),  # Most common icon grids
            (3, 3), (4, 4),  # Square grids
            (2, 4), (4, 2),  # Rectangular
            (2, 5), (5, 2),  # Long strips
            (1, 4), (4, 1),  # Single row/column
            (2, 3), (3, 2),  # Small grids
        ]
        
        best_grid = None
        best_score = -1
        
        for rows, cols in common_grids:
            if self._validate_grid(img_array, rows, cols):
                score = self._score_grid_layout(img_array, rows, cols)
                if score > best_score:
                    best_score = score
                    best_grid = (rows, cols)
        
        if best_grid and best_score > 50:  # Lowered threshold for better detection
            return best_grid
        
        # Method 2: Edge-based detection (only if common patterns failed)
        rows_edge, cols_edge = self._detect_grid_by_edges(img_array)
        if rows_edge and cols_edge and rows_edge <= 5 and cols_edge <= 5:  # Limit to reasonable sizes
            if self._validate_grid(img_array, rows_edge, cols_edge):
                return (rows_edge, cols_edge)
        
        # Method 3: Content-based detection
        best_grid = self._detect_grid_by_content(img_array)
        if best_grid:
            return best_grid
        
        # Method 4: Fallback based on image dimensions
        return self._estimate_grid_from_dimensions(w, h)
    
    def _detect_grid_by_edges(self, img_array: np.ndarray) -> Tuple[Optional[int], Optional[int]]:
        """Detect grid using edge detection and line finding"""
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        
        # Apply adaptive threshold to handle different backgrounds
        binary = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                     cv2.THRESH_BINARY, 11, 2)
        
        # Find edges
        edges = cv2.Canny(binary, 50, 150)
        
        # Project to find grid lines
        h_projection = np.sum(edges, axis=1)
        v_projection = np.sum(edges, axis=0)
        
        # Find peaks (potential grid lines)
        h_peaks = self._find_regular_peaks(h_projection)
        v_peaks = self._find_regular_peaks(v_projection)
        
        if len(h_peaks) >= 2 and len(v_peaks) >= 2:
            # Calculate grid size from peaks
            rows = len(h_peaks) - 1
            cols = len(v_peaks) - 1
            
            # Validate reasonable grid size
            if 1 <= rows <= 20 and 1 <= cols <= 20:
                return (rows, cols)
        
        return (None, None)
    
    def _find_regular_peaks(self, projection: np.ndarray) -> List[int]:
        """Find regularly spaced peaks in projection"""
        # Smooth the projection
        from scipy.ndimage import gaussian_filter1d
        smoothed = gaussian_filter1d(projection, sigma=2)
        
        # Find peaks
        mean_val = np.mean(smoothed)
        threshold = mean_val + 0.5 * np.std(smoothed)
        
        peaks = []
        in_peak = False
        peak_start = 0
        
        for i, val in enumerate(smoothed):
            if val > threshold and not in_peak:
                in_peak = True
                peak_start = i
            elif val <= threshold and in_peak:
                in_peak = False
                peak_center = (peak_start + i) // 2
                peaks.append(peak_center)
        
        # Add edges as peaks if missing
        if peaks and peaks[0] > 20:
            peaks.insert(0, 0)
        if peaks and peaks[-1] < len(projection) - 20:
            peaks.append(len(projection) - 1)
        
        # Filter out peaks that are too close - increased from /30 to /8 for better grid detection
        filtered_peaks = []
        min_distance = len(projection) / 8  # Minimum distance between peaks (more restrictive)
        
        for peak in peaks:
            if not filtered_peaks or peak - filtered_peaks[-1] > min_distance:
                filtered_peaks.append(peak)
        
        return filtered_peaks
    
    def _detect_grid_by_content(self, img_array: np.ndarray) -> Optional[Tuple[int, int]]:
        """Detect grid by analyzing content distribution"""
        h, w = img_array.shape[:2]
        
        # Try various grid sizes and score them
        best_grid = None
        best_score = -1
        
        # Generate candidate grid sizes
        candidates = []
        
        # Try all reasonable grid sizes - increased minimum cell size from 50 to 120 pixels
        min_cell_size = 120  # Minimum icon size should be 120x120 pixels
        for rows in range(1, min(15, h // min_cell_size)):
            for cols in range(1, min(15, w // min_cell_size)):
                candidates.append((rows, cols))
        
        # Score each candidate
        for rows, cols in candidates:
            score = self._score_grid_layout(img_array, rows, cols)
            if score > best_score:
                best_score = score
                best_grid = (rows, cols)
        
        return best_grid
    
    def _score_grid_layout(self, img_array: np.ndarray, rows: int, cols: int) -> float:
        """Score how well a grid layout fits the content"""
        h, w = img_array.shape[:2]
        cell_h = h / rows
        cell_w = w / cols
        
        # Check if cells are reasonably sized - increased from 30 to 100 pixels minimum
        if cell_h < 100 or cell_w < 100:
            return 0
        
        # Score based on content presence in cells
        content_scores = []
        empty_cells = 0
        
        for r in range(rows):
            for c in range(cols):
                # Sample cell center region
                cy = int((r + 0.5) * cell_h)
                cx = int((c + 0.5) * cell_w)
                
                # Get a sample region
                sample_size = min(40, int(cell_h * 0.3), int(cell_w * 0.3))
                y1 = max(0, cy - sample_size)
                y2 = min(h, cy + sample_size)
                x1 = max(0, cx - sample_size)
                x2 = min(w, cx + sample_size)
                
                cell_sample = img_array[y1:y2, x1:x2]
                
                # Measure content
                if cell_sample.size > 0:
                    # Check color variance
                    color_std = np.std(cell_sample)
                    
                    # Check edge content
                    gray = cv2.cvtColor(cell_sample, cv2.COLOR_RGB2GRAY)
                    edges = cv2.Canny(gray, 30, 100)
                    edge_ratio = np.sum(edges > 0) / edges.size
                    
                    # Combined content score
                    content_score = color_std + edge_ratio * 1000
                    
                    if content_score < 10:
                        empty_cells += 1
                    
                    content_scores.append(content_score)
        
        if not content_scores:
            return 0
        
        # Calculate score
        mean_content = np.mean(content_scores)
        
        # Penalize too many empty cells
        empty_ratio = empty_cells / (rows * cols)
        if empty_ratio > 0.5:
            return 0
        
        # Prefer grids with consistent content
        if mean_content > 0:
            consistency = 1 - min(1, np.std(content_scores) / mean_content)
        else:
            consistency = 0
        
        # Prefer somewhat square cells
        aspect_ratio = cell_w / cell_h
        squareness = 1 - min(1, abs(1 - aspect_ratio))
        
        # Combined score
        score = mean_content * consistency * squareness * (1 - empty_ratio)
        
        return score
    
    def _estimate_grid_from_dimensions(self, width: int, height: int) -> Tuple[int, int]:
        """Estimate grid based on image dimensions with better defaults"""
        aspect = width / height
        
        # First try common icon grid sizes
        common_grids = [
            (3, 4), (4, 3),  # 3x4 or 4x3 (very common)
            (3, 3), (4, 4),  # Square grids
            (2, 5), (5, 2),  # Long strips
            (2, 4), (4, 2),  # Rectangular
            (1, 5), (5, 1),  # Single row/column
            (2, 3), (3, 2),  # Small grids
        ]
        
        # Find the grid that best matches the aspect ratio
        best_grid = None
        best_aspect_diff = float('inf')
        
        for rows, cols in common_grids:
            grid_aspect = cols / rows
            aspect_diff = abs(aspect - grid_aspect)
            
            # Also check if the resulting cell size would be reasonable
            cell_w = width / cols
            cell_h = height / rows
            
            if cell_w >= 80 and cell_h >= 80 and aspect_diff < best_aspect_diff:
                best_aspect_diff = aspect_diff
                best_grid = (rows, cols)
        
        if best_grid:
            return best_grid
        
        # Fallback to original logic
        if aspect > 1.5:  # Wide
            return (3, 4)  # Default to 3x4
        elif aspect < 0.67:  # Tall
            return (4, 3)  # Default to 4x3
        else:  # Square-ish
            return (3, 3)  # Default to 3x3
    
    def _detect_grid_alternative(self, img_array: np.ndarray) -> Tuple[int, int]:
        """Alternative grid detection using connected components"""
        h, w = img_array.shape[:2]
        
        # Create a simple mask of non-background content
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Find connected components
        num_labels, labels = cv2.connectedComponents(binary)
        
        # Find component centers
        centers = []
        for i in range(1, num_labels):
            mask = (labels == i).astype(np.uint8)
            M = cv2.moments(mask)
            if M["m00"] > 100:  # Filter small components
                cx = int(M["m10"] / M["m00"])
                cy = int(M["m01"] / M["m00"])
                centers.append((cx, cy))
        
        if len(centers) < 2:
            return (3, 3)  # Default fallback
        
        # Cluster centers to find grid
        x_coords = sorted(set(c[0] for c in centers))
        y_coords = sorted(set(c[1] for c in centers))
        
        # Group nearby coordinates
        x_groups = self._group_coordinates(x_coords)
        y_groups = self._group_coordinates(y_coords)
        
        cols = len(x_groups)
        rows = len(y_groups)
        
        # Validate
        if 1 <= rows <= 20 and 1 <= cols <= 20:
            return (rows, cols)
        
        return (3, 3)
    
    def _group_coordinates(self, coords: List[int], threshold: int = 50) -> List[List[int]]:
        """Group nearby coordinates"""
        if not coords:
            return []
        
        groups = [[coords[0]]]
        
        for coord in coords[1:]:
            if coord - groups[-1][-1] < threshold:
                groups[-1].append(coord)
            else:
                groups.append([coord])
        
        return groups
    
    def _validate_grid(self, img_array: np.ndarray, rows: int, cols: int) -> bool:
        """Validate if the detected grid makes sense with stricter criteria"""
        h, w = img_array.shape[:2]
        cell_h = h / rows
        cell_w = w / cols
        
        # Stricter cell dimension checks - minimum 80x80 pixels
        if cell_h < 80 or cell_w < 80:
            return False
            
        # Reject grids that are too large (likely over-segmentation)
        if rows > 10 or cols > 10:
            return False
            
        # Reject grids with extreme aspect ratios for individual cells
        cell_aspect = cell_w / cell_h
        if cell_aspect > 3 or cell_aspect < 0.33:  # Cells shouldn't be too rectangular
            return False
        
        # Check for content in at least 50% of cells (increased from 30%)
        cells_with_content = 0
        
        for r in range(rows):
            for c in range(cols):
                cy = int((r + 0.5) * cell_h)
                cx = int((c + 0.5) * cell_w)
                
                # Sample larger area from cell center
                sample_size = min(30, int(cell_h * 0.3), int(cell_w * 0.3))
                y1 = max(0, cy - sample_size)
                y2 = min(h, cy + sample_size)
                x1 = max(0, cx - sample_size)
                x2 = min(w, cx + sample_size)
                
                cell_sample = img_array[y1:y2, x1:x2]
                
                # More sophisticated content detection
                if cell_sample.size > 0:
                    std_dev = np.std(cell_sample)
                    # Check for edges/content using gradient
                    if len(cell_sample.shape) == 3:
                        gray = cv2.cvtColor(cell_sample, cv2.COLOR_RGB2GRAY)
                    else:
                        gray = cell_sample
                    
                    edges = cv2.Canny(gray, 30, 100)
                    edge_density = np.sum(edges > 0) / edges.size
                    
                    # Cell has content if it has color variation OR edge content
                    if std_dev > 10 or edge_density > 0.01:
                        cells_with_content += 1
        
        # At least 30% of cells should have content (reduced from 50% for icon grids)
        content_ratio = cells_with_content / (rows * cols)
        return content_ratio >= 0.3
    
    def _analyze_background(self, img_array: np.ndarray, rows: int, cols: int) -> Dict:
        """Analyze background color"""
        h, w = img_array.shape[:2]
        cell_h = h // rows
        cell_w = w // cols
        
        # Sample from edges and cell corners
        samples = []
        
        # Image edges
        edge_width = 5
        samples.extend(img_array[:edge_width, :].reshape(-1, 3))
        samples.extend(img_array[-edge_width:, :].reshape(-1, 3))
        samples.extend(img_array[:, :edge_width].reshape(-1, 3))
        samples.extend(img_array[:, -edge_width:].reshape(-1, 3))
        
        # Cell corners
        for r in range(rows):
            for c in range(cols):
                x1, y1 = c * cell_w, r * cell_h
                x2, y2 = (c + 1) * cell_w, (r + 1) * cell_h
                
                # Sample small regions at corners
                corner_size = 5
                corners = [
                    img_array[y1:y1+corner_size, x1:x1+corner_size],
                    img_array[y1:y1+corner_size, x2-corner_size:x2],
                    img_array[y2-corner_size:y2, x1:x1+corner_size],
                    img_array[y2-corner_size:y2, x2-corner_size:x2]
                ]
                
                for corner in corners:
                    if corner.size > 0:
                        samples.extend(corner.reshape(-1, 3))
        
        samples = np.array(samples)
        
        # Use median for robustness
        bg_color = np.median(samples, axis=0)
        
        # Determine type
        luminance = np.dot(bg_color, [0.299, 0.587, 0.114])
        
        if luminance < 30:
            bg_type = 'black'
        elif luminance > 225:
            bg_type = 'white'  
        else:
            bg_type = 'colored'
            
        return {
            'color': bg_color,
            'type': bg_type,
            'luminance': luminance
        }
    
    def _create_global_mask(self, img_array: np.ndarray, bg_info: Dict) -> np.ndarray:
        """Create mask of all non-background pixels - ULTRA aggressive"""
        bg_color = bg_info['color']
        
        # Calculate color distance
        color_dist = np.sqrt(np.sum((img_array.astype(float) - bg_color) ** 2, axis=2))
        
        # Use MUCH lower thresholds for aggressive background removal
        if bg_info['type'] == 'black':
            threshold = 5  # was 25
        elif bg_info['type'] == 'white':
            threshold = 5  # was 30
        else:
            threshold = 5  # was 35, now uniform ultra-low threshold
        
        # Create binary mask
        mask = color_dist > threshold
        
        # Light morphological operations to clean up
        kernel = np.ones((2, 2), np.uint8)
        mask = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_CLOSE, kernel)
        
        return mask.astype(bool)
    
    def _create_grid_visualization(self, img_array: np.ndarray, rows: int, cols: int) -> np.ndarray:
        """Create visualization of detected grid"""
        viz = img_array.copy()
        h, w = img_array.shape[:2]
        cell_h = h / rows
        cell_w = w / cols
        
        # Draw grid lines
        for r in range(1, rows):
            y = int(r * cell_h)
            cv2.line(viz, (0, y), (w, y), (0, 255, 0), 2)
        
        for c in range(1, cols):
            x = int(c * cell_w)
            cv2.line(viz, (x, 0), (x, h), (0, 255, 0), 2)
        
        # Draw border
        cv2.rectangle(viz, (0, 0), (w-1, h-1), (0, 255, 0), 2)
        
        # Add cell labels
        font = cv2.FONT_HERSHEY_SIMPLEX
        for r in range(rows):
            for c in range(cols):
                cy = int((r + 0.5) * cell_h)
                cx = int((c + 0.5) * cell_w)
                
                label = f"{r+1},{c+1}"
                (tw, th), _ = cv2.getTextSize(label, font, 0.6, 2)
                
                # Background for text
                cv2.rectangle(viz, (cx-tw//2-5, cy-th//2-5), 
                            (cx+tw//2+5, cy+th//2+5), (0, 0, 0), -1)
                cv2.putText(viz, label, (cx-tw//2, cy+th//2), 
                          font, 0.6, (0, 255, 0), 2)
        
        return viz
    
    def _find_individual_icons(self, global_mask: np.ndarray, 
                              rows: int, cols: int) -> List[Dict]:
        """Find individual icons using connected components within grid cells"""
        h, w = global_mask.shape
        cell_h = h // rows
        cell_w = w // cols
        icons = []
        
        # Process each grid cell
        for r in range(rows):
            for c in range(cols):
                # Define cell bounds with small overlap
                overlap = 20
                y1 = max(0, r * cell_h - overlap)
                y2 = min(h, (r + 1) * cell_h + overlap)
                x1 = max(0, c * cell_w - overlap)
                x2 = min(w, (c + 1) * cell_w + overlap)
                
                # Extract cell mask
                cell_mask = global_mask[y1:y2, x1:x2].copy()
                
                # Find connected components in this cell
                labeled, num_features = ndimage.label(cell_mask)
                
                # Debug: print cell info (commented out for production)
                # if num_features > 0:
                #     logger.info(f"  Cell ({r},{c}): {num_features} components, mask sum: {np.sum(cell_mask)}")
                
                # Find the main component (largest and most centered)
                best_component = self._find_main_component(
                    labeled, num_features, cell_mask.shape)
                
                if best_component is not None:
                    # Get bounding box of component
                    component_mask = (labeled == best_component)
                    rows_with_content = np.any(component_mask, axis=1)
                    cols_with_content = np.any(component_mask, axis=0)
                    
                    if np.any(rows_with_content) and np.any(cols_with_content):
                        comp_y1 = np.argmax(rows_with_content)
                        comp_y2 = len(rows_with_content) - np.argmax(rows_with_content[::-1])
                        comp_x1 = np.argmax(cols_with_content)
                        comp_x2 = len(cols_with_content) - np.argmax(cols_with_content[::-1])
                        
                        # Convert to image coordinates
                        icon_y1 = y1 + comp_y1
                        icon_y2 = y1 + comp_y2
                        icon_x1 = x1 + comp_x1
                        icon_x2 = x1 + comp_x2
                        
                        # Store icon info
                        icons.append({
                            'bounds': (icon_x1, icon_y1, icon_x2, icon_y2),
                            'grid_pos': (r, c),
                            'mask': component_mask,
                            'cell_bounds': (x1, y1, x2, y2),
                            'component_bounds': (comp_x1, comp_y1, comp_x2, comp_y2)
                        })
        
        return icons
    
    def _find_main_component(self, labeled: np.ndarray, num_features: int,
                            cell_shape: Tuple[int, int]) -> Optional[int]:
        """Find the main icon component in a cell"""
        if num_features == 0:
            return None
        
        h, w = cell_shape
        center_y, center_x = h / 2, w / 2
        
        best_component = None
        best_score = -1
        
        for i in range(1, num_features + 1):
            component = labeled == i
            area = np.sum(component)
            
            # Skip tiny components - reduced from 500 to 100
            if area < 100:
                continue
            
            # Skip components that are too large (likely multiple icons) - increased from 0.7 to 0.95
            max_area = h * w * 0.95
            if area > max_area:
                # logger.info(f"    Component {i}: area {area} > max {max_area:.0f}, skipping")
                continue
            
            # Calculate centroid
            y_coords, x_coords = np.where(component)
            if len(y_coords) == 0:
                continue
            
            centroid_y = np.mean(y_coords)
            centroid_x = np.mean(x_coords)
            
            # Score based on size and centrality
            dist = np.sqrt((centroid_x - center_x)**2 + (centroid_y - center_y)**2)
            max_dist = np.sqrt(center_x**2 + center_y**2)
            centrality = 1 - (dist / max_dist) if max_dist > 0 else 1
            
            # Prefer larger, more centered components
            size_score = min(area / 10000, 1.0)
            score = centrality * 1.5 + size_score
            
            if score > best_score:
                best_score = score
                best_component = i
        
        return best_component
    
    def _extract_single_icon(self, img: Image.Image, img_array: np.ndarray,
                            icon_info: Dict, bg_info: Dict) -> Optional[Image.Image]:
        """Extract a single icon cleanly"""
        x1, y1, x2, y2 = icon_info['bounds']
        
        # Add small padding
        pad = 5
        x1 = max(0, x1 - pad)
        y1 = max(0, y1 - pad)
        x2 = min(img_array.shape[1], x2 + pad)
        y2 = min(img_array.shape[0], y2 + pad)
        
        # Extract region
        icon_region = img_array[y1:y2, x1:x2]
        
        # Create precise mask for just this icon
        icon_mask = self._create_precise_mask(icon_region, bg_info)
        
        if icon_mask is None or np.sum(icon_mask) < 100:
            return None
        
        # Create RGBA image
        icon_img = Image.fromarray(icon_region)
        rgba = icon_img.convert('RGBA')
        rgba_array = np.array(rgba)
        
        # Apply smooth alpha
        alpha = icon_mask.astype(float)
        
        # Multi-stage smoothing for quality
        alpha = cv2.GaussianBlur(alpha, (3, 3), 0.8)
        alpha = cv2.GaussianBlur(alpha, (5, 5), 1.2)
        
        rgba_array[:,:,3] = (alpha * 255).astype(np.uint8)
        
        # Crop to content
        rows = np.any(icon_mask, axis=1)
        cols = np.any(icon_mask, axis=0)
        
        if np.any(rows) and np.any(cols):
            cy1 = np.argmax(rows)
            cy2 = len(rows) - np.argmax(rows[::-1])
            cx1 = np.argmax(cols)
            cx2 = len(cols) - np.argmax(cols[::-1])
            
            # Tight crop with minimal padding
            pad = 2
            cy1 = max(0, cy1 - pad)
            cx1 = max(0, cx1 - pad)
            cy2 = min(icon_mask.shape[0], cy2 + pad)
            cx2 = min(icon_mask.shape[1], cx2 + pad)
            
            rgba_array = rgba_array[cy1:cy2, cx1:cx2]
        
        result = Image.fromarray(rgba_array, 'RGBA')
        
        # Subtle sharpening
        result = result.filter(ImageFilter.UnsharpMask(radius=0.5, percent=20))
        
        return result
    
    def _create_precise_mask(self, icon_region: np.ndarray, bg_info: Dict) -> Optional[np.ndarray]:
        """Create precise mask for a single icon - ULTRA aggressive background removal"""
        # Use the global background color - this is what was detected for the whole image
        global_bg_color = bg_info['color'].astype(float)
        
        # ALSO detect local background color for this specific icon region
        local_bg_color = self._detect_local_background(icon_region)
        
        # We'll check against BOTH backgrounds
        bg_colors = [global_bg_color]
        if local_bg_color is not None:
            bg_colors.append(local_bg_color)
        
        # Convert icon region to float
        icon_float = icon_region.astype(float)
        
        # Initialize combined mask
        combined_mask = np.zeros(icon_region.shape[:2], dtype=bool)
        
        # Check against each background color
        for bg_color in bg_colors:
            # Method 1: Simple color distance with EXTREMELY low threshold
            color_dist = np.sqrt(np.sum((icon_float - bg_color) ** 2, axis=2))
            
            # Use ULTRA aggressive threshold - even tiny differences count
            threshold = 8  # Slightly increased for better tolerance with compression artifacts
            mask1 = color_dist > threshold
        
            # Method 2: Check each channel individually with VERY low threshold
            # Sometimes one channel might be very close but others differ
            r_diff = np.abs(icon_float[:,:,0] - bg_color[0])
            g_diff = np.abs(icon_float[:,:,1] - bg_color[1]) 
            b_diff = np.abs(icon_float[:,:,2] - bg_color[2])
            
            # If ANY channel differs by more than threshold, it's not background
            channel_threshold = 5  # Slightly increased for tolerance
            mask2 = (r_diff > channel_threshold) | (g_diff > channel_threshold) | (b_diff > channel_threshold)
        
            # Method 3: Maximum channel difference
            # If the maximum difference across any channel is > threshold, it's not background
            max_diff = np.maximum(r_diff, np.maximum(g_diff, b_diff))
            mask3 = max_diff > 6  # Slightly increased
        
            # Method 4: Use HSV color space for better separation
            # Convert both bg and icon to HSV
            bg_hsv = cv2.cvtColor(np.array([[bg_color.astype(np.uint8)]]), cv2.COLOR_RGB2HSV)[0,0]
            icon_hsv = cv2.cvtColor(icon_region, cv2.COLOR_RGB2HSV)
            
            # Check hue and saturation differences
            h_diff = np.abs(icon_hsv[:,:,0].astype(float) - bg_hsv[0])
            # Handle hue wrap-around
            h_diff = np.minimum(h_diff, 180 - h_diff)
            s_diff = np.abs(icon_hsv[:,:,1].astype(float) - bg_hsv[1])
            v_diff = np.abs(icon_hsv[:,:,2].astype(float) - bg_hsv[2])
            
            # Very sensitive to any HSV differences
            mask4 = (h_diff > 10) | (s_diff > 10) | (v_diff > 8)
            
            # Combine all masks for this background color
            bg_mask = mask1 | mask2 | mask3 | mask4
            
            # Update combined mask - pixel is foreground if it's not ANY of the backgrounds
            if len(combined_mask[combined_mask == True]) == 0:
                combined_mask = bg_mask
            else:
                combined_mask = combined_mask & bg_mask
        
        # Final mask is the intersection - only keep pixels that are not similar to ANY background
        mask = combined_mask
        
        # Additional step: Use flood fill from corners to catch enclosed backgrounds
        mask = self._remove_enclosed_background(icon_region, mask)
        
        # Minimal cleanup to preserve details
        kernel = np.ones((2, 2), np.uint8)
        mask = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_OPEN, kernel)
        
        # Fill holes
        mask = ndimage.binary_fill_holes(mask > 0)
        
        # Find largest component (the main icon)
        labeled, num_features = ndimage.label(mask)
        
        if num_features == 0:
            return None
        
        # Find largest component
        largest_component = None
        largest_area = 0
        
        for i in range(1, num_features + 1):
            area = np.sum(labeled == i)
            if area > largest_area:
                largest_area = area
                largest_component = i
        
        if largest_component is None:
            return None
        
        return (labeled == largest_component).astype(bool)
    
    def _detect_local_background(self, icon_region: np.ndarray) -> Optional[np.ndarray]:
        """Detect the local background color within an icon region"""
        h, w = icon_region.shape[:2]
        
        # Sample from corners and edges of the icon region
        corner_size = min(10, h//10, w//10)
        if corner_size < 3:
            return None
            
        samples = []
        
        # Corners
        corners = [
            icon_region[:corner_size, :corner_size],  # Top-left
            icon_region[:corner_size, -corner_size:],  # Top-right
            icon_region[-corner_size:, :corner_size],  # Bottom-left
            icon_region[-corner_size:, -corner_size:]  # Bottom-right
        ]
        
        # Edges
        edge_width = min(5, h//20, w//20)
        if edge_width >= 2:
            edges = [
                icon_region[:edge_width, :],  # Top edge
                icon_region[-edge_width:, :],  # Bottom edge
                icon_region[:, :edge_width],  # Left edge
                icon_region[:, -edge_width:]  # Right edge
            ]
            corners.extend(edges)
        
        # Collect samples
        for region in corners:
            if region.size > 0:
                samples.extend(region.reshape(-1, 3))
        
        if len(samples) < 10:
            return None
            
        samples = np.array(samples)
        
        # Use k-means to find dominant colors in the samples
        from sklearn.cluster import KMeans
        
        # Find 2-3 dominant colors
        n_colors = min(3, len(np.unique(samples, axis=0)))
        if n_colors < 2:
            return None
            
        try:
            kmeans = KMeans(n_clusters=n_colors, n_init=10, random_state=0)
            kmeans.fit(samples)
            
            # Find the most common color (likely background)
            labels = kmeans.labels_
            unique, counts = np.unique(labels, return_counts=True)
            dominant_idx = unique[np.argmax(counts)]
            dominant_color = kmeans.cluster_centers_[dominant_idx]
            
            # Check if this color appears in a significant portion of corners
            color_dist = np.sqrt(np.sum((samples - dominant_color) ** 2, axis=1))
            similar_pixels = np.sum(color_dist < 10)
            
            if similar_pixels > len(samples) * 0.3:  # At least 30% of corner pixels
                return dominant_color.astype(float)
                
        except:
            pass
            
        return None
    
    def _remove_enclosed_background(self, icon_region: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """Remove enclosed background using flood fill from corners"""
        h, w = mask.shape
        
        # Create a padded mask for flood fill
        padded_mask = np.pad(mask.astype(np.uint8), 1, constant_values=0)
        
        # Flood fill from corners
        filled = padded_mask.copy()
        
        # Fill from all four corners
        corners = [(0, 0), (0, w+1), (h+1, 0), (h+1, w+1)]
        
        for corner_y, corner_x in corners:
            # Only fill if the corner is background (not in mask)
            if filled[corner_y, corner_x] == 0:
                cv2.floodFill(filled, None, (corner_x, corner_y), 255)
        
        # Remove padding
        filled = filled[1:-1, 1:-1]
        
        # Invert to get foreground mask
        # Areas that were filled are background, areas that weren't are foreground
        foreground_mask = (filled == 0)
        
        # Combine with original mask - keep pixels that are either:
        # 1. In the original mask (detected as different from background)
        # 2. Not reachable from corners (enclosed by foreground)
        final_mask = mask | foreground_mask
        
        return final_mask
    
    def _get_names(self, count: int, rows: int, cols: int) -> List[str]:
        """Get appropriate names for icons - always use grid-based naming"""
        names = []
        
        # Always use grid-based naming for consistency
        for r in range(rows):
            for c in range(cols):
                names.append(f"icon_r{r+1:02d}_c{c+1:02d}")
        
        return names[:count]
    
    def _create_extraction_preview(self, full_img: Image.Image, 
                                  icon_info: Dict, extracted: Image.Image) -> Image.Image:
        """Create preview showing extraction area"""
        x1, y1, x2, y2 = icon_info['bounds']
        
        # Create preview with original region and extracted result
        region = full_img.crop((x1, y1, x2, y2))
        
        w = region.width + extracted.width + 30
        h = max(region.height, extracted.height) + 20
        
        preview = Image.new('RGB', (w, h), 'white')
        
        # Original region
        preview.paste(region, (10, 10))
        
        # Draw red border around extraction area
        from PIL import ImageDraw
        draw = ImageDraw.Draw(preview)
        draw.rectangle([9, 9, 11 + region.width, 11 + region.height], 
                      outline='red', width=2)
        
        # Extracted result with checkerboard
        x_off = region.width + 20
        for y in range(extracted.height):
            for x in range(extracted.width):
                if (x // 10 + y // 10) % 2 == 0:
                    preview.putpixel((x_off + x, 10 + y), (230, 230, 230))
        
        preview.paste(extracted, (x_off, 10), extracted)
        
        return preview
    
    def _create_showcase(self, output_path: Path, rows: int, cols: int):
        """Create showcase maintaining grid layout"""
        icons_dir = output_path / "icons"
        icon_files = list(icons_dir.glob("*.png"))
        
        if not icon_files:
            return
        
        # Settings
        cell_size = 150
        margin = 20
        
        w = cols * cell_size + (cols + 1) * margin
        h = rows * cell_size + (rows + 1) * margin
        
        showcase = Image.new('RGBA', (w, h), (255, 255, 255, 255))
        
        # Load and place icons
        for icon_file in icon_files:
            # Extract position from filename
            name = icon_file.stem
            if name.startswith("icon_r"):
                # Parse row and column from name like "icon_r02_c03"
                try:
                    parts = name.split('_')
                    r = int(parts[1][1:]) - 1
                    c = int(parts[2][1:]) - 1
                except:
                    continue
            else:
                # For special named icons, find position
                continue
            
            if 0 <= r < rows and 0 <= c < cols:
                icon = Image.open(icon_file)
                icon.thumbnail((cell_size - 10, cell_size - 10), Image.Resampling.LANCZOS)
                
                x = margin + c * (cell_size + margin) + (cell_size - icon.width) // 2
                y = margin + r * (cell_size + margin) + (cell_size - icon.height) // 2
                
                showcase.paste(icon, (x, y), icon)
        
        showcase.save(output_path / "showcase.png")
        logger.info(f"📸 Created showcase.png")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Perfect Icon Extractor - Handles any grid size')
    parser.add_argument('image', help='Input image')
    parser.add_argument('-o', '--output', default='perfect_icons', help='Output directory')
    parser.add_argument('-g', '--grid', nargs=2, type=int, metavar=('ROWS', 'COLS'),
                       help='Force specific grid size (e.g., -g 2 5 for 2 rows, 5 columns)')
    
    args = parser.parse_args()
    
    grid = tuple(args.grid) if args.grid else None
    extractor = PerfectIconExtractor(grid_size=grid)
    extractor.extract_icons(args.image, args.output)

if __name__ == "__main__":
    main()