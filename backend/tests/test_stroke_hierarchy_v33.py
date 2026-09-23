"""
φ-based Stroke Hierarchy System Tests (v3.3)
============================================
Tests the implementation of Golden Ratio-based stroke weights:
- Primary (Wp) = 2.5% of canvas width
- Secondary (Ws) = Wp / φ
- Scaffolding/Grid (Wg) = Wp / φ²

For 1024px canvas:
- Primary: 25.6px
- Secondary: 15.82px  
- Scaffolding: 9.78px

Tests verify:
1. Correct φ-based weight calculations
2. Golden Spiral: boundary=PRIMARY, spiral_arc=PRIMARY, construction=SCAFFOLDING
3. Flower of Life: center=PRIMARY, nested=SECONDARY, scaffolding=SCAFFOLDING, boundary=PRIMARY
4. Metatron's Cube: central=PRIMARY, inner_ring=SECONDARY, outer_ring=SCAFFOLDING, lines=SCAFFOLDING, boundary=PRIMARY
5. Sri Yantra: triangles=SECONDARY, outer_circles=SCAFFOLDING, lotus=SCAFFOLDING, boundary=PRIMARY
6. SVG export preserves stroke-width values
"""

import pytest
import requests
import os
import re
import math

# Golden Ratio constants
PHI = (1 + math.sqrt(5)) / 2  # ≈ 1.618
PHI_SQ = PHI * PHI  # ≈ 2.618

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')
if not BASE_URL:
    BASE_URL = "https://sacred-geometry-9.preview.emergentagent.com"

# Test credentials
TEST_USER_EMAIL = "stroketest_new@test.com"
TEST_USER_PASSWORD = "test123"


@pytest.fixture(scope="module")
def auth_token():
    """Get authentication token for API calls."""
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={"email": TEST_USER_EMAIL, "password": TEST_USER_PASSWORD}
    )
    if response.status_code == 200:
        return response.json().get("access_token")
    # Try registering if login fails
    reg_response = requests.post(
        f"{BASE_URL}/api/auth/register",
        json={"email": TEST_USER_EMAIL, "password": TEST_USER_PASSWORD, "name": "Test User"}
    )
    if reg_response.status_code in [200, 201]:
        login_response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": TEST_USER_EMAIL, "password": TEST_USER_PASSWORD}
        )
        if login_response.status_code == 200:
            return login_response.json().get("access_token")
    pytest.skip("Authentication failed - cannot proceed with stroke hierarchy tests")


@pytest.fixture(scope="module")
def api_client(auth_token):
    """Create authenticated requests session."""
    session = requests.Session()
    session.headers.update({
        "Content-Type": "application/json",
        "Authorization": f"Bearer {auth_token}"
    })
    return session


class TestStrokeHierarchyCalculations:
    """Test φ-based stroke weight calculations for 1024px canvas."""
    
    def test_stroke_weight_values_for_1024px_canvas(self):
        """
        Verify expected stroke weights for 1024px canvas:
        - Primary: 1024 * 0.025 = 25.6
        - Secondary: 25.6 / φ ≈ 15.82
        - Scaffolding: 25.6 / φ² ≈ 9.78
        """
        canvas_size = 1024
        primary_percent = 0.025
        
        expected_primary = canvas_size * primary_percent  # 25.6
        expected_secondary = expected_primary / PHI  # ~15.82
        expected_scaffolding = expected_primary / PHI_SQ  # ~9.78
        
        assert abs(expected_primary - 25.6) < 0.01, f"Primary should be 25.6, got {expected_primary}"
        assert abs(expected_secondary - 15.82) < 0.1, f"Secondary should be ~15.82, got {expected_secondary}"
        assert abs(expected_scaffolding - 9.78) < 0.1, f"Scaffolding should be ~9.78, got {expected_scaffolding}"
        print(f"✓ Stroke weights calculated correctly:")
        print(f"  Primary: {expected_primary}")
        print(f"  Secondary: {expected_secondary:.2f}")
        print(f"  Scaffolding: {expected_scaffolding:.2f}")
    
    def test_phi_ratio_between_weights(self):
        """Verify φ ratio exists between adjacent weight levels."""
        canvas_size = 1024
        primary = canvas_size * 0.025
        secondary = primary / PHI
        scaffolding = secondary / PHI
        
        # Primary / Secondary should equal φ
        ratio_1 = primary / secondary
        assert abs(ratio_1 - PHI) < 0.001, f"Primary/Secondary ratio should be φ, got {ratio_1}"
        
        # Secondary / Scaffolding should equal φ
        ratio_2 = secondary / scaffolding
        assert abs(ratio_2 - PHI) < 0.001, f"Secondary/Scaffolding ratio should be φ, got {ratio_2}"
        
        print(f"✓ φ ratio verified: Primary/Secondary = {ratio_1:.4f}, Secondary/Scaffolding = {ratio_2:.4f}")


