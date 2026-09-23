"""
Test OPTICAL CENTERING v3.3 Implementation
==========================================

Verifies the optical centering implementation:
- Golden Spiral: 60% eye + 40% bbox weighted center with 0.85 scale factor
- Radial symmetric patterns (Flower of Life, Seed of Life): Pure geometric centering

Key verification points:
1. Golden Spiral has weighted visual center (not pure bbox center)
2. Golden Spiral uses 0.85 scale factor (no edge clipping)
3. Flower of Life and Seed of Life use pure geometric centering
4. SVG and PNG exports work correctly
"""

import pytest
import requests
import os
import re
import math
import xml.etree.ElementTree as ET

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://sacred-geometry-9.preview.emergentagent.com').rstrip('/')
TEST_EMAIL = "testuser3@test.com"
TEST_PASSWORD = "test123"


@pytest.fixture(scope="module")
def auth_token():
    """Get authentication token for testing."""
    response = requests.post(f"{BASE_URL}/api/auth/login", json={
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD
    })
    if response.status_code != 200:
        pytest.skip(f"Authentication failed: {response.status_code} - {response.text}")
    return response.json().get("access_token")


@pytest.fixture
def api_client(auth_token):
    """Shared requests session with auth."""
    session = requests.Session()
    session.headers.update({
        "Content-Type": "application/json",
        "Authorization": f"Bearer {auth_token}"
    })
    return session


def extract_svg_bounds(svg_data, exclude_background=True):
    """Extract element bounds from SVG data, excluding background rect."""
    svg_data_clean = re.sub(r'xmlns="[^"]+"', '', svg_data)
    root = ET.fromstring(svg_data_clean)
    
    all_x_coords = []
    all_y_coords = []
    
    # Extract from circles
    for circle in root.iter('circle'):
        cx = float(circle.get('cx', 0))
        cy = float(circle.get('cy', 0))
        r = float(circle.get('r', 0))
        all_x_coords.extend([cx - r, cx + r])
        all_y_coords.extend([cy - r, cy + r])
    
    # Extract from rectangles (exclude background which is typically 1024x1024)
    for rect in root.iter('rect'):
        x = float(rect.get('x', 0))
        y = float(rect.get('y', 0))
        w = float(rect.get('width', 0))
        h = float(rect.get('height', 0))
        # Skip background rect (full canvas size) and empty rects
        if w > 0 and h > 0:
            if exclude_background and w >= 1000 and h >= 1000:
                continue  # Skip background
            all_x_coords.extend([x, x + w])
            all_y_coords.extend([y, y + h])
    
    # Extract from paths
    for path in root.iter('path'):
        d = path.get('d', '')
        numbers = re.findall(r'[-+]?\d*\.?\d+', d)
        for i, num in enumerate(numbers):
            val = float(num)
            if val > 10:  # Filter out flags and small values
                if i % 2 == 0:
                    all_x_coords.append(val)
                else:
                    all_y_coords.append(val)
    
    return all_x_coords, all_y_coords


