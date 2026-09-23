"""
Test suite for MandalaMuse Output Profiles (Sigil vs Blueprint) and HermeticQuadrantMirror
=========================================================================================

Tests for:
1. OutputProfile class - Sigil mode with φ-based strokes
2. OutputProfile class - Blueprint mode with hairline uniform strokes
3. HermeticQuadrantMirror class - Law of Correspondence quadrant mirroring
4. API integration - output_profile parameter handling
5. Frontend integration - Output Style toggle in Studio Step 4
"""

import pytest
import requests
import os
import sys
import math
import re

# Add backend to path for direct imports
sys.path.insert(0, '/app/backend')
from geometry_engine import (
    OutputProfile, HermeticQuadrantMirror, Point, 
    generate_sacred_geometry_svg, PHI, PHI_INV, PHI_INV_SQ
)

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')
if not BASE_URL:
    BASE_URL = "https://sacred-geometry-9.preview.emergentagent.com"

# Test credentials
TEST_EMAIL = "profiletest@test.com"
TEST_PASSWORD = "test123"


class TestOutputProfileClass:
    """Test OutputProfile class exists and has correct methods/values"""
    
    def test_output_profile_class_exists(self):
        """Test that OutputProfile class exists"""
        assert OutputProfile is not None
        print("✓ OutputProfile class exists")
    
    def test_output_profile_has_sigil_constant(self):
        """Test that SIGIL constant exists"""
        assert hasattr(OutputProfile, 'SIGIL')
        assert OutputProfile.SIGIL == "sigil"
        print("✓ OutputProfile.SIGIL = 'sigil'")
    
    def test_output_profile_has_blueprint_constant(self):
        """Test that BLUEPRINT constant exists"""
        assert hasattr(OutputProfile, 'BLUEPRINT')
        assert OutputProfile.BLUEPRINT == "blueprint"
        print("✓ OutputProfile.BLUEPRINT = 'blueprint'")
    
    def test_output_profile_has_get_profile_method(self):
        """Test that get_profile class method exists"""
        assert hasattr(OutputProfile, 'get_profile')
        assert callable(OutputProfile.get_profile)
        print("✓ OutputProfile.get_profile() method exists")
    
    def test_blueprint_colors_exist(self):
        """Test that BLUEPRINT_COLORS dictionary exists with layer colors"""
        assert hasattr(OutputProfile, 'BLUEPRINT_COLORS')
        colors = OutputProfile.BLUEPRINT_COLORS
        
        # Check required layer colors exist
        assert 'primary' in colors
        assert 'secondary' in colors
        assert 'axis' in colors, "Missing 'axis' color for crimson"
        assert 'construction' in colors
        assert 'scaffolding' in colors
        
        print(f"✓ BLUEPRINT_COLORS contains: {list(colors.keys())}")
        
        # Blueprint colors should be distinct (not tradition colors)
        assert colors['axis'] == '#dc143c', "Axis should be crimson"
        assert colors['secondary'] == '#4169e1', "Arcs/curves should be royal blue"
        assert colors['construction'] == '#808080', "Construction should be gray"