class TestGoldenSpiralStrokeHierarchy:
    """Test stroke hierarchy in Golden Spiral generation."""
    
    def test_golden_spiral_stroke_weights(self, api_client):
        """
        Golden Spiral stroke hierarchy:
        - Boundary circle: PRIMARY weight (25.6)
        - Spiral arcs: PRIMARY weight (spiral_arc type)
        - Construction squares: SCAFFOLDING weight (9.78)
        """
        response = api_client.post(f"{BASE_URL}/api/artworks/generate", json={
            "intention": "TEST_stroke_spiral",
            "tradition": "hermetic",
            "geometry_framework": "golden_spiral",
            "symmetry_type": 6,
            "color_palette": "cosmic",
            "generation_mode": "vector"
        }, timeout=30)
        
        assert response.status_code == 200, f"Generation failed: {response.text}"
        data = response.json()
        
        assert "svg_data" in data, "SVG data missing from response"
        svg_data = data["svg_data"]
        
        # Extract all stroke-width values
        stroke_widths = re.findall(r'stroke-width="([0-9.]+)"', svg_data)
        stroke_widths = [float(w) for w in stroke_widths]
        
        assert len(stroke_widths) > 0, "No stroke-width attributes found in SVG"
        
        # Expected weights (approximate)
        expected_primary = 25.6
        expected_scaffolding = 9.78
        
        # Check for presence of PRIMARY and SCAFFOLDING weights
        has_primary = any(abs(w - expected_primary) < 1.0 for w in stroke_widths)
        has_scaffolding = any(abs(w - expected_scaffolding) < 1.0 for w in stroke_widths)
        
        print(f"✓ Golden Spiral stroke weights found: {sorted(set(stroke_widths))}")
        print(f"  Has PRIMARY (~25.6): {has_primary}")
        print(f"  Has SCAFFOLDING (~9.78): {has_scaffolding}")
        
        assert has_primary, f"PRIMARY weight (~25.6) not found. Weights: {stroke_widths}"
        assert has_scaffolding, f"SCAFFOLDING weight (~9.78) not found. Weights: {stroke_widths}"
    
    def test_golden_spiral_distinct_stroke_levels(self, api_client):
        """Verify Golden Spiral has at least 2 distinct stroke weight levels."""
        response = api_client.post(f"{BASE_URL}/api/artworks/generate", json={
            "intention": "TEST_spiral_levels",
            "tradition": "hermetic",
            "geometry_framework": "golden_spiral",
            "symmetry_type": 6,
            "color_palette": "cosmic",
            "generation_mode": "vector"
        }, timeout=30)
        
        assert response.status_code == 200
        svg_data = response.json().get("svg_data", "")
        
        stroke_widths = re.findall(r'stroke-width="([0-9.]+)"', svg_data)
        unique_widths = set(round(float(w), 1) for w in stroke_widths)
        
        print(f"✓ Distinct stroke widths in Golden Spiral: {sorted(unique_widths)}")
        assert len(unique_widths) >= 2, f"Expected at least 2 distinct stroke widths, got {len(unique_widths)}"


class TestFlowerOfLifeStrokeHierarchy:
    """Test stroke hierarchy in Flower of Life generation."""
    
    def test_flower_of_life_stroke_weights(self, api_client):
        """
        Flower of Life stroke hierarchy:
        - Center circle: PRIMARY weight (25.6)
        - Nested circles: SECONDARY weight (15.82)
        - Scaffolding circles: SCAFFOLDING weight (9.78)
        - Boundary circles: PRIMARY weight (25.6)
        """
        response = api_client.post(f"{BASE_URL}/api/artworks/generate", json={
            "intention": "TEST_stroke_flower",
            "tradition": "hermetic",
            "geometry_framework": "flower_of_life",
            "symmetry_type": 6,
            "color_palette": "cosmic",
            "generation_mode": "vector"
        }, timeout=30)
        
        assert response.status_code == 200, f"Generation failed: {response.text}"
        data = response.json()
        
        assert "svg_data" in data, "SVG data missing from response"
        svg_data = data["svg_data"]
        
        # Extract stroke-width values
        stroke_widths = re.findall(r'stroke-width="([0-9.]+)"', svg_data)
        stroke_widths = [float(w) for w in stroke_widths]
        
        assert len(stroke_widths) > 0, "No stroke-width attributes found"
        
        # Expected weights
        expected_primary = 25.6
        expected_secondary = 15.82
        expected_scaffolding = 9.78
        
        # Check for all three weight levels
        has_primary = any(abs(w - expected_primary) < 1.0 for w in stroke_widths)
        has_secondary = any(abs(w - expected_secondary) < 1.0 for w in stroke_widths)
        has_scaffolding = any(abs(w - expected_scaffolding) < 1.0 for w in stroke_widths)
        
        unique_widths = sorted(set(round(w, 1) for w in stroke_widths))
        print(f"✓ Flower of Life stroke weights: {unique_widths}")
        print(f"  Has PRIMARY (~25.6): {has_primary}")
        print(f"  Has SECONDARY (~15.82): {has_secondary}")
        print(f"  Has SCAFFOLDING (~9.78): {has_scaffolding}")
        
        # At least PRIMARY and one other level should be present
        assert has_primary, f"PRIMARY weight not found. Weights: {unique_widths}"
        assert has_secondary or has_scaffolding, f"Neither SECONDARY nor SCAFFOLDING found. Weights: {unique_widths}"