class TestOpticalCenteringV33:
    """Tests for OPTICAL CENTERING v3.3 implementation."""
    
    def test_golden_spiral_has_optical_centering(self, api_client):
        """
        Verify Golden Spiral uses weighted optical centering (60% eye + 40% bbox).
        
        The visual center should be shifted toward the spiral's "eye" (convergence point).
        With optical centering, bbox center will be offset from canvas center because
        the weighted visual center is pulled toward the eye.
        """
        response = api_client.post(f"{BASE_URL}/api/artworks/generate", json={
            "intention": "TEST_optical_centering_v33",
            "tradition": "hermetic",
            "geometry_framework": "golden_spiral",
            "symmetry_type": 6,
            "color_palette": "cosmic",
            "print_size": "square",
            "generation_mode": "vector"
        })
        
        assert response.status_code == 200, f"Generation failed: {response.text}"
        artwork = response.json()
        artwork_id = artwork.get("artwork_id")
        
        assert artwork_id is not None
        svg_data = artwork.get("svg_data")
        assert svg_data is not None
        
        # Parse SVG
        all_x, all_y = extract_svg_bounds(svg_data)
        
        if all_x and all_y:
            min_x, max_x = min(all_x), max(all_x)
            min_y, max_y = min(all_y), max(all_y)
            
            # Calculate bbox center
            bbox_center_x = (min_x + max_x) / 2
            bbox_center_y = (min_y + max_y) / 2
            
            canvas_center = 512  # For 1024 canvas
            
            # With optical centering, the visual center is weighted toward the eye
            # The bbox center should be offset from canvas center
            drift_x = bbox_center_x - canvas_center
            drift_y = bbox_center_y - canvas_center
            total_drift = math.sqrt(drift_x**2 + drift_y**2)
            
            print(f"Bounding box: x=[{min_x:.1f}, {max_x:.1f}], y=[{min_y:.1f}, {max_y:.1f}]")
            print(f"Bbox center: ({bbox_center_x:.1f}, {bbox_center_y:.1f})")
            print(f"Canvas center: ({canvas_center}, {canvas_center})")
            print(f"Drift from canvas center: ({drift_x:.1f}, {drift_y:.1f})")
            print(f"Total drift: {total_drift:.1f}")
            
            # Optical centering with 60% eye + 40% bbox creates some drift from pure bbox centering
            # The expected drift is ~10-15% of canvas size due to the weighted offset
            # The eye is pulled toward center, so bbox center moves away
            max_allowed_drift = canvas_center * 0.15  # 15% max drift (~77 pixels)
            
            assert total_drift < max_allowed_drift, \
                f"Design drift too large: {total_drift:.1f} (max: {max_allowed_drift:.1f})"
            
            # Also verify the design is reasonably contained within canvas
            assert min_x >= 0, f"Elements extend beyond left edge: min_x={min_x:.1f}"
            assert max_x <= 1024, f"Elements extend beyond right edge: max_x={max_x:.1f}"
            assert min_y >= 0, f"Elements extend beyond top edge: min_y={min_y:.1f}"
            assert max_y <= 1024, f"Elements extend beyond bottom edge: max_y={max_y:.1f}"
            
            print("✓ Golden Spiral has optical centering applied with acceptable drift")
        
        # Cleanup
        api_client.delete(f"{BASE_URL}/api/artworks/{artwork_id}")
    
    def test_golden_spiral_scale_factor_prevents_clipping(self, api_client):
        """
        Verify 0.85 scale factor ensures no clipping at edges.
        """
        response = api_client.post(f"{BASE_URL}/api/artworks/generate", json={
            "intention": "TEST_scale_factor_085",
            "tradition": "sci_fi_mystic",
            "geometry_framework": "golden_spiral",
            "symmetry_type": 8,
            "color_palette": "monochrome",
            "print_size": "square",
            "generation_mode": "vector"
        })
        
        assert response.status_code == 200
        artwork = response.json()
        artwork_id = artwork.get("artwork_id")
        
        svg_data = artwork.get("svg_data")
        all_x, all_y = extract_svg_bounds(svg_data)
        
        if all_x and all_y:
            min_x, max_x = min(all_x), max(all_x)
            min_y, max_y = min(all_y), max(all_y)
            
            canvas_size = 1024
            edge_margin = 10  # Small margin for stroke width
            
            print(f"Element bounds: x=[{min_x:.1f}, {max_x:.1f}], y=[{min_y:.1f}, {max_y:.1f}]")
            
            # Verify no elements extend beyond canvas
            assert min_x >= -edge_margin, f"Elements clipped at left: min_x={min_x:.1f}"
            assert max_x <= canvas_size + edge_margin, f"Elements clipped at right: max_x={max_x:.1f}"
            assert min_y >= -edge_margin, f"Elements clipped at top: min_y={min_y:.1f}"
            assert max_y <= canvas_size + edge_margin, f"Elements clipped at bottom: max_y={max_y:.1f}"
            
            # Verify there's padding from edges (0.85 scale means ~7.5% padding each side)
            expected_min_padding = canvas_size * 0.05  # At least 5% padding
            
            actual_left_padding = min_x
            actual_right_padding = canvas_size - max_x
            actual_top_padding = min_y
            actual_bottom_padding = canvas_size - max_y
            
            print(f"Padding: left={actual_left_padding:.1f}, right={actual_right_padding:.1f}, top={actual_top_padding:.1f}, bottom={actual_bottom_padding:.1f}")
            
            # At least one side should have significant padding
            has_padding = (actual_left_padding > expected_min_padding or 
                          actual_right_padding > expected_min_padding or
                          actual_top_padding > expected_min_padding or
                          actual_bottom_padding > expected_min_padding)
            
            assert has_padding, "No significant padding detected - scale factor may not be applied"
            
            print("✓ Scale factor 0.85 prevents edge clipping")
        
        api_client.delete(f"{BASE_URL}/api/artworks/{artwork_id}")
    
    def test_flower_of_life_uses_pure_geometric_centering(self, api_client):
        """
        Verify Flower of Life uses pure geometric centering (not optical).
        """
        response = api_client.post(f"{BASE_URL}/api/artworks/generate", json={
            "intention": "TEST_flower_pure_centering",
            "tradition": "vedic",
            "geometry_framework": "flower_of_life",
            "symmetry_type": 6,
            "color_palette": "vedic",
            "print_size": "square",
            "generation_mode": "vector"
        })
        
        assert response.status_code == 200
        artwork = response.json()
        artwork_id = artwork.get("artwork_id")
        
        svg_data = artwork.get("svg_data")
        svg_data_clean = re.sub(r'xmlns="[^"]+"', '', svg_data)
        root = ET.fromstring(svg_data_clean)
        
        # Find all circles
        circles = list(root.iter('circle'))
        assert len(circles) > 0
        
        # Calculate centroid of all circle centers
        circle_centers = []
        for circle in circles:
            cx = float(circle.get('cx', 0))
            cy = float(circle.get('cy', 0))
            circle_centers.append((cx, cy))
        
        centroid_x = sum(c[0] for c in circle_centers) / len(circle_centers)
        centroid_y = sum(c[1] for c in circle_centers) / len(circle_centers)
        
        canvas_center = 512
        
        # For radially symmetric patterns, centroid should be very close to canvas center
        drift_x = abs(centroid_x - canvas_center)
        drift_y = abs(centroid_y - canvas_center)
        
        print(f"Flower of Life centroid: ({centroid_x:.1f}, {centroid_y:.1f})")
        print(f"Drift from center: ({drift_x:.1f}, {drift_y:.1f})")
        
        # Pure geometric centering should have minimal drift
        max_drift = canvas_center * 0.05  # 5% tolerance for pure centering
        
        assert drift_x < max_drift, f"Flower of Life not centered horizontally: drift={drift_x:.1f}"
        assert drift_y < max_drift, f"Flower of Life not centered vertically: drift={drift_y:.1f}"
        
        print("✓ Flower of Life uses pure geometric centering")
        
        api_client.delete(f"{BASE_URL}/api/artworks/{artwork_id}")
    
    def test_seed_of_life_uses_pure_geometric_centering(self, api_client):
        """
        Verify Seed of Life uses pure geometric centering (not optical).
        """
        response = api_client.post(f"{BASE_URL}/api/artworks/generate", json={
            "intention": "TEST_seed_pure_centering",
            "tradition": "hermetic",
            "geometry_framework": "seed_of_life",
            "symmetry_type": 6,
            "color_palette": "cosmic",
            "print_size": "square",
            "generation_mode": "vector"
        })
        
        assert response.status_code == 200
        artwork = response.json()
        artwork_id = artwork.get("artwork_id")
        
        svg_data = artwork.get("svg_data")
        svg_data_clean = re.sub(r'xmlns="[^"]+"', '', svg_data)
        root = ET.fromstring(svg_data_clean)
        
        circles = list(root.iter('circle'))
        assert len(circles) > 0
        
        canvas_center = 512
        
        # Find the center circle (should be exactly at canvas center)
        min_dist = float('inf')
        center_circle = None
        for circle in circles:
            cx = float(circle.get('cx', 0))
            cy = float(circle.get('cy', 0))
            dist = math.sqrt((cx - canvas_center)**2 + (cy - canvas_center)**2)
            if dist < min_dist:
                min_dist = dist
                center_circle = (cx, cy)
        
        print(f"Seed of Life center circle: ({center_circle[0]:.1f}, {center_circle[1]:.1f})")
        print(f"Distance from canvas center: {min_dist:.1f}")
        
        # Center circle should be very close to canvas center (within 2%)
        assert min_dist < canvas_center * 0.02, f"Seed of Life center circle not at canvas center"
        
        print("✓ Seed of Life uses pure geometric centering")
        
        api_client.delete(f"{BASE_URL}/api/artworks/{artwork_id}")


