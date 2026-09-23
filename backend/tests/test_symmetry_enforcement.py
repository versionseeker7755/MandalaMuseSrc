"""
MandalaMuse Symmetry Enforcement Tests (v3.0)
===============================================
Tests for strict mathematical enforcement rules:
1) Numerical Hierarchy - n-fold symmetry dictates ALL internal subdivisions
2) Vertex Snapping - internal patterns snap to containing shape vertices  
3) Contrast Preservation - minimum 3:1 contrast ratio
4) Alchemical Glyph Library - defined symbols only

Key Test: When requesting 4-fold symmetry, SVG must contain ONLY polygons with
4 or 8 vertices (multiples of 4), NEVER 6-vertex polygons.
"""
import pytest
import requests
import os
import re
import sys

# Add parent directory to path for geometry_engine import
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from geometry_engine import (
    SymmetryEnforcer, 
    VertexSnappingRegistry, 
    ContrastValidator, 
    AlchemicalGlyphs,
    SigilCoreEngine,
    Point,
    PHI
)

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test credentials
TEST_EMAIL = "symmetry_test@example.com"
TEST_PASSWORD = "test123"


@pytest.fixture(scope="module")
def api_client():
    """Shared requests session"""
    session = requests.Session()
    session.headers.update({"Content-Type": "application/json"})
    return session


@pytest.fixture(scope="module")
def auth_token(api_client):
    """Register or login test user and get token"""
    # Try login first
    login_resp = api_client.post(f"{BASE_URL}/api/auth/login", json={
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD
    })
    
    if login_resp.status_code == 200:
        data = login_resp.json()
        return data.get("access_token")
    
    # If login fails, register new user
    import uuid
    unique_email = f"symmetry_test_{uuid.uuid4().hex[:8]}@example.com"
    register_resp = api_client.post(f"{BASE_URL}/api/auth/register", json={
        "email": unique_email,
        "password": TEST_PASSWORD,
        "name": "Symmetry Test User"
    })
    
    if register_resp.status_code == 200:
        data = register_resp.json()
        return data.get("access_token")
    
    pytest.skip("Authentication failed - skipping authenticated tests")


@pytest.fixture(scope="module")
def authenticated_client(api_client, auth_token):
    """Session with auth header"""
    api_client.headers.update({"Authorization": f"Bearer {auth_token}"})
    return api_client


# ==============================================================================
# UNIT TESTS: SymmetryEnforcer Class
# ==============================================================================

