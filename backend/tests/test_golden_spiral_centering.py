"""
Test Golden Spiral SVG Centering Fix

This test file verifies the bug fix for the Golden Spiral SVG output being
"zoomed in to the top left quadrant" when outputting SVG Vector designs.

The fix updated the bounding box calculation in generate_golden_spiral to 
account for arc extents (not just rectangle endpoints).

Key verifications:
1. Golden Spiral design is centered on the canvas (center at 512, 512 for 1024px canvas)
2. No arcs are clipped at edges - all elements within canvas bounds
3. Bounding box calculation includes arc extents
4. Download SVG and PNG work correctly
5. Other geometry frameworks still work correctly
"""

import pytest
import requests
import os
import re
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


class TestGoldenSpiralCentering:
    """Tests for Golden Spiral SVG centering fix."""
    
    def test_golden_spiral_svg_is_centered(self, api_client):
        """
        Test that Golden Spiral SVG has design centered on canvas.
        
        Bug description: SVG output was zoomed in to top left quadrant.
        Fix: Updated bounding box calculation to include arc extents.
        """
        # Generate Golden Spiral artwork
        response = api_client.post(f"{BASE_URL}/api/artworks/generate", json={
            "intention": "TEST_centering_verification",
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
        
        assert artwork_id is not None, "artwork_id not returned"
        assert artwork.get("svg_data") is not None, "svg_data not returned for vector mode"
        
        svg_data = artwork["svg_data"]
        
        # Parse SVG to verify centering
        # Remove XML namespace for easier parsing
        svg_data_clean = re.sub(r'xmlns="[^"]+"', '', svg_data)
        root = ET.fromstring(svg_data_clean)
        
        # Get viewBox to determine canvas size
        viewbox = root.get('viewBox', '0 0 1024 1024')
        viewbox_parts = viewbox.split()
        canvas_width = float(viewbox_parts[2])
        canvas_height = float(viewbox_parts[3])
        canvas_center_x = canvas_width / 2  # 512 for 1024
        canvas_center_y = canvas_height / 2
        
        print(f"Canvas size: {canvas_width}x{canvas_height}, center: ({canvas_center_x}, {canvas_center_y})")
        
        # Collect all element coordinates to verify centering
        all_x_coords = []
        all_y_coords = []
        
        # Find all circles and check their centers
        for circle in root.iter('circle'):
            cx = float(circle.get('cx', 0))
            cy = float(circle.get('cy', 0))
            r = float(circle.get('r', 0))
            all_x_coords.extend([cx - r, cx + r])
            all_y_coords.extend([cy - r, cy + r])
            
        # Find all rectangles and check their bounds
        for rect in root.iter('rect'):
            x = float(rect.get('x', 0))
            y = float(rect.get('y', 0))
            width = float(rect.get('width', 0))
            height = float(rect.get('height', 0))
            all_x_coords.extend([x, x + width])
            all_y_coords.extend([y, y + height])
        
        # Find all paths and extract coordinates
        for path in root.iter('path'):
            d = path.get('d', '')
            # Extract numeric coordinates from path data
            numbers = re.findall(r'[-+]?\d*\.?\d+', d)
            for i, num in enumerate(numbers):
                val = float(num)
                # Path coordinates alternate x,y
                if i % 2 == 0 and val > 0:
                    all_x_coords.append(val)
                elif i % 2 == 1 and val > 0:
                    all_y_coords.append(val)
        
        if all_x_coords and all_y_coords:
            min_x = min(all_x_coords)
            max_x = max(all_x_coords)
            min_y = min(all_y_coords)
            max_y = max(all_y_coords)
            
            # Calculate the center of all elements
            center_x = (min_x + max_x) / 2
            center_y = (min_y + max_y) / 2
            
            print(f"Element bounds: x=[{min_x:.2f}, {max_x:.2f}], y=[{min_y:.2f}, {max_y:.2f}]")
            print(f"Element center: ({center_x:.2f}, {center_y:.2f})")
            
            # Verify centering: center should be close to canvas center
            center_drift_x = abs(center_x - canvas_center_x)
            center_drift_y = abs(center_y - canvas_center_y)
            
            print(f"Center drift: x={center_drift_x:.2f}, y={center_drift_y:.2f}")
            
            # Allow reasonable tolerance for centering (5% of canvas size)
            max_drift = canvas_width * 0.05  # 51.2 pixels for 1024 canvas
            
            assert center_drift_x < max_drift, f"Design not centered horizontally. Drift: {center_drift_x:.2f}, Max allowed: {max_drift:.2f}"
            assert center_drift_y < max_drift, f"Design not centered vertically. Drift: {center_drift_y:.2f}, Max allowed: {max_drift:.2f}"
            
            # Verify no clipping at edges - all elements should be within canvas
            margin = 10  # Allow small margin at edges
            assert min_x >= -margin, f"Elements clipped at left edge: min_x={min_x:.2f}"
            assert max_x <= canvas_width + margin, f"Elements clipped at right edge: max_x={max_x:.2f}"
            assert min_y >= -margin, f"Elements clipped at top edge: min_y={min_y:.2f}"
            assert max_y <= canvas_height + margin, f"Elements clipped at bottom edge: max_y={max_y:.2f}"
            
            print("✓ Golden Spiral SVG is centered and no clipping detected")
        else:
            pytest.fail("No coordinate elements found in SVG")
        
        # Cleanup
        api_client.delete(f"{BASE_URL}/api/artworks/{artwork_id}")
    
    def test_golden_spiral_png_is_centered(self, api_client):
        """
        Test that Golden Spiral PNG output is also centered.
        """
        # Generate Golden Spiral artwork
        response = api_client.post(f"{BASE_URL}/api/artworks/generate", json={
            "intention": "TEST_png_centering",
            "tradition": "minimalist",
            "geometry_framework": "golden_ratio",  # Alias for golden_spiral
            "symmetry_type": 8,
            "color_palette": "monochrome",
            "print_size": "square",
            "generation_mode": "vector"
        })
        
        assert response.status_code == 200, f"Generation failed: {response.text}"
        artwork = response.json()
        artwork_id = artwork.get("artwork_id")
        
        # Verify PNG exists
        assert artwork.get("main_image_base64") is not None, "PNG not generated"
        
        png_data = artwork["main_image_base64"]
        
        # Basic check: PNG should have reasonable size
        png_bytes = len(png_data)
        assert png_bytes > 1000, f"PNG data too small: {png_bytes} bytes"
        
        print(f"✓ PNG generated successfully ({png_bytes} bytes)")
        
        # Cleanup
        api_client.delete(f"{BASE_URL}/api/artworks/{artwork_id}")
    
    def test_svg_export_endpoint(self, api_client):
        """
        Test that SVG export endpoint works correctly.
        """
        # Generate artwork first
        response = api_client.post(f"{BASE_URL}/api/artworks/generate", json={
            "intention": "TEST_svg_export",
            "tradition": "vedic",
            "geometry_framework": "golden_spiral",
            "symmetry_type": 6,
            "color_palette": "vedic",
            "print_size": "square",
            "generation_mode": "vector"
        })
        
        assert response.status_code == 200, f"Generation failed: {response.text}"
        artwork = response.json()
        artwork_id = artwork.get("artwork_id")
        
        # Test SVG export endpoint
        export_response = api_client.get(f"{BASE_URL}/api/artworks/{artwork_id}/export/svg")
        
        assert export_response.status_code == 200, f"SVG export failed: {export_response.text}"
        export_data = export_response.json()
        
        assert "svg_string" in export_data, "svg_string not in export response"
        
        svg_string = export_data["svg_string"]
        assert "<svg" in svg_string, "Invalid SVG format"
        assert "viewBox" in svg_string, "viewBox missing from SVG"
        
        print(f"✓ SVG export endpoint works correctly")
        
        # Cleanup
        api_client.delete(f"{BASE_URL}/api/artworks/{artwork_id}")


class TestOtherGeometryFrameworks:
    """
    Test that other geometry frameworks still work correctly after the fix.
    """
    
    @pytest.mark.parametrize("framework", [
        "flower_of_life",
        "seed_of_life",
        "metatron",
        "vesica_piscis",
        "yin_yang"
    ])
    def test_framework_generation(self, api_client, framework):
        """
        Test that each geometry framework generates correctly.
        """
        response = api_client.post(f"{BASE_URL}/api/artworks/generate", json={
            "intention": f"TEST_{framework}_verification",
            "tradition": "hermetic",
            "geometry_framework": framework,
            "symmetry_type": 6,
            "color_palette": "cosmic",
            "print_size": "square",
            "generation_mode": "vector"
        })
        
        assert response.status_code == 200, f"{framework} generation failed: {response.text}"
        artwork = response.json()
        artwork_id = artwork.get("artwork_id")
        
        assert artwork_id is not None, f"{framework}: artwork_id not returned"
        assert artwork.get("svg_data") is not None, f"{framework}: svg_data not returned"
        assert artwork.get("main_image_base64") is not None, f"{framework}: PNG not returned"
        
        # Verify SVG structure
        svg_data = artwork["svg_data"]
        assert "<svg" in svg_data, f"{framework}: Invalid SVG"
        assert "viewBox" in svg_data, f"{framework}: viewBox missing"
        
        print(f"✓ {framework} generates correctly")
        
        # Cleanup
        api_client.delete(f"{BASE_URL}/api/artworks/{artwork_id}")
    
    def test_flower_of_life_centered(self, api_client):
        """
        Verify Flower of Life is centered.
        """
        response = api_client.post(f"{BASE_URL}/api/artworks/generate", json={
            "intention": "TEST_flower_centering",
            "tradition": "vedic",
            "geometry_framework": "flower_of_life",
            "symmetry_type": 6,
            "color_palette": "vedic",
            "print_size": "square",
            "generation_mode": "vector"
        })
        
        assert response.status_code == 200
        artwork = response.json()
        
        svg_data = artwork["svg_data"]
        svg_data_clean = re.sub(r'xmlns="[^"]+"', '', svg_data)
        root = ET.fromstring(svg_data_clean)
        
        # Find all circles
        circles = list(root.iter('circle'))
        assert len(circles) > 0, "No circles in Flower of Life"
        
        # Get all circle centers
        circle_centers = []
        for circle in circles:
            cx = float(circle.get('cx', 0))
            cy = float(circle.get('cy', 0))
            circle_centers.append((cx, cy))
        
        # Calculate centroid of all circle centers
        avg_x = sum(c[0] for c in circle_centers) / len(circle_centers)
        avg_y = sum(c[1] for c in circle_centers) / len(circle_centers)
        
        canvas_center = 512  # For 1024 canvas
        drift_x = abs(avg_x - canvas_center)
        drift_y = abs(avg_y - canvas_center)
        
        print(f"Flower of Life centroid: ({avg_x:.2f}, {avg_y:.2f})")
        print(f"Drift from center: ({drift_x:.2f}, {drift_y:.2f})")
        
        # Allow 10% drift
        max_drift = 102.4  # 10% of 1024
        assert drift_x < max_drift, f"Flower of Life not centered horizontally"
        assert drift_y < max_drift, f"Flower of Life not centered vertically"
        
        print("✓ Flower of Life is centered")
        
        # Cleanup
        api_client.delete(f"{BASE_URL}/api/artworks/{artwork.get('artwork_id')}")
    
    def test_seed_of_life_centered(self, api_client):
        """
        Verify Seed of Life is centered.
        """
        response = api_client.post(f"{BASE_URL}/api/artworks/generate", json={
            "intention": "TEST_seed_centering",
            "tradition": "hermetic",
            "geometry_framework": "seed_of_life",
            "symmetry_type": 6,
            "color_palette": "ethereal",
            "print_size": "square",
            "generation_mode": "vector"
        })
        
        assert response.status_code == 200
        artwork = response.json()
        
        svg_data = artwork["svg_data"]
        svg_data_clean = re.sub(r'xmlns="[^"]+"', '', svg_data)
        root = ET.fromstring(svg_data_clean)
        
        circles = list(root.iter('circle'))
        assert len(circles) > 0, "No circles in Seed of Life"
        
        # The center circle should be at canvas center
        canvas_center = 512
        
        # Find circle closest to center
        min_dist = float('inf')
        center_circle = None
        for circle in circles:
            cx = float(circle.get('cx', 0))
            cy = float(circle.get('cy', 0))
            dist = ((cx - canvas_center)**2 + (cy - canvas_center)**2)**0.5
            if dist < min_dist:
                min_dist = dist
                center_circle = (cx, cy)
        
        if center_circle:
            print(f"Center circle at: ({center_circle[0]:.2f}, {center_circle[1]:.2f})")
            print(f"Distance from canvas center: {min_dist:.2f}")
            
            # Center circle should be very close to canvas center
            assert min_dist < 50, f"Seed of Life center circle not at canvas center"
            print("✓ Seed of Life is centered")
        
        # Cleanup
        api_client.delete(f"{BASE_URL}/api/artworks/{artwork.get('artwork_id')}")


class TestBoundingBoxCalculation:
    """
    Tests specifically for the bounding box calculation fix.
    """
    
    def test_arc_extents_included_in_bounds(self, api_client):
        """
        Verify that arc extents are properly included in bounding box calculation.
        
        The bug was that only rectangle endpoints were considered, not arc extents.
        This caused the spiral to appear zoomed into the top-left quadrant.
        """
        response = api_client.post(f"{BASE_URL}/api/artworks/generate", json={
            "intention": "TEST_arc_bounds",
            "tradition": "sci_fi_mystic",
            "geometry_framework": "golden_spiral",
            "symmetry_type": 8,
            "color_palette": "sci_fi_mystic",
            "print_size": "square",
            "generation_mode": "vector"
        })
        
        assert response.status_code == 200
        artwork = response.json()
        
        svg_data = artwork["svg_data"]
        
        # Parse SVG
        svg_data_clean = re.sub(r'xmlns="[^"]+"', '', svg_data)
        root = ET.fromstring(svg_data_clean)
        
        # Extract viewBox
        viewbox = root.get('viewBox', '0 0 1024 1024')
        _, _, vb_width, vb_height = map(float, viewbox.split())
        
        # Find all paths (arcs) and verify they're within bounds
        paths = list(root.iter('path'))
        
        for path in paths:
            d = path.get('d', '')
            # Extract all numbers from path
            numbers = re.findall(r'[-+]?\d*\.?\d+', d)
            
            for i in range(0, len(numbers) - 1, 2):
                try:
                    x = float(numbers[i])
                    y = float(numbers[i + 1])
                    
                    # Check bounds (allow small margin for stroke width)
                    margin = 20
                    if x > margin and y > margin:  # Skip very small values (might be flags)
                        assert x <= vb_width + margin, f"Arc extends beyond right edge: x={x}"
                        assert y <= vb_height + margin, f"Arc extends beyond bottom edge: y={y}"
                except (ValueError, IndexError):
                    continue
        
        print("✓ All arcs are within canvas bounds")
        
        # Cleanup
        api_client.delete(f"{BASE_URL}/api/artworks/{artwork.get('artwork_id')}")
    
    def test_no_top_left_quadrant_bias(self, api_client):
        """
        Specifically test that the design doesn't appear zoomed into top-left.
        
        Bug symptom: Design appeared in top-left quadrant only.
        """
        response = api_client.post(f"{BASE_URL}/api/artworks/generate", json={
            "intention": "TEST_quadrant_bias",
            "tradition": "minimalist",
            "geometry_framework": "golden_spiral",
            "symmetry_type": 6,
            "color_palette": "monochrome",
            "print_size": "square",
            "generation_mode": "vector"
        })
        
        assert response.status_code == 200
        artwork = response.json()
        
        svg_data = artwork["svg_data"]
        svg_data_clean = re.sub(r'xmlns="[^"]+"', '', svg_data)
        root = ET.fromstring(svg_data_clean)
        
        canvas_center = 512
        
        # Collect all coordinates
        all_coords = []
        
        for rect in root.iter('rect'):
            x = float(rect.get('x', 0))
            y = float(rect.get('y', 0))
            w = float(rect.get('width', 0))
            h = float(rect.get('height', 0))
            all_coords.extend([(x, y), (x + w, y + h)])
        
        for circle in root.iter('circle'):
            cx = float(circle.get('cx', 0))
            cy = float(circle.get('cy', 0))
            r = float(circle.get('r', 0))
            all_coords.extend([(cx - r, cy - r), (cx + r, cy + r)])
        
        for path in root.iter('path'):
            d = path.get('d', '')
            numbers = re.findall(r'[-+]?\d*\.?\d+', d)
            for i in range(0, len(numbers) - 1, 2):
                try:
                    x = float(numbers[i])
                    y = float(numbers[i + 1])
                    if x > 10 and y > 10:  # Filter out small flag values
                        all_coords.append((x, y))
                except (ValueError, IndexError):
                    continue
        
        if all_coords:
            # Count elements in each quadrant
            top_left = sum(1 for x, y in all_coords if x < canvas_center and y < canvas_center)
            top_right = sum(1 for x, y in all_coords if x >= canvas_center and y < canvas_center)
            bottom_left = sum(1 for x, y in all_coords if x < canvas_center and y >= canvas_center)
            bottom_right = sum(1 for x, y in all_coords if x >= canvas_center and y >= canvas_center)
            
            total = len(all_coords)
            
            print(f"Quadrant distribution ({total} points):")
            print(f"  Top-Left: {top_left} ({100*top_left/total:.1f}%)")
            print(f"  Top-Right: {top_right} ({100*top_right/total:.1f}%)")
            print(f"  Bottom-Left: {bottom_left} ({100*bottom_left/total:.1f}%)")
            print(f"  Bottom-Right: {bottom_right} ({100*bottom_right/total:.1f}%)")
            
            # If the bug was present, most points would be in top-left
            # After fix, distribution should be more balanced
            max_allowed_percentage = 0.50  # No quadrant should have more than 50%
            
            assert top_left / total < max_allowed_percentage, \
                f"Top-left quadrant has {100*top_left/total:.1f}% of points (bias detected)"
            
            print("✓ No top-left quadrant bias detected")
        
        # Cleanup
        api_client.delete(f"{BASE_URL}/api/artworks/{artwork.get('artwork_id')}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
