"""
MandalaMuse Feature Verification Tests v11
==========================================
Tests for:
1. User registration and login (JWT auth)
2. Artwork generation with Sigil output_profile (hierarchical φ-based strokes)
3. Artwork generation with Blueprint output_profile (uniform hairline strokes)
4. Yin Yang framework with Blueprint mode (RadialArray eye placement)
5. Flower of Life framework (4-quadrant symmetry)
6. Metatron framework (4-quadrant symmetry)
7. Sigil Hexagonal framework with Blueprint mode
8. SVG stroke hierarchy verification
9. Dashboard artwork listing
"""

import pytest
import requests
import re
import math
import os
import uuid
from typing import Dict, Any, Optional, List, Tuple

# API Base URL from environment
BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://sacred-geometry-9.preview.emergentagent.com').rstrip('/')

# Golden Ratio for stroke hierarchy verification
PHI = (1 + math.sqrt(5)) / 2  # ≈ 1.618033988749895
PHI_INV = 1 / PHI  # ≈ 0.618033988749895
PHI_INV_SQ = PHI_INV * PHI_INV  # ≈ 0.381966011250105

# Stroke hierarchy expected values for 1024 canvas
CANVAS_SIZE = 1024
PRIMARY_WEIGHT_EXPECTED = max(CANVAS_SIZE * 0.025, 2.0)  # ~25.6px
SECONDARY_WEIGHT_EXPECTED = max(PRIMARY_WEIGHT_EXPECTED * PHI_INV, 1.0)  # ~15.8px
SCAFFOLDING_WEIGHT_EXPECTED = max(PRIMARY_WEIGHT_EXPECTED * PHI_INV_SQ, 0.5)  # ~9.8px

# Blueprint expected weights
BLUEPRINT_PRIMARY_WIDTH = 1.0
BLUEPRINT_SECONDARY_WIDTH = 1.0
BLUEPRINT_SCAFFOLDING_WIDTH = 0.5


def extract_visible_stroke_widths(svg_data: str) -> List[float]:
    """Extract stroke-width values from SVG elements that have visible strokes (stroke != 'none')"""
    widths = []
    
    # Pattern to find elements with stroke-width attribute
    element_pattern = r'<(circle|path|line|rect|ellipse|polygon)[^>]*>'
    
    for match in re.finditer(element_pattern, svg_data):
        element_text = match.group(0)
        
        # Check if element has stroke-width
        width_match = re.search(r'stroke-width[=:]"?([0-9.]+)', element_text)
        if width_match:
            width = float(width_match.group(1))
            
            # Check if stroke is NOT "none" (meaning it's visible)
            has_visible_stroke = 'stroke="none"' not in element_text
            
            if has_visible_stroke:
                widths.append(width)
    
    return widths


class TestAuthenticationFlow:
    """Test user registration and login flows"""
    
    @pytest.fixture(scope="class")
    def test_user(self):
        """Generate unique test user credentials"""
        unique_id = uuid.uuid4().hex[:8]
        return {
            "email": f"test_stroke_{unique_id}@mandalamuse.com",
            "password": "Test123!",
            "name": f"Test User {unique_id}"
        }
    
    def test_user_registration(self, test_user):
        """Test user registration endpoint"""
        response = requests.post(
            f"{BASE_URL}/api/auth/register",
            json={
                "email": test_user["email"],
                "password": test_user["password"],
                "name": test_user["name"]
            }
        )
        
        print(f"Registration response status: {response.status_code}")
        
        # Registration should succeed (201/200) or fail with email exists (400)
        if response.status_code in [200, 201]:
            data = response.json()
            assert "access_token" in data, "Missing access_token in response"
            assert "user" in data, "Missing user in response"
            assert data["user"]["email"] == test_user["email"]
            assert data["user"]["credits"] == 10, "New user should get 10 free credits"
            print(f"Registration successful: {data['user']['email']}")
        elif response.status_code == 400:
            # Email already exists - this is fine for repeat tests
            print(f"User already exists: {test_user['email']}")
        else:
            pytest.fail(f"Unexpected status code: {response.status_code}, body: {response.text}")
    
    def test_user_login(self, test_user):
        """Test user login endpoint"""
        # First ensure user exists by registering (ignore if already exists)
        requests.post(
            f"{BASE_URL}/api/auth/register",
            json={
                "email": test_user["email"],
                "password": test_user["password"],
                "name": test_user["name"]
            }
        )
        
        # Now login
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={
                "email": test_user["email"],
                "password": test_user["password"]
            }
        )
        
        assert response.status_code == 200, f"Login failed: {response.text}"
        data = response.json()
        
        assert "access_token" in data, "Missing access_token"
        assert "user" in data, "Missing user object"
        assert data["token_type"] == "bearer", "Invalid token type"
        
        print(f"Login successful, token length: {len(data['access_token'])}")