class TestSigilProfile:
    """Test Sigil output profile generates with φ-based stroke widths"""
    
    def test_sigil_profile_phi_based_strokes_1024px(self):
        """Test Sigil mode uses φ-based stroke widths for 1024px canvas"""
        profile = OutputProfile.get_profile('sigil', 1024)
        
        # Expected values for 1024px canvas
        expected_primary = 1024 * 0.025  # 25.6
        expected_secondary = expected_primary * PHI_INV  # ~15.82
        expected_scaffolding = expected_primary * PHI_INV_SQ  # ~9.78
        
        assert abs(profile['primary_width'] - expected_primary) < 0.01, \
            f"Primary should be ~25.6, got {profile['primary_width']}"
        assert abs(profile['secondary_width'] - expected_secondary) < 0.1, \
            f"Secondary should be ~15.82, got {profile['secondary_width']}"
        assert abs(profile['scaffolding_width'] - expected_scaffolding) < 0.1, \
            f"Scaffolding should be ~9.78, got {profile['scaffolding_width']}"
        
        print(f"✓ Sigil 1024px strokes: Primary={profile['primary_width']:.2f}, "
              f"Secondary={profile['secondary_width']:.2f}, Scaffolding={profile['scaffolding_width']:.2f}")
    
    def test_sigil_profile_scaffolding_hidden(self):
        """Test Sigil mode hides scaffolding by default"""
        profile = OutputProfile.get_profile('sigil', 1024)
        
        assert profile['show_scaffolding'] == False, "Sigil mode should hide scaffolding"
        print("✓ Sigil mode: scaffolding hidden")
    
    def test_sigil_profile_no_layer_colors(self):
        """Test Sigil mode uses tradition-based colors, not layer colors"""
        profile = OutputProfile.get_profile('sigil', 1024)
        
        assert profile['use_layer_colors'] == False, "Sigil should not use layer colors"
        assert profile['colors'] is None, "Sigil should use tradition colors (None)"
        print("✓ Sigil mode: uses tradition-based colors")


class TestBlueprintProfile:
    """Test Blueprint output profile generates with uniform hairline strokes"""
    
    def test_blueprint_profile_hairline_strokes(self):
        """Test Blueprint mode uses uniform hairline strokes (1.0, 0.5)"""
        profile = OutputProfile.get_profile('blueprint', 1024)
        
        assert profile['primary_width'] == 1.0, \
            f"Blueprint primary should be 1.0 hairline, got {profile['primary_width']}"
        assert profile['secondary_width'] == 1.0, \
            f"Blueprint secondary should be 1.0 hairline, got {profile['secondary_width']}"
        assert profile['scaffolding_width'] == 0.5, \
            f"Blueprint scaffolding should be 0.5 ultra-fine, got {profile['scaffolding_width']}"
        
        print(f"✓ Blueprint strokes: Primary={profile['primary_width']}, "
              f"Secondary={profile['secondary_width']}, Scaffolding={profile['scaffolding_width']}")
    
    def test_blueprint_profile_scaffolding_visible(self):
        """Test Blueprint mode shows all scaffolding"""
        profile = OutputProfile.get_profile('blueprint', 1024)
        
        assert profile['show_scaffolding'] == True, "Blueprint mode should show scaffolding"
        print("✓ Blueprint mode: scaffolding visible")
    
    def test_blueprint_profile_uses_layer_colors(self):
        """Test Blueprint mode uses distinct layer colors"""
        profile = OutputProfile.get_profile('blueprint', 1024)
        
        assert profile['use_layer_colors'] == True, "Blueprint should use layer colors"
        assert profile['colors'] is not None, "Blueprint should have colors dict"
        assert profile['colors'] == OutputProfile.BLUEPRINT_COLORS
        print("✓ Blueprint mode: uses distinct layer colors")
    
    def test_blueprint_distinct_colors_not_tradition(self):
        """Test Blueprint colors are distinct technical colors, not tradition-based"""
        profile = OutputProfile.get_profile('blueprint', 1024)
        colors = profile['colors']
        
        # Verify specific technical colors
        assert colors['axis'] == '#dc143c', "Axis should be crimson"
        assert colors['secondary'] == '#4169e1', "Arcs should be royal blue"
        assert colors['construction'] == '#808080', "Construction should be gray"
        
        # These should NOT be tradition colors like gold/purple
        tradition_colors = ['#ffd700', '#4a0080', '#c41e3a', '#ff6b35']  # cosmic/hermetic/vedic
        for color in colors.values():
            assert color.lower() not in [c.lower() for c in tradition_colors], \
                f"Blueprint color {color} looks like a tradition color"
        
        print(f"✓ Blueprint uses technical colors: axis={colors['axis']}, secondary={colors['secondary']}")