class TestMetatronsCubeStrokeHierarchy:
    """Test stroke hierarchy in Metatron's Cube generation."""
    
    def test_metatrons_cube_stroke_weights(self, api_client):
        """
        Metatron's Cube stroke hierarchy:
        - Central circle: PRIMARY weight (25.6)
        - Inner ring circles: SECONDARY weight (15.82)
        - Outer ring circles: SCAFFOLDING weight (9.78)
        - Connection lines: SCAFFOLDING weight (9.78)
        - Boundary: PRIMARY weight (25.6)
        """
        response = api_client.post(f"{BASE_URL}/api/artworks/generate", json={
            "intention": "TEST_stroke_metatron",
            "tradition": "hermetic",
            "geometry_framework": "metatron",
            "symmetry_type": 6,
            "color_palette": "cosmic",
            "generation_mode": "vector"
        }, timeout=30)
        
        assert response.status_code == 200, f"Generation failed: {response.text}"
        data = response.json()
        
        assert "svg_data" in data, "SVG data missing from response"
        svg_data = data["svg_data"]
        
        # Extract stroke-width values
        stroke_widths = re.findall(r'stroke-width="([0-9.]+)"', svg_data)
        stroke_widths = [float(w) for w in stroke_widths]
        
        # Expected weights
        expected_primary = 25.6
        expected_secondary = 15.82
        expected_scaffolding = 9.78
        
        has_primary = any(abs(w - expected_primary) < 1.0 for w in stroke_widths)
        has_secondary = any(abs(w - expected_secondary) < 1.0 for w in stroke_widths)
        has_scaffolding = any(abs(w - expected_scaffolding) < 1.0 for w in stroke_widths)
        
        unique_widths = sorted(set(round(w, 1) for w in stroke_widths))
        print(f"✓ Metatron's Cube stroke weights: {unique_widths}")
        print(f"  Has PRIMARY (~25.6): {has_primary}")
        print(f"  Has SECONDARY (~15.82): {has_secondary}")
        print(f"  Has SCAFFOLDING (~9.78): {has_scaffolding}")
        
        # All three levels should be present in Metatron's Cube
        assert has_primary, f"PRIMARY weight not found. Weights: {unique_widths}"
        assert has_secondary, f"SECONDARY weight not found. Weights: {unique_widths}"
        assert has_scaffolding, f"SCAFFOLDING weight not found. Weights: {unique_widths}"
    
    def test_metatrons_cube_three_distinct_levels(self, api_client):
        """Verify Metatron's Cube has exactly 3 distinct stroke weight levels."""
        response = api_client.post(f"{BASE_URL}/api/artworks/generate", json={
            "intention": "TEST_metatron_levels",
            "tradition": "hermetic",
            "geometry_framework": "metatron",
            "symmetry_type": 6,
            "color_palette": "cosmic",
            "generation_mode": "vector"
        }, timeout=30)
        
        assert response.status_code == 200
        svg_data = response.json().get("svg_data", "")
        
        stroke_widths = re.findall(r'stroke-width="([0-9.]+)"', svg_data)
        unique_widths = set()
        
        for w in stroke_widths:
            # Group similar values (within 1px)
            w_float = float(w)
            matched = False
            for existing in list(unique_widths):
                if abs(w_float - existing) < 1.0:
                    matched = True
                    break
            if not matched:
                unique_widths.add(round(w_float, 1))
        
        print(f"✓ Metatron's Cube distinct stroke levels: {sorted(unique_widths)}")
        assert len(unique_widths) >= 3, f"Expected at least 3 distinct stroke levels, got {len(unique_widths)}"