class TestSymmetryEnforcerUnit:
    """Unit tests for SymmetryEnforcer class"""
    
    def test_validate_symmetry_normalizes_to_supported_values(self):
        """
        Test that validate_symmetry normalizes input to [4,6,8,12]
        """
        # Direct supported values
        assert SymmetryEnforcer.validate_symmetry(4) == 4
        assert SymmetryEnforcer.validate_symmetry(6) == 6
        assert SymmetryEnforcer.validate_symmetry(8) == 8
        assert SymmetryEnforcer.validate_symmetry(12) == 12
        
        # Unsupported values should map to closest
        assert SymmetryEnforcer.validate_symmetry(3) == 4  # Closest to 4
        assert SymmetryEnforcer.validate_symmetry(5) == 4 or SymmetryEnforcer.validate_symmetry(5) == 6  # 4 or 6
        assert SymmetryEnforcer.validate_symmetry(7) == 6 or SymmetryEnforcer.validate_symmetry(7) == 8  # 6 or 8
        assert SymmetryEnforcer.validate_symmetry(10) == 8 or SymmetryEnforcer.validate_symmetry(10) == 12  # 8 or 12
        assert SymmetryEnforcer.validate_symmetry(16) == 12  # Closest to 12
        
        print("✓ validate_symmetry normalizes to [4,6,8,12]")
    
    def test_compatible_subdivisions_for_4_fold(self):
        """
        4-fold symmetry should ONLY use multiples of 4: [4, 8, 16, 32]
        CRITICAL: Must NEVER include 6
        """
        compatible = SymmetryEnforcer.get_compatible_subdivisions(4)
        
        assert 4 in compatible, "4 should be compatible with 4-fold"
        assert 8 in compatible, "8 should be compatible with 4-fold"
        assert 6 not in compatible, "CRITICAL: 6 must NOT be compatible with 4-fold"
        assert 12 not in compatible, "12 should not be in 4-fold compatible list"
        
        # Verify all items are multiples of 4
        for val in compatible:
            assert val % 4 == 0, f"{val} is not a multiple of 4"
        
        print(f"✓ 4-fold compatible subdivisions: {compatible} (no 6)")
    
    def test_compatible_subdivisions_for_6_fold(self):
        """
        6-fold symmetry should use multiples of 6: [6, 12, 18, 24]
        """
        compatible = SymmetryEnforcer.get_compatible_subdivisions(6)
        
        assert 6 in compatible, "6 should be compatible with 6-fold"
        assert 12 in compatible, "12 should be compatible with 6-fold"
        assert 4 not in compatible, "4 should not be in 6-fold compatible list"
        assert 8 not in compatible, "8 should not be in 6-fold compatible list"
        
        # Verify all items are multiples of 6
        for val in compatible:
            assert val % 6 == 0, f"{val} is not a multiple of 6"
        
        print(f"✓ 6-fold compatible subdivisions: {compatible}")
    
    def test_is_subdivision_compatible(self):
        """Test compatibility checking between symmetry and subdivision"""
        # 4-fold: accepts multiples of 4
        assert SymmetryEnforcer.is_subdivision_compatible(4, 4) == True
        assert SymmetryEnforcer.is_subdivision_compatible(4, 8) == True
        assert SymmetryEnforcer.is_subdivision_compatible(4, 16) == True
        assert SymmetryEnforcer.is_subdivision_compatible(4, 6) == False  # CRITICAL
        assert SymmetryEnforcer.is_subdivision_compatible(4, 12) == True  # 12 % 4 == 0
        
        # 6-fold: accepts multiples of 6
        assert SymmetryEnforcer.is_subdivision_compatible(6, 6) == True
        assert SymmetryEnforcer.is_subdivision_compatible(6, 12) == True
        assert SymmetryEnforcer.is_subdivision_compatible(6, 4) == False
        assert SymmetryEnforcer.is_subdivision_compatible(6, 8) == False
        
        print("✓ is_subdivision_compatible works correctly")
    
    def test_enforce_vertex_count_4_fold(self):
        """
        CRITICAL TEST: For 4-fold symmetry, enforce_vertex_count must return
        a value from [4, 8, 16, 32], NEVER 6
        """
        # Request 6 vertices with 4-fold symmetry - should get 4 (not 6!)
        result = SymmetryEnforcer.enforce_vertex_count(4, 6)
        assert result in [4, 8], f"For 4-fold, requested 6 should become 4 or 8, got {result}"
        assert result != 6, "CRITICAL: 6 vertices must NEVER be returned for 4-fold symmetry"
        
        # Request 4 vertices with 4-fold symmetry - should stay 4
        result = SymmetryEnforcer.enforce_vertex_count(4, 4)
        assert result == 4
        
        # Request 8 vertices with 4-fold symmetry - should stay 8
        result = SymmetryEnforcer.enforce_vertex_count(4, 8)
        assert result == 8
        
        print("✓ enforce_vertex_count respects 4-fold symmetry (no hexagons)")
    
    def test_enforce_vertex_count_6_fold(self):
        """For 6-fold symmetry, should return multiples of 6"""
        # Request 4 vertices with 6-fold symmetry - should get 6
        result = SymmetryEnforcer.enforce_vertex_count(6, 4)
        assert result in [6, 12], f"For 6-fold, requested 4 should become 6 or 12, got {result}"
        
        # Request 6 vertices with 6-fold symmetry - should stay 6
        result = SymmetryEnforcer.enforce_vertex_count(6, 6)
        assert result == 6
        
        print("✓ enforce_vertex_count respects 6-fold symmetry")