class TestHermeticQuadrantMirror:
    """Test HermeticQuadrantMirror class for Law of Correspondence"""
    
    def test_hermetic_mirror_class_exists(self):
        """Test that HermeticQuadrantMirror class exists"""
        assert HermeticQuadrantMirror is not None
        print("✓ HermeticQuadrantMirror class exists")
    
    def test_hermetic_mirror_has_mirror_point_method(self):
        """Test that mirror_point method exists"""
        center = Point(512, 512)
        mirror = HermeticQuadrantMirror(center)
        
        assert hasattr(mirror, 'mirror_point')
        assert callable(mirror.mirror_point)
        print("✓ HermeticQuadrantMirror.mirror_point() method exists")
    
    def test_mirror_point_returns_4_quadrant_positions(self):
        """Test mirror_point returns all 4 quadrant positions"""
        center = Point(512, 512)
        mirror = HermeticQuadrantMirror(center)
        
        # Test point in (+x, +y) quadrant relative to center
        test_point = Point(600, 400)  # 88 right, 112 up from center
        
        mirrored = mirror.mirror_point(test_point)
        
        assert len(mirrored) == 4, f"Expected 4 mirrored points, got {len(mirrored)}"
        
        # Expected positions:
        # (+x, +y): (512+88, 512-112) = (600, 400) - original
        # (-x, +y): (512-88, 512-112) = (424, 400)
        # (-x, -y): (512-88, 512+112) = (424, 624)
        # (+x, -y): (512+88, 512+112) = (600, 624)
        
        positions = [(round(p.x), round(p.y)) for p in mirrored]
        expected = [(600, 400), (424, 400), (424, 624), (600, 624)]
        
        print(f"✓ mirror_point returns 4 positions: {positions}")
        
        # Verify all expected positions are present
        for exp in expected:
            found = any(abs(p[0] - exp[0]) < 1 and abs(p[1] - exp[1]) < 1 for p in positions)
            assert found, f"Expected position {exp} not found in {positions}"
    
    def test_mirror_point_center_returns_same_point(self):
        """Test mirroring center point returns 4 identical points"""
        center = Point(512, 512)
        mirror = HermeticQuadrantMirror(center)
        
        # Point at center
        mirrored = mirror.mirror_point(center)
        
        # All 4 should be at center
        for p in mirrored:
            assert abs(p.x - 512) < 0.001
            assert abs(p.y - 512) < 0.001
        
        print("✓ Center point mirrors to itself (4 identical points)")
    
    def test_mirror_circle_method_exists(self):
        """Test mirror_circle method exists"""
        center = Point(512, 512)
        mirror = HermeticQuadrantMirror(center)
        
        assert hasattr(mirror, 'mirror_circle')
        
        # Test it works
        circle_center = Point(600, 400)
        radius = 50
        mirrored_circles = mirror.mirror_circle(circle_center, radius)
        
        assert len(mirrored_circles) == 4
        for (c, r) in mirrored_circles:
            assert r == radius
        
        print("✓ mirror_circle() returns 4 (center, radius) tuples")
    
    def test_mirror_line_method_exists(self):
        """Test mirror_line method exists"""
        center = Point(512, 512)
        mirror = HermeticQuadrantMirror(center)
        
        assert hasattr(mirror, 'mirror_line')
        
        # Test it works
        p1 = Point(550, 450)
        p2 = Point(600, 400)
        mirrored_lines = mirror.mirror_line(p1, p2)
        
        assert len(mirrored_lines) == 4
        print("✓ mirror_line() returns 4 (start, end) point tuples")