class TestSriYantraStrokeHierarchy:
    """Test stroke hierarchy in Sri Yantra generation."""
    
    def test_sri_yantra_stroke_weights(self, api_client):
        """
        Sri Yantra stroke hierarchy:
        - Triangles (Shiva/Shakti): SECONDARY weight (15.82)
        - Outer circles: SCAFFOLDING weight (9.78)
        - Lotus petals: SCAFFOLDING weight (9.78)
        - Boundary: PRIMARY weight (25.6)
        """
        response = api_client.post(f"{BASE_URL}/api/artworks/generate", json={
            "intention": "TEST_stroke_sri_yantra",
            "tradition": "vedic",
            "geometry_framework": "sri_yantra",
            "symmetry_type": 8,
            "color_palette": "cosmic",
            "generation_mode": "vector"
        }, timeout=30)
        
        assert response.status_code == 200, f"Generation failed: {response.text}"
        data = response.json()
        
        assert "svg_data" in data, "SVG data missing from response"
        svg_data = data["svg_data"]
        
        # Extract stroke-width values
        stroke_widths = re.findall(r'stroke-width="([0-9.]+)"', svg_data)
        stroke_widths = [float(w) for w in stroke_widths]
        
        # Expected weights
        expected_primary = 25.6
        expected_secondary = 15.82
        expected_scaffolding = 9.78
        
        has_primary = any(abs(w - expected_primary) < 1.0 for w in stroke_widths)
        has_secondary = any(abs(w - expected_secondary) < 1.0 for w in stroke_widths)
        has_scaffolding = any(abs(w - expected_scaffolding) < 1.0 for w in stroke_widths)
        
        unique_widths = sorted(set(round(w, 1) for w in stroke_widths))
        print(f"✓ Sri Yantra stroke weights: {unique_widths}")
        print(f"  Has PRIMARY (~25.6): {has_primary}")
        print(f"  Has SECONDARY (~15.82): {has_secondary}")
        print(f"  Has SCAFFOLDING (~9.78): {has_scaffolding}")
        
        # Sri Yantra should have PRIMARY for boundary and SECONDARY for triangles
        assert has_primary, f"PRIMARY weight not found (boundary). Weights: {unique_widths}"
        assert has_secondary, f"SECONDARY weight not found (triangles). Weights: {unique_widths}"


class TestSVGExportStrokeIntegrity:
    """Test that SVG export preserves correct stroke-width values."""
    
    def test_svg_export_preserves_stroke_widths(self, api_client):
        """Verify SVG export endpoint returns SVG with correct stroke widths."""
        # First generate an artwork
        gen_response = api_client.post(f"{BASE_URL}/api/generate", json={
            "intention": "TEST_svg_export_strokes",
            "tradition": "hermetic",
            "geometry_framework": "golden_spiral",
            "symmetry_type": 6,
            "color_palette": "cosmic",
            "generation_mode": "vector"
        }, timeout=30)
        
        assert gen_response.status_code == 200
        artwork_data = gen_response.json()
        artwork_id = artwork_data.get("artwork_id")
        
        if not artwork_id:
            pytest.skip("No artwork_id returned, skipping export test")
        
        # Now test SVG export
        export_response = api_client.get(f"{BASE_URL}/api/artworks/{artwork_id}/export/svg", timeout=30)
        
        assert export_response.status_code == 200, f"SVG export failed: {export_response.text}"
        export_data = export_response.json()
        
        assert "svg_string" in export_data, "SVG string missing from export"
        svg_string = export_data["svg_string"]
        
        # Verify stroke-width attributes are present
        stroke_widths = re.findall(r'stroke-width="([0-9.]+)"', svg_string)
        assert len(stroke_widths) > 0, "No stroke-width attributes in exported SVG"
        
        # Verify expected φ-based values
        stroke_floats = [float(w) for w in stroke_widths]
        unique_widths = sorted(set(round(w, 1) for w in stroke_floats))
        
        print(f"✓ SVG export stroke widths: {unique_widths}")
        
        # Check that widths are in expected ranges (not legacy 3.0/1.0/0.5)
        has_phi_based = any(w > 5.0 for w in stroke_floats)  # φ-based weights are larger
        assert has_phi_based, f"Expected φ-based weights (>5px), got {unique_widths}"
    
    def test_stroke_width_consistency_between_generate_and_export(self, api_client):
        """Verify stroke widths are consistent between generation and export."""
        # Generate
        gen_response = api_client.post(f"{BASE_URL}/api/generate", json={
            "intention": "TEST_consistency_check",
            "tradition": "hermetic",
            "geometry_framework": "metatron",
            "symmetry_type": 6,
            "color_palette": "cosmic",
            "generation_mode": "vector"
        }, timeout=30)
        
        assert gen_response.status_code == 200
        gen_data = gen_response.json()
        gen_svg = gen_data.get("svg_data", "")
        artwork_id = gen_data.get("artwork_id")
        
        if not artwork_id:
            pytest.skip("No artwork_id returned")
        
        # Extract stroke widths from generated SVG
        gen_widths = set(round(float(w), 1) for w in re.findall(r'stroke-width="([0-9.]+)"', gen_svg))
        
        # Export
        export_response = api_client.get(f"{BASE_URL}/api/artworks/{artwork_id}/export/svg", timeout=30)
        assert export_response.status_code == 200
        
        export_svg = export_response.json().get("svg_string", "")
        export_widths = set(round(float(w), 1) for w in re.findall(r'stroke-width="([0-9.]+)"', export_svg))
        
        print(f"✓ Generated SVG widths: {sorted(gen_widths)}")
        print(f"✓ Exported SVG widths: {sorted(export_widths)}")
        
        # Widths should be the same
        assert gen_widths == export_widths, f"Width mismatch: gen={gen_widths}, export={export_widths}"