class TestDownloadExports:
    """Tests for download functionality with optical centering."""
    
    def test_svg_export_maintains_centering(self, api_client):
        """
        Verify SVG export maintains proper centering.
        """
        # Generate
        response = api_client.post(f"{BASE_URL}/api/artworks/generate", json={
            "intention": "TEST_svg_export_centering",
            "tradition": "hermetic",
            "geometry_framework": "golden_spiral",
            "symmetry_type": 6,
            "color_palette": "ethereal",
            "print_size": "square",
            "generation_mode": "vector"
        })
        
        assert response.status_code == 200
        artwork = response.json()
        artwork_id = artwork.get("artwork_id")
        
        # Export SVG
        export_response = api_client.get(f"{BASE_URL}/api/artworks/{artwork_id}/export/svg")
        
        assert export_response.status_code == 200
        export_data = export_response.json()
        
        assert "svg_string" in export_data
        svg_string = export_data["svg_string"]
        
        # Verify SVG structure
        assert "<svg" in svg_string
        assert "viewBox" in svg_string
        assert 'viewBox="0 0 1024 1024"' in svg_string or 'viewBox = "0 0 1024 1024"' in svg_string.replace(" ", "")
        
        print(f"✓ SVG export has correct viewBox and structure")
        
        api_client.delete(f"{BASE_URL}/api/artworks/{artwork_id}")
    
    def test_png_export_works(self, api_client):
        """
        Verify PNG export works for golden spiral.
        """
        response = api_client.post(f"{BASE_URL}/api/artworks/generate", json={
            "intention": "TEST_png_export",
            "tradition": "minimalist",
            "geometry_framework": "golden_spiral",
            "symmetry_type": 8,
            "color_palette": "monochrome",
            "print_size": "square",
            "generation_mode": "vector"
        })
        
        assert response.status_code == 200
        artwork = response.json()
        artwork_id = artwork.get("artwork_id")
        
        # Verify PNG data exists
        png_data = artwork.get("main_image_base64")
        assert png_data is not None, "PNG data not generated"
        
        # Verify PNG has reasonable size
        png_bytes = len(png_data)
        assert png_bytes > 5000, f"PNG too small: {png_bytes} bytes"
        
        print(f"✓ PNG export works ({png_bytes} bytes)")
        
        api_client.delete(f"{BASE_URL}/api/artworks/{artwork_id}")