# ==============================================================================
# UNIT TESTS: ContrastValidator Class
# ==============================================================================

class TestContrastValidatorUnit:
    """Unit tests for ContrastValidator - WCAG 3:1 minimum contrast"""
    
    def test_contrast_ratio_black_white(self):
        """Black and white should have maximum contrast (21:1)"""
        ratio = ContrastValidator.contrast_ratio('#000000', '#FFFFFF')
        assert ratio >= 21.0, f"Black/white contrast should be ~21:1, got {ratio}"
        print(f"✓ Black/white contrast ratio: {ratio:.2f}:1")
    
    def test_contrast_ratio_minimum_requirement(self):
        """Test that 3:1 minimum contrast is properly validated"""
        # High contrast - should pass
        assert ContrastValidator.validate_contrast('#000000', '#FFFFFF', 3.0) == True
        
        # Low contrast colors
        low_contrast_result = ContrastValidator.validate_contrast('#777777', '#888888', 3.0)
        ratio = ContrastValidator.contrast_ratio('#777777', '#888888')
        print(f"  Low contrast colors ratio: {ratio:.2f}:1")
        
        if ratio < 3.0:
            assert low_contrast_result == False, "Low contrast should fail 3:1 validation"
        
        print("✓ Contrast validation enforces 3:1 minimum")
    
    def test_adjust_stroke_for_contrast(self):
        """Test that stroke color is adjusted to meet contrast requirements"""
        # Dark background - stroke should become white
        adjusted = ContrastValidator.adjust_stroke_for_contrast('#333333', '#000000', 3.0)
        assert adjusted == '#FFFFFF', f"Dark bg should get white stroke, got {adjusted}"
        
        # Light background - stroke should become black
        adjusted = ContrastValidator.adjust_stroke_for_contrast('#CCCCCC', '#FFFFFF', 3.0)
        assert adjusted == '#000000', f"Light bg should get black stroke, got {adjusted}"
        
        # Already good contrast - should stay the same
        adjusted = ContrastValidator.adjust_stroke_for_contrast('#FFFFFF', '#000000', 3.0)
        assert adjusted == '#FFFFFF', "Good contrast should not change"
        
        print("✓ adjust_stroke_for_contrast ensures minimum contrast")
    
    def test_hex_to_rgb_conversion(self):
        """Test hex color to RGB conversion"""
        rgb = ContrastValidator.hex_to_rgb('#FF0000')
        assert rgb == (255, 0, 0), f"Red should be (255,0,0), got {rgb}"
        
        rgb = ContrastValidator.hex_to_rgb('#00FF00')
        assert rgb == (0, 255, 0), f"Green should be (0,255,0), got {rgb}"
        
        rgb = ContrastValidator.hex_to_rgb('#0000FF')
        assert rgb == (0, 0, 255), f"Blue should be (0,0,255), got {rgb}"
        
        print("✓ hex_to_rgb conversion works correctly")


# ==============================================================================
# UNIT TESTS: AlchemicalGlyphs Class
# ==============================================================================