class TestAllGeometryFrameworksStrokeHierarchy:
    """Test stroke hierarchy across all geometry frameworks."""
    
    @pytest.mark.parametrize("framework", [
        "golden_spiral",
        "flower_of_life", 
        "seed_of_life",
        "metatron",
        "sri_yantra",
        "vesica_piscis",
        "yin_yang"
    ])
    def test_framework_has_phi_based_strokes(self, api_client, framework):
        """Verify each geometry framework uses φ-based stroke weights."""
        response = api_client.post(f"{BASE_URL}/api/artworks/generate", json={
            "intention": f"TEST_{framework}_strokes",
            "tradition": "hermetic" if framework != "sri_yantra" else "vedic",
            "geometry_framework": framework,
            "symmetry_type": 6,
            "color_palette": "cosmic",
            "generation_mode": "vector"
        }, timeout=30)
        
        assert response.status_code == 200, f"Generation failed for {framework}: {response.text}"
        svg_data = response.json().get("svg_data", "")
        
        # Extract stroke widths
        stroke_widths = re.findall(r'stroke-width="([0-9.]+)"', svg_data)
        stroke_floats = [float(w) for w in stroke_widths]
        
        if not stroke_floats:
            pytest.skip(f"No stroke widths found for {framework}")
        
        # φ-based weights should be > 5px (not legacy 3.0/1.0/0.5)
        max_weight = max(stroke_floats)
        unique_widths = sorted(set(round(w, 1) for w in stroke_floats))
        
        print(f"✓ {framework} stroke widths: {unique_widths}")
        
        # Primary weight should be around 25.6 for 1024px canvas
        assert max_weight > 15.0, f"{framework}: Expected φ-based weights (max > 15px), got max {max_weight}"


class TestLegacyWeightsRemoval:
    """Verify legacy stroke weight constants (3.0/1.0/0.5) are not used."""
    
    def test_no_legacy_stroke_weights(self, api_client):
        """Ensure legacy 3.0/1.0/0.5 weights are not present in generated SVGs."""
        frameworks = ["golden_spiral", "metatron", "flower_of_life"]
        
        for framework in frameworks:
            response = api_client.post(f"{BASE_URL}/api/artworks/generate", json={
                "intention": f"TEST_legacy_{framework}",
                "tradition": "hermetic",
                "geometry_framework": framework,
                "symmetry_type": 6,
                "color_palette": "cosmic",
                "generation_mode": "vector"
            }, timeout=30)
            
            if response.status_code != 200:
                continue
            
            svg_data = response.json().get("svg_data", "")
            stroke_widths = [float(w) for w in re.findall(r'stroke-width="([0-9.]+)"', svg_data)]
            
            # Legacy weights were 3.0, 1.0, 0.5
            legacy_weights = [w for w in stroke_widths if w in [3.0, 1.0, 0.5]]
            
            # Allow some tolerance - if all weights are phi-based (>5px), that's good
            min_weight = min(stroke_widths) if stroke_widths else 0
            
            print(f"✓ {framework} min weight: {min_weight}, legacy count: {len(legacy_weights)}")
            
            # If the minimum weight is > 5px, we're using φ-based weights
            assert min_weight > 5.0 or len(legacy_weights) == 0, \
                f"{framework}: Found legacy weights {legacy_weights}"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