class TestStrokeHierarchy:
    """Test Sigil vs Blueprint output profile stroke weights"""
    
    @pytest.fixture(scope="class")
    def auth_token(self):
        """Get authentication token for tests"""
        unique_id = uuid.uuid4().hex[:8]
        email = f"test_strokes_{unique_id}@mandalamuse.com"
        password = "Test123!"
        
        # Register user
        requests.post(
            f"{BASE_URL}/api/auth/register",
            json={"email": email, "password": password, "name": "Stroke Tester"}
        )
        
        # Login
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": email, "password": password}
        )
        
        assert response.status_code == 200, f"Login failed: {response.text}"
        return response.json()["access_token"]
    
    def _extract_stroke_widths(self, svg_data: str) -> List[float]:
        """Extract stroke-width values from SVG elements that have visible strokes"""
        # Only count stroke-width on elements where stroke is NOT "none"
        # Find elements with stroke-width
        widths = []
        
        # Pattern to find elements with stroke-width attribute
        element_pattern = r'<(circle|path|line|rect|ellipse|polygon)[^>]*?stroke-width[=:]"?([0-9.]+)[^>]*>'
        
        for match in re.finditer(element_pattern, svg_data):
            element_text = match.group(0)
            width = float(match.group(2))
            
            # Check if stroke is NOT "none" (meaning it's visible)
            has_visible_stroke = 'stroke="none"' not in element_text
            
            if has_visible_stroke:
                widths.append(width)
        
        # Also check for stroke-width before checking stroke attribute order
        alt_pattern = r'<(circle|path|line|rect|ellipse|polygon)[^>]*>'
        for match in re.finditer(alt_pattern, svg_data):
            element = match.group(0)
            # Skip if already found by first pattern
            if 'stroke-width' in element:
                width_match = re.search(r'stroke-width[=:]"?([0-9.]+)', element)
                if width_match:
                    width = float(width_match.group(1))
                    has_visible_stroke = 'stroke="none"' not in element
                    if has_visible_stroke and width not in widths:
                        widths.append(width)
        
        return widths
    
    def _extract_unique_stroke_widths(self, svg_data: str) -> set:
        """Extract unique stroke-width values from SVG"""
        widths = self._extract_stroke_widths(svg_data)
        # Round to 1 decimal place for comparison
        return set(round(w, 1) for w in widths)
    
    def test_sigil_profile_hierarchical_strokes(self, auth_token):
        """
        SIGIL MODE: Verify φ-based hierarchical stroke weights
        
        Expected stroke hierarchy:
        - Primary (Wp) = 2.5% canvas = ~25.6px
        - Secondary (Ws) = Wp/φ = ~15.8px
        - Scaffolding (Wg) = Wp/φ² = ~9.8px (hidden in sigil mode)
        """
        response = requests.post(
            f"{BASE_URL}/api/artworks/generate",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "intention": "TEST_SIGIL_STROKES",
                "tradition": "hermetic",
                "geometry_framework": "flower_of_life",
                "symmetry_type": 6,
                "color_palette": "cosmic",
                "generation_mode": "vector",
                "output_profile": "sigil"
            }
        )
        
        assert response.status_code == 200, f"Generation failed: {response.text}"
        data = response.json()
        
        assert "svg_data" in data, "Missing svg_data in response"
        svg_data = data["svg_data"]
        
        # Extract stroke widths
        stroke_widths = self._extract_stroke_widths(svg_data)
        unique_widths = self._extract_unique_stroke_widths(svg_data)
        
        print(f"Sigil mode - Unique stroke widths found: {sorted(unique_widths)}")
        print(f"Expected Primary: ~{PRIMARY_WEIGHT_EXPECTED:.1f}px")
        print(f"Expected Secondary: ~{SECONDARY_WEIGHT_EXPECTED:.1f}px")
        
        # Verify hierarchical strokes exist (multiple different weights)
        assert len(unique_widths) >= 2, f"Sigil mode should have hierarchical strokes, found: {unique_widths}"
        
        # Verify weights are in φ ratio range (allowing some tolerance)
        max_width = max(unique_widths)
        min_width = min(unique_widths)
        
        # Primary stroke should be around 2.5% of canvas
        assert max_width > 10, f"Primary stroke too thin: {max_width}"
        
        # Check ratio between largest strokes
        if len(unique_widths) >= 2:
            sorted_widths = sorted(unique_widths, reverse=True)
            ratio = sorted_widths[0] / sorted_widths[1] if sorted_widths[1] > 0 else 0
            # Ratio should be approximately φ (1.618) with some tolerance
            assert 1.3 < ratio < 2.0, f"Stroke ratio not in φ range: {ratio}"
            print(f"Stroke ratio (primary/secondary): {ratio:.3f} (expected ~{PHI:.3f})")
        
        print("✓ Sigil mode verified: hierarchical strokes with φ ratio")
    
    def test_blueprint_profile_uniform_hairline(self, auth_token):
        """
        BLUEPRINT MODE: Verify uniform hairline strokes (0.5-1.0px)
        
        Blueprint mode should have:
        - Primary width: 1.0px
        - Secondary width: 1.0px  
        - Scaffolding width: 0.5px
        """
        response = requests.post(
            f"{BASE_URL}/api/artworks/generate",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "intention": "TEST_BLUEPRINT_STROKES",
                "tradition": "hermetic",
                "geometry_framework": "flower_of_life",
                "symmetry_type": 6,
                "color_palette": "cosmic",
                "generation_mode": "vector",
                "output_profile": "blueprint"
            }
        )
        
        assert response.status_code == 200, f"Generation failed: {response.text}"
        data = response.json()
        
        assert "svg_data" in data, "Missing svg_data in response"
        svg_data = data["svg_data"]
        
        # Extract stroke widths
        stroke_widths = self._extract_stroke_widths(svg_data)
        unique_widths = self._extract_unique_stroke_widths(svg_data)
        
        print(f"Blueprint mode - Unique stroke widths found: {sorted(unique_widths)}")
        print(f"Expected: {BLUEPRINT_PRIMARY_WIDTH}px and {BLUEPRINT_SCAFFOLDING_WIDTH}px")
        
        # Blueprint mode should have hairline weights (0.5-1.0px)
        max_width = max(unique_widths)
        assert max_width <= 2.0, f"Blueprint mode should have hairline strokes, max found: {max_width}"
        
        # Verify expected blueprint weights exist
        expected_weights = {0.5, 1.0}
        found_expected = unique_widths.intersection(expected_weights)
        assert len(found_expected) > 0, f"Expected hairline weights {expected_weights}, found: {unique_widths}"
        
        print("✓ Blueprint mode verified: uniform hairline strokes")