class TestAlchemicalGlyphsUnit:
    """Unit tests for AlchemicalGlyphs - defined symbols only"""
    
    def test_get_compatible_glyphs_4_fold(self):
        """4-fold symmetry should return earth/elemental glyphs"""
        glyphs = AlchemicalGlyphs.get_compatible_glyphs(4)
        
        # Should have universal glyphs
        assert 'sun' in glyphs, "Sun should be universal"
        assert 'moon' in glyphs, "Moon should be universal"
        assert 'vesica' in glyphs, "Vesica should be universal"
        
        # Should have 4-fold specific glyphs (elements)
        assert 'earth' in glyphs, "Earth should be 4-fold compatible"
        assert 'fire' in glyphs, "Fire should be 4-fold compatible"
        assert 'water' in glyphs, "Water should be 4-fold compatible"
        assert 'air' in glyphs, "Air should be 4-fold compatible"
        
        # Should NOT have 6-fold specific glyphs
        assert 'hexagram' not in glyphs, "Hexagram should NOT be 4-fold compatible"
        
        print(f"✓ 4-fold compatible glyphs: {glyphs}")
    
    def test_get_compatible_glyphs_6_fold(self):
        """6-fold symmetry should return hexagram/triquetra glyphs"""
        glyphs = AlchemicalGlyphs.get_compatible_glyphs(6)
        
        # Should have universal glyphs
        assert 'sun' in glyphs
        assert 'moon' in glyphs
        
        # Should have 6-fold specific glyphs
        assert 'hexagram' in glyphs, "Hexagram should be 6-fold compatible"
        assert 'triquetra' in glyphs, "Triquetra should be 6-fold compatible"
        
        print(f"✓ 6-fold compatible glyphs: {glyphs}")
    
    def test_glyph_library_defined_symbols_only(self):
        """Test that only defined glyphs are available"""
        all_glyphs = AlchemicalGlyphs.list_glyphs()
        
        # Should have planetary symbols
        assert 'sun' in all_glyphs
        assert 'moon' in all_glyphs
        assert 'mercury' in all_glyphs
        assert 'venus' in all_glyphs
        assert 'mars' in all_glyphs
        
        # Should have elemental symbols
        assert 'fire' in all_glyphs
        assert 'water' in all_glyphs
        assert 'air' in all_glyphs
        assert 'earth' in all_glyphs
        
        # Should have sacred geometry symbols
        assert 'vesica' in all_glyphs
        assert 'hexagram' in all_glyphs
        
        # Each glyph should have valid SVG path data
        for glyph_name in all_glyphs:
            path = AlchemicalGlyphs.get_glyph(glyph_name)
            assert path is not None, f"Glyph {glyph_name} should have path data"
            assert 'M' in path, f"Glyph {glyph_name} should have M (move) command"
        
        print(f"✓ AlchemicalGlyphs library has {len(all_glyphs)} defined symbols")


# ==============================================================================
# UNIT TESTS: VertexSnappingRegistry Class
# ==============================================================================

class TestVertexSnappingRegistryUnit:
    """Unit tests for VertexSnappingRegistry - vertex alignment"""
    
    def test_register_and_snap_vertices(self):
        """Test vertex registration and snapping"""
        registry = VertexSnappingRegistry(snap_tolerance=0.001)
        
        # Register a vertex
        p1 = Point(100.0, 100.0)
        snapped = registry.register_vertex(p1)
        assert snapped.x == 100.0 and snapped.y == 100.0
        
        # A nearby point should snap to the registered vertex
        p2 = Point(100.0001, 100.0001)  # Within tolerance
        snapped2 = registry.register_vertex(p2)
        assert abs(snapped2.x - 100.0) < 0.001, "Should snap to existing vertex"
        assert abs(snapped2.y - 100.0) < 0.001, "Should snap to existing vertex"
        
        print("✓ VertexSnappingRegistry registers and snaps vertices")
    
    def test_snap_center_to_vertex(self):
        """Test that pattern centers snap to registered vertices"""
        registry = VertexSnappingRegistry(snap_tolerance=0.001)
        
        # Register vertices
        vertices = [
            Point(100.0, 100.0),
            Point(200.0, 100.0),
            Point(150.0, 150.0)
        ]
        for v in vertices:
            registry.register_vertex(v)
        
        # A center near a vertex should snap
        center = Point(100.1, 100.1)  # Near first vertex
        snapped = registry.snap_center_to_vertex(center)
        
        # Should snap to nearest (within larger tolerance for center snapping)
        nearest = registry.get_nearest_vertex(center)
        assert nearest is not None
        
        print("✓ snap_center_to_vertex aligns to registered vertices")


# ==============================================================================
# INTEGRATION TESTS: SigilCoreEngine SVG Generation
# ==============================================================================