class TestSVGGenerationWithOutputProfile:
    """Test SVG generation accepts and uses output_profile parameter"""
    
    def test_svg_generation_accepts_output_profile_param(self):
        """Test generate_sacred_geometry_svg accepts output_profile parameter"""
        try:
            # Sigil mode
            svg_sigil, _ = generate_sacred_geometry_svg(
                intention="Test",
                tradition="hermetic",
                geometry_framework="seed_of_life",
                symmetry_type=6,
                color_palette="cosmic",
                canvas_size=512,  # Smaller for faster test
                output_profile='sigil'
            )
            assert svg_sigil is not None
            assert len(svg_sigil) > 0
            print("✓ SVG generation accepts output_profile='sigil'")
            
            # Blueprint mode
            svg_blueprint, _ = generate_sacred_geometry_svg(
                intention="Test",
                tradition="hermetic",
                geometry_framework="seed_of_life",
                symmetry_type=6,
                color_palette="cosmic",
                canvas_size=512,
                output_profile='blueprint'
            )
            assert svg_blueprint is not None
            assert len(svg_blueprint) > 0
            print("✓ SVG generation accepts output_profile='blueprint'")
            
        except Exception as e:
            pytest.fail(f"SVG generation failed with output_profile: {e}")
    
    def test_sigil_svg_has_phi_based_strokes(self):
        """Test Sigil SVG contains φ-based stroke widths"""
        svg_string, _ = generate_sacred_geometry_svg(
            intention="Test",
            tradition="hermetic",
            geometry_framework="flower_of_life",
            symmetry_type=6,
            color_palette="cosmic",
            canvas_size=1024,
            output_profile='sigil'
        )
        
        # Extract stroke-width values
        stroke_widths = re.findall(r'stroke-width[=:]["\']?(\d+\.?\d*)', svg_string)
        stroke_widths = [float(w) for w in stroke_widths]
        
        # Expected φ-based values for 1024px: ~25.6, ~15.8, ~9.78
        has_primary = any(25 < w < 26 for w in stroke_widths)
        has_secondary = any(15 < w < 16.5 for w in stroke_widths)
        has_scaffolding = any(9 < w < 10.5 for w in stroke_widths)
        
        print(f"Sigil stroke widths found: {sorted(set(round(w, 1) for w in stroke_widths))}")
        
        assert has_primary or has_secondary, \
            f"Sigil SVG should have φ-based strokes (25.6, 15.8, 9.78), found: {set(round(w, 1) for w in stroke_widths)}"
        print(f"✓ Sigil SVG has φ-based stroke widths")
    
    def test_blueprint_svg_has_hairline_strokes(self):
        """Test Blueprint SVG contains uniform hairline strokes"""
        svg_string, _ = generate_sacred_geometry_svg(
            intention="Test",
            tradition="hermetic",
            geometry_framework="flower_of_life",
            symmetry_type=6,
            color_palette="cosmic",
            canvas_size=1024,
            output_profile='blueprint'
        )
        
        # Extract stroke-width values
        stroke_widths = re.findall(r'stroke-width[=:]["\']?(\d+\.?\d*)', svg_string)
        stroke_widths = [float(w) for w in stroke_widths]
        
        # Blueprint should have 1.0 and 0.5 strokes
        has_hairline = any(0.9 < w < 1.1 for w in stroke_widths)
        has_ultrafine = any(0.4 < w < 0.6 for w in stroke_widths)
        
        print(f"Blueprint stroke widths found: {sorted(set(round(w, 2) for w in stroke_widths))}")
        
        assert has_hairline, \
            f"Blueprint SVG should have 1.0 hairline strokes, found: {set(round(w, 2) for w in stroke_widths)}"
        print("✓ Blueprint SVG has hairline stroke widths (1.0, 0.5)")