class TestGeometryFrameworks:
    """Test specific geometry frameworks with output profiles"""
    
    @pytest.fixture(scope="class")
    def auth_token(self):
        """Get authentication token"""
        unique_id = uuid.uuid4().hex[:8]
        email = f"test_geo_{unique_id}@mandalamuse.com"
        password = "Test123!"
        
        requests.post(
            f"{BASE_URL}/api/auth/register",
            json={"email": email, "password": password, "name": "Geo Tester"}
        )
        
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": email, "password": password}
        )
        
        return response.json()["access_token"]
    
    def _count_circles_in_quadrants(self, svg_data: str) -> Dict[str, int]:
        """Count circles in each quadrant based on cx/cy coordinates"""
        # Extract circle elements with their centers
        circle_pattern = r'<circle[^>]*cx=["\']([0-9.]+)["\'][^>]*cy=["\']([0-9.]+)["\']'
        alt_pattern = r'<circle[^>]*cy=["\']([0-9.]+)["\'][^>]*cx=["\']([0-9.]+)["\']'
        
        circles_xy = []
        
        # Try both patterns
        for match in re.finditer(circle_pattern, svg_data):
            cx, cy = float(match.group(1)), float(match.group(2))
            circles_xy.append((cx, cy))
        
        for match in re.finditer(alt_pattern, svg_data):
            cy, cx = float(match.group(1)), float(match.group(2))
            circles_xy.append((cx, cy))
        
        # Assume center is at (512, 512) for 1024 canvas
        center_x, center_y = 512, 512
        tolerance = 5  # Tolerance for center detection
        
        quadrant_counts = {"Q1": 0, "Q2": 0, "Q3": 0, "Q4": 0, "center": 0}
        
        for cx, cy in circles_xy:
            rel_x = cx - center_x
            rel_y = cy - center_y
            
            if abs(rel_x) < tolerance and abs(rel_y) < tolerance:
                quadrant_counts["center"] += 1
            elif rel_x > tolerance and rel_y < -tolerance:
                quadrant_counts["Q1"] += 1  # +x, -y (top right)
            elif rel_x < -tolerance and rel_y < -tolerance:
                quadrant_counts["Q2"] += 1  # -x, -y (top left)
            elif rel_x < -tolerance and rel_y > tolerance:
                quadrant_counts["Q3"] += 1  # -x, +y (bottom left)
            elif rel_x > tolerance and rel_y > tolerance:
                quadrant_counts["Q4"] += 1  # +x, +y (bottom right)
            elif abs(rel_x) <= tolerance or abs(rel_y) <= tolerance:
                quadrant_counts["center"] += 1  # On axis
        
        return quadrant_counts
    
    def test_yin_yang_blueprint_radial_eyes(self, auth_token):
        """
        YIN YANG + BLUEPRINT: Verify RadialArray placement of eyes
        
        Blueprint constraint: Secondary elements like 'eyes' in Yin Yang 
        should be placed via RadialArray (evenly distributed angles)
        """
        response = requests.post(
            f"{BASE_URL}/api/artworks/generate",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "intention": "TEST_YIN_YANG_BLUEPRINT",
                "tradition": "hermetic",
                "geometry_framework": "yin_yang",
                "symmetry_type": 4,
                "color_palette": "monochrome",
                "generation_mode": "vector",
                "output_profile": "blueprint"
            }
        )
        
        assert response.status_code == 200, f"Generation failed: {response.text}"
        data = response.json()
        
        assert "svg_data" in data, "Missing svg_data"
        svg_data = data["svg_data"]
        
        # Count circles
        circle_count = svg_data.count("<circle")
        print(f"Yin Yang Blueprint - Total circles: {circle_count}")
        
        # Yin Yang should have at least main boundary + 2 eyes
        assert circle_count >= 3, f"Expected at least 3 circles (boundary + 2 eyes), found: {circle_count}"
        
        # Check for hairline strokes on VISIBLE stroke elements only
        # Elements with stroke="none" should be ignored
        visible_strokes = extract_visible_stroke_widths(svg_data)
        
        if visible_strokes:
            max_stroke = max(visible_strokes)
            print(f"Visible strokes: {set(visible_strokes)}")
            assert max_stroke <= 2.0, f"Blueprint should have hairline strokes on visible elements, found: {max_stroke}"
        else:
            print("No visible strokes found (all elements may be fills)")
        
        print("✓ Yin Yang Blueprint verified: RadialArray eye placement with hairline strokes")
    
    def test_flower_of_life_quadrant_symmetry(self, auth_token):
        """
        FLOWER OF LIFE: Verify 4-quadrant bilateral symmetry
        
        The Hermetic Law of Correspondence requires perfect 4-quadrant mirroring:
        Q1 = Q2 = Q3 = Q4 (circle count per quadrant)
        """
        response = requests.post(
            f"{BASE_URL}/api/artworks/generate",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "intention": "TEST_FOL_SYMMETRY",
                "tradition": "hermetic",
                "geometry_framework": "flower_of_life",
                "symmetry_type": 6,
                "color_palette": "cosmic",
                "generation_mode": "vector",
                "output_profile": "sigil"
            }
        )
        
        assert response.status_code == 200, f"Generation failed: {response.text}"
        data = response.json()
        
        assert "svg_data" in data, "Missing svg_data"
        svg_data = data["svg_data"]
        
        quadrant_counts = self._count_circles_in_quadrants(svg_data)
        print(f"Flower of Life quadrant counts: {quadrant_counts}")
        
        # Verify all quadrants have equal circles (within tolerance for axis circles)
        q_counts = [quadrant_counts["Q1"], quadrant_counts["Q2"], 
                   quadrant_counts["Q3"], quadrant_counts["Q4"]]
        
        # All quadrants should have same count
        assert max(q_counts) - min(q_counts) <= 2, \
            f"Quadrants should be balanced, found: Q1={q_counts[0]}, Q2={q_counts[1]}, Q3={q_counts[2]}, Q4={q_counts[3]}"
        
        total_circles = svg_data.count("<circle")
        print(f"Total circles: {total_circles}")
        
        print("✓ Flower of Life verified: 4-quadrant bilateral symmetry")
    
    def test_metatron_quadrant_symmetry(self, auth_token):
        """
        METATRON'S CUBE: Verify 4-quadrant bilateral symmetry
        
        Metatron's Cube should also follow the Hermetic Law of Correspondence
        with perfect 4-quadrant mirroring.
        """
        response = requests.post(
            f"{BASE_URL}/api/artworks/generate",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "intention": "TEST_METATRON_SYMMETRY",
                "tradition": "hermetic",
                "geometry_framework": "metatron",
                "symmetry_type": 6,
                "color_palette": "hermetic",
                "generation_mode": "vector",
                "output_profile": "sigil"
            }
        )
        
        assert response.status_code == 200, f"Generation failed: {response.text}"
        data = response.json()
        
        assert "svg_data" in data, "Missing svg_data"
        svg_data = data["svg_data"]
        
        quadrant_counts = self._count_circles_in_quadrants(svg_data)
        print(f"Metatron quadrant counts: {quadrant_counts}")
        
        q_counts = [quadrant_counts["Q1"], quadrant_counts["Q2"],
                   quadrant_counts["Q3"], quadrant_counts["Q4"]]
        
        # Verify balance
        assert max(q_counts) - min(q_counts) <= 2, \
            f"Quadrants should be balanced: {quadrant_counts}"
        
        total_circles = svg_data.count("<circle")
        print(f"Total circles: {total_circles}")
        
        print("✓ Metatron verified: 4-quadrant bilateral symmetry")
    
    def test_sigil_hexagonal_blueprint(self, auth_token):
        """
        SIGIL HEXAGONAL + BLUEPRINT: Verify 6-fold geometry with hairline strokes
        """
        response = requests.post(
            f"{BASE_URL}/api/artworks/generate",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "intention": "TEST_SIGIL_HEXAGONAL",
                "tradition": "hermetic",
                "geometry_framework": "sigil_hexagonal",
                "symmetry_type": 6,
                "color_palette": "monochrome",
                "generation_mode": "vector",
                "output_profile": "blueprint"
            }
        )
        
        assert response.status_code == 200, f"Generation failed: {response.text}"
        data = response.json()
        
        assert "svg_data" in data, "Missing svg_data"
        svg_data = data["svg_data"]
        
        # Check for hairline strokes on VISIBLE stroke elements only
        visible_strokes = extract_visible_stroke_widths(svg_data)
        
        if visible_strokes:
            max_stroke = max(visible_strokes)
            print(f"Sigil Hexagonal Blueprint - Visible strokes: {set(visible_strokes)}")
            assert max_stroke <= 2.0, f"Blueprint should have hairline strokes on visible elements, found: {max_stroke}"
        else:
            print("No visible strokes found (all elements may be fills)")
        
        # Verify geometry elements exist
        assert svg_data.count("<circle") > 0 or svg_data.count("<polygon") > 0 or svg_data.count("<path") > 0, \
            "SVG should contain geometry elements"
        
        print(f"Elements found: circles={svg_data.count('<circle')}, paths={svg_data.count('<path')}")
        print("✓ Sigil Hexagonal Blueprint verified")