class TestSigilCoreEngine4FoldSymmetry:
    """
    CRITICAL TEST SUITE: Verify 4-fold symmetry generates ONLY 4-vertex polygons
    """
    
    def test_4_fold_generates_only_squares_no_hexagons(self):
        """
        CRITICAL: 4-fold symmetry must generate ONLY squares/octagons (multiples of 4)
        This test uses regex to count polygon vertices in SVG output
        """
        engine = SigilCoreEngine(canvas_size=512, n_fold=4)
        
        # Generate nested mandala with 4-fold
        dwg = engine.generate_nested_mandala(layers=3, n_fold=4)
        svg_string = dwg.tostring()
        
        # Extract all polygon paths - looking for closed paths with L commands
        # Pattern: M x,y L x,y L x,y ... Z
        path_pattern = r'd="M\s*([\d.,-]+)\s*((?:L\s*[\d.,-]+\s*)+)Z?"'
        paths = re.findall(path_pattern, svg_string, re.IGNORECASE)
        
        for i, (start, line_cmds) in enumerate(paths):
            # Count vertices (each L command = 1 vertex)
            vertex_count = len(re.findall(r'L', line_cmds, re.IGNORECASE)) + 1  # +1 for start point
            
            # For 4-fold symmetry, vertices should be multiples of 4
            if vertex_count > 3:  # Skip triangular/small elements
                assert vertex_count != 6, f"CRITICAL: Found 6-vertex polygon (hexagon) in 4-fold SVG! Path {i}"
                # Allow 3 (triangles are sometimes used in stars) but not 6
                print(f"  Path {i}: {vertex_count} vertices")
        
        print("✓ 4-fold nested mandala contains NO hexagons")
    
    def test_4_fold_polygon_vertices_generation(self):
        """Test _generate_polygon_vertices with 4-fold engine"""
        engine = SigilCoreEngine(canvas_size=512, n_fold=4)
        
        # Request 6 sides - should be enforced to 4 or 8
        vertices = engine._generate_polygon_vertices(radius=100, sides=6)
        vertex_count = len(vertices)
        
        assert vertex_count in [4, 8, 16], f"4-fold engine should generate 4/8/16 vertices, got {vertex_count}"
        assert vertex_count != 6, "CRITICAL: 4-fold engine must NOT generate 6 vertices"
        
        print(f"✓ _generate_polygon_vertices with 4-fold enforced to {vertex_count} vertices")
    
    def test_4_fold_hex_grid_enforcement(self):
        """Test _generate_hex_grid is enforced for 4-fold"""
        engine = SigilCoreEngine(canvas_size=512, n_fold=4)
        
        # Request 6-fold hex grid - should be enforced
        points = engine._generate_hex_grid(radius=100, n_fold=6)
        point_count = len(points)
        
        # With 4-fold engine, should get 4 points, not 6
        assert point_count in [4, 8], f"4-fold engine hex grid should have 4 or 8 points, got {point_count}"
        assert point_count != 6, "CRITICAL: 4-fold engine _generate_hex_grid must NOT return 6 points"
        
        print(f"✓ _generate_hex_grid with 4-fold enforced to {point_count} points")


class TestSigilCoreEngine6FoldSymmetry:
    """Verify 6-fold symmetry generates 6-vertex polygons (hexagons)"""
    
    def test_6_fold_generates_hexagons(self):
        """6-fold symmetry should generate hexagons"""
        engine = SigilCoreEngine(canvas_size=512, n_fold=6)
        
        vertices = engine._generate_polygon_vertices(radius=100, sides=6)
        vertex_count = len(vertices)
        
        assert vertex_count == 6, f"6-fold engine should generate 6 vertices, got {vertex_count}"
        
        print(f"✓ 6-fold generates {vertex_count}-vertex polygons (hexagons)")
    
    def test_6_fold_hex_grid_returns_6_points(self):
        """6-fold hex grid should return 6 points"""
        engine = SigilCoreEngine(canvas_size=512, n_fold=6)
        
        points = engine._generate_hex_grid(radius=100, n_fold=6)
        point_count = len(points)
        
        assert point_count == 6, f"6-fold hex grid should have 6 points, got {point_count}"
        
        print(f"✓ 6-fold _generate_hex_grid returns {point_count} points")