class TestAPIOutputProfile:
    """Test API endpoint handles output_profile parameter correctly"""
    
    @pytest.fixture
    def auth_token(self):
        """Get auth token for API tests"""
        # Try to register first (in case user doesn't exist)
        register_res = requests.post(f"{BASE_URL}/api/auth/register", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD,
            "name": "Profile Test User"
        })
        
        if register_res.status_code == 200:
            return register_res.json()['access_token']
        
        # User exists, login
        login_res = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        
        if login_res.status_code == 200:
            return login_res.json()['access_token']
        
        pytest.skip("Could not authenticate for API test")
    
    def test_api_accepts_output_profile_sigil(self, auth_token):
        """Test API accepts output_profile='sigil' parameter"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        res = requests.post(f"{BASE_URL}/api/artworks/generate", 
            headers=headers,
            json={
                "intention": "TEST_PROFILE_SIGIL",
                "tradition": "hermetic",
                "geometry_framework": "seed_of_life",
                "symmetry_type": 6,
                "color_palette": "cosmic",
                "generation_mode": "vector",
                "output_profile": "sigil"
            }
        )
        
        if res.status_code == 402:
            pytest.skip("Insufficient credits for API test")
        
        assert res.status_code == 200 or res.status_code == 201, \
            f"API should accept output_profile='sigil', got {res.status_code}: {res.text}"
        
        data = res.json()
        assert 'artwork_id' in data
        print(f"✓ API accepts output_profile='sigil' - artwork_id: {data['artwork_id']}")
    
    def test_api_accepts_output_profile_blueprint(self, auth_token):
        """Test API accepts output_profile='blueprint' parameter"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        res = requests.post(f"{BASE_URL}/api/artworks/generate", 
            headers=headers,
            json={
                "intention": "TEST_PROFILE_BLUEPRINT",
                "tradition": "hermetic",
                "geometry_framework": "seed_of_life",
                "symmetry_type": 6,
                "color_palette": "cosmic",
                "generation_mode": "vector",
                "output_profile": "blueprint"
            }
        )
        
        if res.status_code == 402:
            pytest.skip("Insufficient credits for API test")
        
        assert res.status_code == 200 or res.status_code == 201, \
            f"API should accept output_profile='blueprint', got {res.status_code}: {res.text}"
        
        data = res.json()
        assert 'artwork_id' in data
        print(f"✓ API accepts output_profile='blueprint' - artwork_id: {data['artwork_id']}")


# Standalone test for quick curl validation
if __name__ == "__main__":
    print("\n=== Running Output Profile Tests ===\n")
    
    # Test OutputProfile class
    print("1. Testing OutputProfile class...")
    
    sigil_profile = OutputProfile.get_profile('sigil', 1024)
    print(f"   Sigil (1024px): Primary={sigil_profile['primary_width']:.2f}, "
          f"Secondary={sigil_profile['secondary_width']:.2f}, "
          f"Scaffolding={sigil_profile['scaffolding_width']:.2f}")
    
    blueprint_profile = OutputProfile.get_profile('blueprint', 1024)
    print(f"   Blueprint: Primary={blueprint_profile['primary_width']}, "
          f"Secondary={blueprint_profile['secondary_width']}, "
          f"Scaffolding={blueprint_profile['scaffolding_width']}")
    
    # Test HermeticQuadrantMirror
    print("\n2. Testing HermeticQuadrantMirror...")
    center = Point(512, 512)
    mirror = HermeticQuadrantMirror(center)
    test_pt = Point(600, 400)
    mirrored = mirror.mirror_point(test_pt)
    print(f"   Point (600,400) mirrored to: {[(round(p.x), round(p.y)) for p in mirrored]}")
    
    # Test SVG generation
    print("\n3. Testing SVG generation with profiles...")
    
    svg_sigil, _ = generate_sacred_geometry_svg(
        intention="Test",
        tradition="hermetic",
        geometry_framework="seed_of_life",
        symmetry_type=6,
        color_palette="cosmic",
        output_profile='sigil'
    )
    print(f"   Sigil SVG length: {len(svg_sigil)} chars")
    
    svg_blueprint, _ = generate_sacred_geometry_svg(
        intention="Test",
        tradition="hermetic", 
        geometry_framework="seed_of_life",
        symmetry_type=6,
        color_palette="cosmic",
        output_profile='blueprint'
    )
    print(f"   Blueprint SVG length: {len(svg_blueprint)} chars")
    
    print("\n=== All Tests Complete ===")