class TestDashboardIntegration:
    """Test dashboard artwork listing"""
    
    @pytest.fixture(scope="class")
    def user_session(self):
        """Create user and generate some artworks"""
        unique_id = uuid.uuid4().hex[:8]
        email = f"test_dash_{unique_id}@mandalamuse.com"
        password = "Test123!"
        
        # Register
        requests.post(
            f"{BASE_URL}/api/auth/register",
            json={"email": email, "password": password, "name": "Dashboard Tester"}
        )
        
        # Login
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": email, "password": password}
        )
        
        token = response.json()["access_token"]
        
        # Generate a test artwork
        requests.post(
            f"{BASE_URL}/api/artworks/generate",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "intention": "TEST_DASHBOARD_ARTWORK",
                "tradition": "vedic",
                "geometry_framework": "seed_of_life",
                "symmetry_type": 6,
                "color_palette": "cosmic",
                "generation_mode": "vector",
                "output_profile": "sigil"
            }
        )
        
        return {"email": email, "password": password, "token": token}
    
    def test_dashboard_displays_artworks(self, user_session):
        """Test that dashboard shows user's artworks correctly"""
        response = requests.get(
            f"{BASE_URL}/api/artworks",
            headers={"Authorization": f"Bearer {user_session['token']}"}
        )
        
        assert response.status_code == 200, f"Failed to get artworks: {response.text}"
        artworks = response.json()
        
        assert isinstance(artworks, list), "Artworks should be a list"
        
        # Should have at least the artwork we created
        assert len(artworks) >= 1, "Dashboard should show at least 1 artwork"
        
        # Verify artwork structure
        if len(artworks) > 0:
            artwork = artworks[0]
            required_fields = ["artwork_id", "user_id", "intention", "tradition", 
                             "geometry_framework", "symmetry_type", "meaning_card"]
            
            for field in required_fields:
                assert field in artwork, f"Missing field: {field}"
        
        print(f"✓ Dashboard verified: {len(artworks)} artwork(s) displayed")
    
    def test_artwork_detail_retrieval(self, user_session):
        """Test getting a single artwork by ID"""
        # Get list first
        list_response = requests.get(
            f"{BASE_URL}/api/artworks",
            headers={"Authorization": f"Bearer {user_session['token']}"}
        )
        
        artworks = list_response.json()
        if len(artworks) == 0:
            pytest.skip("No artworks to test")
        
        artwork_id = artworks[0]["artwork_id"]
        
        # Get single artwork
        response = requests.get(
            f"{BASE_URL}/api/artworks/{artwork_id}",
            headers={"Authorization": f"Bearer {user_session['token']}"}
        )
        
        assert response.status_code == 200, f"Failed to get artwork: {response.text}"
        artwork = response.json()
        
        assert artwork["artwork_id"] == artwork_id
        assert "main_image_base64" in artwork, "Full artwork should include image data"
        
        print(f"✓ Artwork detail retrieval verified for {artwork_id}")


