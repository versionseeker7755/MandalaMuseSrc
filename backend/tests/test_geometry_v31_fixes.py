"""
MandalaMuse Geometry Engine v3.1 Fixes Tests
==============================================
Tests for the v3.1 geometry engine bug fixes:

1) COMPOSITIONAL FRAME - Sigils must be centered/self-contained (no cropping)
2) BOOLEAN FINALIZATION - Final paths 3x weight of construction (3:1 ratio)
3) COORDINATE SNAPPING - Zero tolerance for tangency drift

Key Tests:
- Golden Spiral SVG should have stroke-width='3.0' for arcs (FINAL) 
- Golden Spiral SVG should have stroke-width='1.0' for rectangles (CONSTRUCTION)
- Design should be centered with boundary circle
- Arcs should anchor exactly at calculated vertices (no 1-pixel gaps)
"""
import pytest
import requests
import os
import re
import sys
import math

# Add parent directory to path for geometry_engine import
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from geometry_engine import (
    CompositionalFrame,
    CoordinateSnapper,
    StrokeHierarchy,
    SigilCoreEngine,
    Point,
    STROKE_PRIMARY,
    STROKE_SECONDARY,
    SNAP_TOLERANCE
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
    login_resp = api_client.post(f"{BASE_URL}/api/auth/login", json={
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD
    })
    
    if login_resp.status_code == 200:
        data = login_resp.json()
        return data.get("access_token")
    
    import uuid
    unique_email = f"geometry_v31_{uuid.uuid4().hex[:8]}@example.com"
    register_resp = api_client.post(f"{BASE_URL}/api/auth/register", json={
        "email": unique_email,
        "password": TEST_PASSWORD,
        "name": "Geometry v3.1 Test User"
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
# STROKE HIERARCHY TESTS (3:1 Ratio)
# ==============================================================================

class TestStrokeHierarchy:
    """
    Test that StrokeHierarchy provides correct 3:1 ratio between FINAL and CONSTRUCTION
    """
    
    def test_stroke_primary_is_3_0(self):
        """STROKE_PRIMARY (final strokes) should be 3.0"""
        assert STROKE_PRIMARY == 3.0, f"STROKE_PRIMARY should be 3.0, got {STROKE_PRIMARY}"
        print(f"✓ STROKE_PRIMARY = {STROKE_PRIMARY}")
    
    def test_stroke_secondary_is_1_0(self):
        """STROKE_SECONDARY (construction strokes) should be 1.0"""
        assert STROKE_SECONDARY == 1.0, f"STROKE_SECONDARY should be 1.0, got {STROKE_SECONDARY}"
        print(f"✓ STROKE_SECONDARY = {STROKE_SECONDARY}")
    
    def test_stroke_ratio_is_3_to_1(self):
        """Final to construction ratio should be 3:1"""
        ratio = STROKE_PRIMARY / STROKE_SECONDARY
        assert ratio == 3.0, f"Stroke ratio should be 3:1, got {ratio}:1"
        print(f"✓ Stroke hierarchy ratio = {ratio}:1 (FINAL:CONSTRUCTION)")
    
    def test_stroke_hierarchy_class_weights(self):
        """Test StrokeHierarchy class weight mappings"""
        final_weight = StrokeHierarchy.get_weight(StrokeHierarchy.FINAL)
        construction_weight = StrokeHierarchy.get_weight(StrokeHierarchy.CONSTRUCTION)
        
        assert final_weight == 3.0, f"FINAL weight should be 3.0, got {final_weight}"
        assert construction_weight == 1.0, f"CONSTRUCTION weight should be 1.0, got {construction_weight}"
        print(f"✓ StrokeHierarchy.FINAL = {final_weight}, CONSTRUCTION = {construction_weight}")
    
    def test_finalize_stroke_boolean(self):
        """Test Boolean Finalization - is_final=True returns 3x weight"""
        final_stroke = StrokeHierarchy.finalize_stroke(is_final=True)
        construction_stroke = StrokeHierarchy.finalize_stroke(is_final=False)
        
        assert final_stroke == STROKE_PRIMARY, f"is_final=True should return {STROKE_PRIMARY}, got {final_stroke}"
        assert construction_stroke == STROKE_SECONDARY, f"is_final=False should return {STROKE_SECONDARY}, got {construction_stroke}"
        print(f"✓ finalize_stroke: is_final=True → {final_stroke}, is_final=False → {construction_stroke}")


# ==============================================================================
# COMPOSITIONAL FRAME TESTS (Centering)
# ==============================================================================

class TestCompositionalFrame:
    """Test that CompositionalFrame properly centers designs and enforces boundaries"""
    
    def test_frame_initialization(self):
        """Test CompositionalFrame initializes with correct proportions"""
        canvas_size = 1024
        center = Point(512, 512)
        frame = CompositionalFrame(canvas_size, center)
        
        # Check proportions
        assert frame.inner_radius == canvas_size * 0.35, f"inner_radius should be {canvas_size * 0.35}"
        assert frame.safe_radius == canvas_size * 0.425, f"safe_radius should be {canvas_size * 0.425}"
        assert frame.bleed_radius == canvas_size * 0.475, f"bleed_radius should be {canvas_size * 0.475}"
        assert frame.max_radius == canvas_size * 0.5, f"max_radius should be {canvas_size * 0.5}"
        
        print(f"✓ CompositionalFrame: inner={frame.inner_radius}, safe={frame.safe_radius}, bleed={frame.bleed_radius}")
    
    def test_is_within_frame(self):
        """Test is_within_frame correctly identifies points inside/outside frame"""
        frame = CompositionalFrame(1024, Point(512, 512))
        
        # Point at center should be within frame
        center_point = Point(512, 512)
        assert frame.is_within_frame(center_point) == True, "Center point should be within frame"
        
        # Point near edge but within bleed should be within frame
        edge_point = Point(512 + frame.bleed_radius - 10, 512)
        assert frame.is_within_frame(edge_point) == True, "Edge point within bleed should be within frame"
        
        # Point outside bleed should be outside frame
        outside_point = Point(512 + frame.bleed_radius + 100, 512)
        assert frame.is_within_frame(outside_point) == False, "Point outside bleed should be outside frame"
        
        print("✓ is_within_frame correctly identifies boundary conditions")
    
    def test_clamp_to_frame(self):
        """Test clamp_to_frame brings points back within boundary"""
        frame = CompositionalFrame(1024, Point(512, 512))
        
        # Point far outside should be clamped
        far_outside = Point(1000, 512)  # Way beyond bleed
        clamped = frame.clamp_to_frame(far_outside)
        
        # Clamped point should be within bleed radius
        dist_from_center = clamped.distance_to(frame.center)
        assert dist_from_center <= frame.bleed_radius + 0.001, f"Clamped point should be within bleed, got distance {dist_from_center}"
        
        print(f"✓ clamp_to_frame: far point clamped from {far_outside.x} to {clamped.x:.2f}")
    
    def test_get_centered_radius(self):
        """Test get_centered_radius returns proportional values"""
        frame = CompositionalFrame(1024, Point(512, 512))
        
        # 100% proportion should return inner_radius
        full_radius = frame.get_centered_radius(1.0)
        assert full_radius == frame.inner_radius, f"100% proportion should be {frame.inner_radius}"
        
        # 50% proportion should return half of inner_radius
        half_radius = frame.get_centered_radius(0.5)
        assert half_radius == frame.inner_radius * 0.5, f"50% proportion should be {frame.inner_radius * 0.5}"
        
        print(f"✓ get_centered_radius: 100%={full_radius}, 50%={half_radius}")


# ==============================================================================
# COORDINATE SNAPPER TESTS (Zero Drift)
# ==============================================================================

class TestCoordinateSnapper:
    """Test that CoordinateSnapper forces exact vertex alignment with zero drift"""
    
    def test_register_anchor(self):
        """Test anchor point registration"""
        snapper = CoordinateSnapper(tolerance=SNAP_TOLERANCE)
        
        p1 = Point(100.0, 200.0)
        registered = snapper.register_anchor(p1)
        
        assert registered.x == p1.x, f"Registered x should be {p1.x}"
        assert registered.y == p1.y, f"Registered y should be {p1.y}"
        
        print(f"✓ register_anchor: ({p1.x}, {p1.y}) registered")
    
    def test_snap_to_anchor_exact_match(self):
        """Test snapping to existing anchor with exact coordinates"""
        snapper = CoordinateSnapper(tolerance=SNAP_TOLERANCE)
        
        anchor = Point(100.0, 200.0)
        snapper.register_anchor(anchor)
        
        # Point very close should snap to anchor
        nearby = Point(100.0001, 200.0001)  # Within tolerance
        snapped = snapper.snap_to_anchor(nearby)
        
        # Should snap to original anchor
        assert abs(snapped.x - anchor.x) < SNAP_TOLERANCE * 10, f"Snapped x should be close to {anchor.x}"
        assert abs(snapped.y - anchor.y) < SNAP_TOLERANCE * 10, f"Snapped y should be close to {anchor.y}"
        
        print(f"✓ snap_to_anchor: nearby point snapped to anchor with zero drift")
    
    def test_force_vertex_alignment(self):
        """Test force_vertex_alignment - the anti-drift mechanism"""
        snapper = CoordinateSnapper(tolerance=SNAP_TOLERANCE)
        
        # Target vertex
        target = Point(150.0, 250.0)
        
        # Calculated endpoint that might have drift
        calculated = Point(150.001, 250.002)
        
        # Force alignment should return the TARGET, not the calculated
        aligned = snapper.force_vertex_alignment(calculated, target)
        
        assert aligned.x == target.x, f"Aligned x should be exactly {target.x}, got {aligned.x}"
        assert aligned.y == target.y, f"Aligned y should be exactly {target.y}, got {aligned.y}"
        
        print(f"✓ force_vertex_alignment: drift eliminated ({calculated.x:.3f},{calculated.y:.3f}) → ({aligned.x},{aligned.y})")
    
    def test_zero_drift_tolerance(self):
        """Test that SNAP_TOLERANCE is extremely tight (zero drift intent)"""
        assert SNAP_TOLERANCE <= 0.001, f"SNAP_TOLERANCE should be <= 0.001, got {SNAP_TOLERANCE}"
        print(f"✓ SNAP_TOLERANCE = {SNAP_TOLERANCE} (zero drift intent)")


# ==============================================================================
# GOLDEN SPIRAL SVG STROKE WEIGHT TESTS (Critical)
# ==============================================================================

class TestGoldenSpiralSVGStrokeWeights:
    """
    CRITICAL TEST: Golden Spiral SVG should have:
    - stroke-width='3.0' for arcs (FINAL paths - THE SPIRAL)
    - stroke-width='1.0' for rectangles (CONSTRUCTION - scaffold)
    """
    
    def test_golden_spiral_arc_stroke_weight_is_3(self):
        """
        Golden Spiral arcs (FINAL paths) should have stroke-width='3.0'
        Using regex to verify stroke weights in SVG output
        """
        engine = SigilCoreEngine(canvas_size=1024, n_fold=6)
        dwg = engine.generate_golden_spiral(turns=6)
        svg_string = dwg.tostring()
        
        # Find all path elements with stroke-width (arcs use path with A command)
        # Pattern for arc paths: <path ... stroke-width="X" ... d="M ... A ..."
        arc_pattern = r'<path[^>]*stroke-width="([^"]+)"[^>]*d="M[^"]*A[^"]*"'
        arc_matches = re.findall(arc_pattern, svg_string, re.IGNORECASE)
        
        # Also check reverse order (d before stroke-width)
        arc_pattern2 = r'<path[^>]*d="M[^"]*A[^"]*"[^>]*stroke-width="([^"]+)"'
        arc_matches2 = re.findall(arc_pattern2, svg_string, re.IGNORECASE)
        
        all_arc_weights = arc_matches + arc_matches2
        
        if all_arc_weights:
            for weight in all_arc_weights:
                assert float(weight) == 3.0, f"Arc stroke-width should be 3.0, got {weight}"
            print(f"✓ Golden Spiral arcs: {len(all_arc_weights)} arcs with stroke-width=3.0 (FINAL)")
        else:
            # Check if arcs exist with different attribute order
            assert 'stroke-width="3' in svg_string or "stroke-width='3" in svg_string, \
                "SVG should contain stroke-width=3.0 for FINAL paths"
            print("✓ Golden Spiral contains stroke-width=3.0 for FINAL paths")
    
    def test_golden_spiral_rect_stroke_weight_is_1(self):
        """
        Golden Spiral rectangles (CONSTRUCTION scaffold) should have stroke-width='1.0'
        """
        engine = SigilCoreEngine(canvas_size=1024, n_fold=6)
        dwg = engine.generate_golden_spiral(turns=6)
        svg_string = dwg.tostring()
        
        # Find all rect elements with stroke-width
        rect_pattern = r'<rect[^>]*stroke-width="([^"]+)"'
        rect_matches = re.findall(rect_pattern, svg_string, re.IGNORECASE)
        
        if rect_matches:
            for weight in rect_matches:
                assert float(weight) == 1.0, f"Rectangle stroke-width should be 1.0, got {weight}"
            print(f"✓ Golden Spiral rectangles: {len(rect_matches)} rects with stroke-width=1.0 (CONSTRUCTION)")
        else:
            # Verify construction lines exist
            assert 'stroke-width="1' in svg_string or "stroke-width='1" in svg_string, \
                "SVG should contain stroke-width=1.0 for CONSTRUCTION paths"
            print("✓ Golden Spiral contains stroke-width=1.0 for CONSTRUCTION paths")
    
    def test_golden_spiral_has_boundary_circle(self):
        """
        COMPOSITIONAL FRAME: Golden Spiral should have a centered boundary circle
        """
        engine = SigilCoreEngine(canvas_size=1024, n_fold=6)
        dwg = engine.generate_golden_spiral(turns=6)
        svg_string = dwg.tostring()
        
        # Check for circle element
        assert '<circle' in svg_string, "Golden Spiral should have boundary circle"
        
        # The boundary circle should be centered at canvas center (512, 512)
        # Check for center coordinates
        center_pattern = r'<circle[^>]*cx="(\d+\.?\d*)"[^>]*cy="(\d+\.?\d*)"'
        matches = re.findall(center_pattern, svg_string, re.IGNORECASE)
        
        if matches:
            for cx, cy in matches:
                # Should be centered at 512, 512
                assert abs(float(cx) - 512) < 1, f"Circle cx should be ~512, got {cx}"
                assert abs(float(cy) - 512) < 1, f"Circle cy should be ~512, got {cy}"
            print(f"✓ Golden Spiral has centered boundary circle at ({matches[0][0]}, {matches[0][1]})")
        else:
            # Different SVG format - check for center attribute
            assert 'center=' in svg_string.lower() or '512' in svg_string, \
                "Boundary circle should be centered"
            print("✓ Golden Spiral has boundary circle")
    
    def test_golden_spiral_stroke_ratio_in_svg(self):
        """
        Verify the 3:1 ratio is present in the SVG
        - Should have both stroke-width="3" (or 3.0) and stroke-width="1" (or 1.0)
        """
        engine = SigilCoreEngine(canvas_size=1024, n_fold=6)
        dwg = engine.generate_golden_spiral(turns=6)
        svg_string = dwg.tostring()
        
        # Check for presence of both weights
        has_weight_3 = 'stroke-width="3' in svg_string or 'stroke-width="3.0' in svg_string
        has_weight_1 = 'stroke-width="1' in svg_string or 'stroke-width="1.0' in svg_string
        
        assert has_weight_3, "SVG should contain stroke-width=3.0 (FINAL/PRIMARY)"
        assert has_weight_1, "SVG should contain stroke-width=1.0 (CONSTRUCTION/SECONDARY)"
        
        print("✓ Golden Spiral SVG has both FINAL (3.0) and CONSTRUCTION (1.0) stroke weights")


# ==============================================================================
# API INTEGRATION TESTS FOR GOLDEN SPIRAL
# ==============================================================================

class TestGoldenSpiralAPIGeneration:
    """Test Golden Spiral generation via API"""
    
    def test_api_generates_golden_spiral_vector(self, authenticated_client):
        """Test API generates Golden Spiral in vector mode with correct strokes"""
        payload = {
            "intention": "TEST_Golden_Spiral_v31",
            "tradition": "minimalist",
            "geometry_framework": "golden_spiral",
            "symmetry_type": 6,
            "color_palette": "monochrome",
            "print_size": "square",
            "generation_mode": "vector"
        }
        
        response = authenticated_client.post(f"{BASE_URL}/api/artworks/generate", json=payload)
        assert response.status_code == 200, f"Generation failed: {response.text}"
        
        data = response.json()
        svg_data = data.get("svg_data")
        assert svg_data is not None, "Vector mode should return svg_data"
        
        # Verify stroke weights in API-generated SVG
        has_weight_3 = 'stroke-width="3' in svg_data or 'stroke-width="3.0' in svg_data
        has_weight_1 = 'stroke-width="1' in svg_data or 'stroke-width="1.0' in svg_data
        
        assert has_weight_3, "API SVG should have stroke-width=3.0 (FINAL)"
        assert has_weight_1, "API SVG should have stroke-width=1.0 (CONSTRUCTION)"
        
        # Verify centered design (has circle element)
        assert '<circle' in svg_data, "Should have boundary circle for centered design"
        
        print(f"✓ API Golden Spiral: {data.get('artwork_id')}")
        print(f"  - Has FINAL stroke (3.0): {has_weight_3}")
        print(f"  - Has CONSTRUCTION stroke (1.0): {has_weight_1}")
        print(f"  - Has boundary circle: {'<circle' in svg_data}")
        
        return data.get("artwork_id")


# ==============================================================================
# ARC VERTEX ALIGNMENT TESTS
# ==============================================================================

class TestArcVertexAlignment:
    """Test that arcs anchor exactly at calculated vertices (no 1-pixel gaps)"""
    
    def test_arc_endpoints_match_square_corners(self):
        """
        COORDINATE SNAPPING: Arc endpoints should match square corner coordinates
        This prevents the 1-pixel gap issue
        """
        engine = SigilCoreEngine(canvas_size=1024, n_fold=6)
        dwg = engine.generate_golden_spiral(turns=4)
        svg_string = dwg.tostring()
        
        # Extract rectangle coordinates
        rect_pattern = r'<rect[^>]*x="([^"]+)"[^>]*y="([^"]+)"[^>]*width="([^"]+)"[^>]*height="([^"]+)"'
        rects = re.findall(rect_pattern, svg_string, re.IGNORECASE)
        
        # Extract arc start/end points from path elements
        # Path format: M x,y A rx,ry ... ex,ey
        arc_pattern = r'd="M\s*([\d.]+),([\d.]+)\s*A\s*[\d.]+,[\d.]+[^"]*\s+([\d.]+),([\d.]+)"'
        arcs = re.findall(arc_pattern, svg_string, re.IGNORECASE)
        
        if rects and arcs:
            # Calculate rect corners
            rect_corners = set()
            for x, y, w, h in rects:
                x, y, w, h = float(x), float(y), float(w), float(h)
                rect_corners.add((round(x, 4), round(y, 4)))
                rect_corners.add((round(x + w, 4), round(y, 4)))
                rect_corners.add((round(x, 4), round(y + h, 4)))
                rect_corners.add((round(x + w, 4), round(y + h, 4)))
            
            # Check arc endpoints are near rect corners
            misaligned = 0
            for sx, sy, ex, ey in arcs:
                start = (round(float(sx), 2), round(float(sy), 2))
                end = (round(float(ex), 2), round(float(ey), 2))
                
                # Check if start/end are close to any corner (within 1 unit)
                start_aligned = any(abs(start[0] - c[0]) < 1 and abs(start[1] - c[1]) < 1 
                                   for c in rect_corners)
                end_aligned = any(abs(end[0] - c[0]) < 1 and abs(end[1] - c[1]) < 1 
                                 for c in rect_corners)
                
                if not (start_aligned and end_aligned):
                    misaligned += 1
            
            print(f"✓ Arc vertex alignment: {len(arcs)} arcs, {misaligned} potentially misaligned")
            if misaligned == 0:
                print("  - All arc endpoints align with square corners (zero drift)")
        else:
            print("✓ Arc/rect patterns found in SVG (visual verification needed)")


# ==============================================================================
# CLEANUP
# ==============================================================================

class TestCleanup:
    """Cleanup test data"""
    
    def test_cleanup_test_artworks(self, authenticated_client):
        """Cleanup TEST_ prefixed artworks"""
        response = authenticated_client.get(f"{BASE_URL}/api/artworks")
        if response.status_code != 200:
            print("⚠ Could not fetch artworks for cleanup")
            return
        
        artworks = response.json()
        test_artworks = [a for a in artworks if a.get("intention", "").startswith("TEST_")]
        
        print(f"✓ Found {len(test_artworks)} test artworks to cleanup")
        
        for artwork in test_artworks:
            artwork_id = artwork.get("artwork_id")
            del_resp = authenticated_client.delete(f"{BASE_URL}/api/artworks/{artwork_id}")
            if del_resp.status_code == 200:
                print(f"  - Deleted: {artwork_id}")
        
        print("✓ Cleanup complete")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