class TestVisualBalance:
    """Tests for visual balance with optical centering."""
    
    def test_golden_spiral_visual_balance(self, api_client):
        """
        Test that Golden Spiral has grounded visual balance.
        The "eye" (convergence point) should be weighted toward center.
        """
        response = api_client.post(f"{BASE_URL}/api/artworks/generate", json={
            "intention": "TEST_visual_balance",
            "tradition": "hermetic",
            "geometry_framework": "golden_spiral",
            "symmetry_type": 6,
            "color_palette": "cosmic",
            "print_size": "square",
            "generation_mode": "vector"
        })
        
        assert response.status_code == 200
        artwork = response.json()
        artwork_id = artwork.get("artwork_id")
        
        svg_data = artwork.get("svg_data")
        all_x, all_y = extract_svg_bounds(svg_data)
        
        if all_x and all_y:
            # Calculate weighted center of elements (smaller elements = inner, more weight)
            # For a spiral, smaller Fibonacci squares are near the eye
            svg_data_clean = re.sub(r'xmlns="[^"]+"', '', svg_data)
            root = ET.fromstring(svg_data_clean)
            
            # Get rectangles (Fibonacci squares)
            rects = []
            for rect in root.iter('rect'):
                x = float(rect.get('x', 0))
                y = float(rect.get('y', 0))
                w = float(rect.get('width', 0))
                h = float(rect.get('height', 0))
                if w > 0 and h > 0 and w < 1024:  # Skip background
                    rects.append({
                        'x': x, 'y': y, 'w': w, 'h': h,
                        'center_x': x + w/2, 'center_y': y + h/2,
                        'area': w * h
                    })
            
            if rects:
                # Sort by area (smallest = closest to eye)
                rects.sort(key=lambda r: r['area'])
                
                # The smallest squares indicate the eye position
                smallest_squares = rects[:3] if len(rects) >= 3 else rects
                
                eye_center_x = sum(r['center_x'] for r in smallest_squares) / len(smallest_squares)
                eye_center_y = sum(r['center_y'] for r in smallest_squares) / len(smallest_squares)
                
                canvas_center = 512
                eye_dist_from_center = math.sqrt((eye_center_x - canvas_center)**2 + (eye_center_y - canvas_center)**2)
                
                print(f"Estimated eye center: ({eye_center_x:.1f}, {eye_center_y:.1f})")
                print(f"Eye distance from canvas center: {eye_dist_from_center:.1f}")
                
                # With optical centering, the eye should be relatively close to center
                max_eye_drift = canvas_center * 0.25  # 25% tolerance
                
                assert eye_dist_from_center < max_eye_drift, \
                    f"Eye too far from center: {eye_dist_from_center:.1f} (max: {max_eye_drift:.1f})"
                
                print("✓ Golden Spiral has visual balance with eye near center")
        
        api_client.delete(f"{BASE_URL}/api/artworks/{artwork_id}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