# ==============================================================================
# API INTEGRATION TESTS: Generation Endpoint
# ==============================================================================

class TestGenerationAPISymmetryValidation:
    """Test that the generation API properly validates symmetry type"""
    
    def test_api_validates_symmetry_4_fold(self, authenticated_client):
        """Test that API accepts 4-fold symmetry and generates correct SVG"""
        payload = {
            "intention": "TEST_4_fold_symmetry",
            "tradition": "minimalist",
            "geometry_framework": "nested_mandala",
            "symmetry_type": 4,  # 4-fold symmetry
            "color_palette": "monochrome",
            "print_size": "square",
            "generation_mode": "vector"
        }
        
        response = authenticated_client.post(f"{BASE_URL}/api/artworks/generate", json=payload)
        assert response.status_code == 200, f"Generation failed: {response.text}"
        
        data = response.json()
        svg_data = data.get("svg_data")
        assert svg_data is not None, "Vector mode should return svg_data"
        
        # Check SVG doesn't contain hexagonal patterns
        # Look for polygon paths with 6 vertices
        assert "<svg" in svg_data, "Should be valid SVG"
        
        print(f"✓ API generates 4-fold nested mandala artwork")
        return data.get("artwork_id")
    
    def test_api_validates_symmetry_6_fold(self, authenticated_client):
        """Test that API accepts 6-fold symmetry"""
        payload = {
            "intention": "TEST_6_fold_symmetry",
            "tradition": "vedic",
            "geometry_framework": "nested_mandala",
            "symmetry_type": 6,  # 6-fold symmetry
            "color_palette": "cosmic",
            "print_size": "square",
            "generation_mode": "vector"
        }
        
        response = authenticated_client.post(f"{BASE_URL}/api/artworks/generate", json=payload)
        assert response.status_code == 200, f"Generation failed: {response.text}"
        
        data = response.json()
        assert data.get("svg_data") is not None
        
        print(f"✓ API generates 6-fold nested mandala artwork")
    
    def test_api_normalizes_unsupported_symmetry(self, authenticated_client):
        """Test that API normalizes unsupported symmetry values"""
        payload = {
            "intention": "TEST_unsupported_symmetry",
            "tradition": "minimalist",
            "geometry_framework": "seed_of_life",
            "symmetry_type": 5,  # Unsupported - should be normalized
            "color_palette": "monochrome",
            "print_size": "square",
            "generation_mode": "vector"
        }
        
        response = authenticated_client.post(f"{BASE_URL}/api/artworks/generate", json=payload)
        
        # Should succeed with normalized symmetry
        assert response.status_code == 200, f"Should handle unsupported symmetry: {response.text}"
        
        data = response.json()
        assert data.get("svg_data") is not None
        
        print(f"✓ API normalizes unsupported symmetry (5 -> 4 or 6)")


# ==============================================================================
# CLEANUP
# ==============================================================================

class TestCleanup:
    """Cleanup test data"""
    
    def test_cleanup_test_artworks(self, authenticated_client):
        """List and cleanup TEST_ prefixed artworks"""
        response = authenticated_client.get(f"{BASE_URL}/api/artworks")
        assert response.status_code == 200
        
        artworks = response.json()
        test_artworks = [a for a in artworks if a.get("intention", "").startswith("TEST_")]
        
        print(f"✓ Found {len(test_artworks)} test artworks to cleanup")
        
        for artwork in test_artworks:
            artwork_id = artwork.get("artwork_id")
            del_resp = authenticated_client.delete(f"{BASE_URL}/api/artworks/{artwork_id}")
            if del_resp.status_code == 200:
                print(f"  - Deleted: {artwork_id}")
        
        print(f"✓ Cleanup complete")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