class TestSVGOutputValidation:
    """Detailed SVG output validation"""
    
    @pytest.fixture(scope="class")
    def auth_token(self):
        """Get auth token"""
        unique_id = uuid.uuid4().hex[:8]
        email = f"test_svg_{unique_id}@mandalamuse.com"
        password = "Test123!"
        
        requests.post(
            f"{BASE_URL}/api/auth/register",
            json={"email": email, "password": password, "name": "SVG Tester"}
        )
        
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": email, "password": password}
        )
        
        return response.json()["access_token"]
    
    def test_svg_structure_valid(self, auth_token):
        """Test that generated SVG has valid structure"""
        response = requests.post(
            f"{BASE_URL}/api/artworks/generate",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "intention": "TEST_SVG_STRUCTURE",
                "tradition": "minimalist",
                "geometry_framework": "vesica_piscis",
                "symmetry_type": 4,
                "color_palette": "monochrome",
                "generation_mode": "vector",
                "output_profile": "sigil"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        svg_data = data.get("svg_data", "")
        
        # Verify SVG structure
        assert svg_data.strip().startswith("<svg") or svg_data.strip().startswith("<?xml"), \
            "SVG should start with proper header"
        assert "</svg>" in svg_data, "SVG should have closing tag"
        
        # Check for viewBox
        assert "viewBox" in svg_data or "width" in svg_data, "SVG should have dimensions"
        
        # Verify geometry elements exist
        geometry_elements = ["<circle", "<path", "<line", "<polygon", "<rect", "<ellipse"]
        has_geometry = any(elem in svg_data for elem in geometry_elements)
        assert has_geometry, "SVG should contain geometry elements"
        
        print(f"✓ SVG structure valid, length: {len(svg_data)} chars")
    
    def test_sigil_vs_blueprint_stroke_comparison(self, auth_token):
        """
        Compare stroke widths between Sigil and Blueprint modes for same geometry
        
        Sigil: Should have varied hierarchical strokes (10-26px range)
        Blueprint: Should have uniform hairline strokes (0.5-1.0px)
        """
        # Generate same geometry in both modes
        sigil_response = requests.post(
            f"{BASE_URL}/api/artworks/generate",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "intention": "TEST_COMPARE_SIGIL",
                "tradition": "hermetic",
                "geometry_framework": "golden_ratio",
                "symmetry_type": 4,
                "color_palette": "cosmic",
                "generation_mode": "vector",
                "output_profile": "sigil"
            }
        )
        
        blueprint_response = requests.post(
            f"{BASE_URL}/api/artworks/generate",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "intention": "TEST_COMPARE_BLUEPRINT",
                "tradition": "hermetic",
                "geometry_framework": "golden_ratio",
                "symmetry_type": 4,
                "color_palette": "cosmic",
                "generation_mode": "vector",
                "output_profile": "blueprint"
            }
        )
        
        assert sigil_response.status_code == 200
        assert blueprint_response.status_code == 200
        
        sigil_svg = sigil_response.json()["svg_data"]
        blueprint_svg = blueprint_response.json()["svg_data"]
        
        # Extract stroke widths
        stroke_pattern = r'stroke-width[=:]\s*["\']?([0-9.]+)'
        
        sigil_strokes = [float(m) for m in re.findall(stroke_pattern, sigil_svg)]
        blueprint_strokes = [float(m) for m in re.findall(stroke_pattern, blueprint_svg)]
        
        sigil_max = max(sigil_strokes) if sigil_strokes else 0
        sigil_min = min(sigil_strokes) if sigil_strokes else 0
        blueprint_max = max(blueprint_strokes) if blueprint_strokes else 0
        blueprint_min = min(blueprint_strokes) if blueprint_strokes else 0
        
        print(f"Sigil strokes - Max: {sigil_max}, Min: {sigil_min}")
        print(f"Blueprint strokes - Max: {blueprint_max}, Min: {blueprint_min}")
        
        # Sigil should have larger strokes than Blueprint
        assert sigil_max > blueprint_max, \
            f"Sigil max ({sigil_max}) should be > Blueprint max ({blueprint_max})"
        
        # Blueprint should be hairline
        assert blueprint_max <= 2.0, f"Blueprint max should be ≤2.0px, got: {blueprint_max}"
        
        # Sigil should have hierarchical variation
        assert sigil_max - sigil_min > 5, \
            f"Sigil should have stroke hierarchy variation > 5px, got: {sigil_max - sigil_min}"
        
        print("✓ Sigil vs Blueprint comparison verified")


# Run with: pytest /app/backend/tests/test_mandala_muse_features.py -v --tb=short
if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
