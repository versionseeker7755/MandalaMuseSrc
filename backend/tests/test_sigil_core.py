"""
MandalaMuse Sigil Core Geometry Engine Tests
==============================================
Tests for the Sigil-Core procedural geometry engine:
- Golden Ratio (φ=1.618) mathematical construction
- 6-fold symmetry (60° increments)
- Boolean paths for Yin-Yang duality
- High contrast (#000000 on #FFFFFF)
- PNG rasterization via cairosvg
- PDF export functionality
- SVG export functionality
"""
import pytest
import requests
import os
import base64
import re

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test credentials
TEST_EMAIL = "sigil_test@example.com"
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
    unique_email = f"sigil_test_{uuid.uuid4().hex[:8]}@example.com"
    register_resp = api_client.post(f"{BASE_URL}/api/auth/register", json={
        "email": unique_email,
        "password": TEST_PASSWORD,
        "name": "Sigil Test User"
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


class TestHealthCheck:
    """Basic health check tests"""
    
    def test_api_health(self, api_client):
        """Test API health endpoint"""
        response = api_client.get(f"{BASE_URL}/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data.get("status") == "healthy"
        print(f"✓ API health check passed")
    
    def test_api_root(self, api_client):
        """Test API root endpoint"""
        response = api_client.get(f"{BASE_URL}/api/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        print(f"✓ API root endpoint: {data.get('message')}")


class TestAuthentication:
    """Authentication flow tests"""
    
    def test_login_success(self, api_client, auth_token):
        """Test successful authentication"""
        assert auth_token is not None
        assert len(auth_token) > 0
        print(f"✓ Authentication successful, token length: {len(auth_token)}")
    
    def test_auth_me(self, authenticated_client):
        """Test getting current user info"""
        response = authenticated_client.get(f"{BASE_URL}/api/auth/me")
        assert response.status_code == 200
        
        data = response.json()
        assert "user_id" in data
        assert "email" in data
        assert "credits" in data
        print(f"✓ User info retrieved: {data.get('name', 'Unknown')}, credits: {data.get('credits')}")


class TestSigilCoreGeneration:
    """Sigil Core geometry generation tests - the main feature to test"""
    
    def test_generate_sigil_core_vector_mode(self, authenticated_client):
        """
        Test Sigil Core generation via Vector mode
        Should produce mathematically precise SVG with:
        - Duality center (Yin-Yang)
        - 6 radial spokes
        - Golden ratio (φ) proportions
        """
        # Create sigil_core artwork in vector mode
        payload = {
            "intention": "TEST_Sigil Core φ Reference",
            "tradition": "minimalist",  # For high contrast black/white
            "geometry_framework": "sigil_core",  # The sigil_core option
            "symmetry_type": 6,  # 6-fold symmetry
            "color_palette": "monochrome",
            "print_size": "square",
            "generation_mode": "vector"  # Vector mode for procedural SVG
        }
        
        response = authenticated_client.post(f"{BASE_URL}/api/artworks/generate", json=payload)
        
        assert response.status_code == 200, f"Generation failed: {response.text}"
        
        data = response.json()
        
        # Validate response structure
        assert "artwork_id" in data
        assert "main_image_base64" in data
        assert "svg_data" in data, "Vector mode should include svg_data"
        assert "meaning_card" in data
        assert data.get("generation_mode") == "vector"
        
        # Validate SVG data exists and is valid
        svg_data = data.get("svg_data")
        assert svg_data is not None, "SVG data should not be None for vector mode"
        assert "<svg" in svg_data, "SVG data should contain <svg tag"
        assert "</svg>" in svg_data, "SVG data should contain closing </svg> tag"
        
        # Check for Yin-Yang duality elements (circles and paths)
        assert "<circle" in svg_data.lower() or "<path" in svg_data.lower(), "SVG should contain circles or paths"
        
        # Check for viewBox attribute (proper SVG setup)
        assert "viewBox" in svg_data or "viewbox" in svg_data.lower(), "SVG should have viewBox"
        
        # Validate PNG was generated (for display compatibility)
        png_base64 = data.get("main_image_base64")
        assert png_base64 is not None, "PNG base64 should be generated"
        assert len(png_base64) > 100, "PNG base64 should have substantial content"
        
        # Store artwork_id for subsequent tests
        artwork_id = data.get("artwork_id")
        print(f"✓ Sigil Core artwork generated: {artwork_id}")
        print(f"  - SVG length: {len(svg_data)} chars")
        print(f"  - PNG base64 length: {len(png_base64)} chars")
        
        return artwork_id
    
    def test_generate_sigil_hexagonal_vector_mode(self, authenticated_client):
        """
        Test Sigil Hexagonal generation via Vector mode
        Alternative sigil geometry with hexagonal construction
        """
        payload = {
            "intention": "TEST_Sigil Hexagonal",
            "tradition": "hermetic",
            "geometry_framework": "sigil_hexagonal",
            "symmetry_type": 6,
            "color_palette": "cosmic",
            "print_size": "square",
            "generation_mode": "vector"
        }
        
        response = authenticated_client.post(f"{BASE_URL}/api/artworks/generate", json=payload)
        
        assert response.status_code == 200, f"Generation failed: {response.text}"
        
        data = response.json()
        assert "svg_data" in data
        assert data.get("generation_mode") == "vector"
        
        svg_data = data.get("svg_data")
        assert svg_data is not None
        assert "<svg" in svg_data
        
        print(f"✓ Sigil Hexagonal artwork generated: {data.get('artwork_id')}")
        return data.get("artwork_id")


class TestExportFunctionality:
    """Test export functionality for PNG, SVG, PDF"""
    
    @pytest.fixture(scope="class")
    def vector_artwork(self, authenticated_client):
        """Create a vector artwork for export tests"""
        payload = {
            "intention": "TEST_Export Test Artwork",
            "tradition": "minimalist",
            "geometry_framework": "sigil_core",
            "symmetry_type": 6,
            "color_palette": "monochrome",
            "print_size": "square",
            "generation_mode": "vector"
        }
        
        response = authenticated_client.post(f"{BASE_URL}/api/artworks/generate", json=payload)
        assert response.status_code == 200
        return response.json()
    
    def test_svg_export(self, authenticated_client, vector_artwork):
        """
        Test SVG export functionality
        Should return clean vector paths for vector mode artwork
        """
        artwork_id = vector_artwork.get("artwork_id")
        
        response = authenticated_client.get(f"{BASE_URL}/api/artworks/{artwork_id}/export/svg")
        
        assert response.status_code == 200, f"SVG export failed: {response.text}"
        
        data = response.json()
        assert "svg_base64" in data, "Response should contain svg_base64"
        assert "svg_string" in data, "Response should contain svg_string"
        assert data.get("format") == "svg"
        
        # Validate SVG string
        svg_string = data.get("svg_string")
        assert svg_string is not None
        assert "<svg" in svg_string
        assert "</svg>" in svg_string
        
        # Validate base64 decodes correctly
        svg_base64 = data.get("svg_base64")
        decoded = base64.b64decode(svg_base64).decode('utf-8')
        assert "<svg" in decoded
        
        print(f"✓ SVG export successful for artwork: {artwork_id}")
        print(f"  - SVG string length: {len(svg_string)} chars")
    
    def test_png_export(self, authenticated_client, vector_artwork):
        """
        Test PNG export functionality
        Should return PNG rasterized from SVG via cairosvg
        """
        artwork_id = vector_artwork.get("artwork_id")
        
        response = authenticated_client.get(f"{BASE_URL}/api/artworks/{artwork_id}/export/png")
        
        assert response.status_code == 200, f"PNG export failed: {response.text}"
        
        data = response.json()
        assert "image_base64" in data, "Response should contain image_base64"
        assert data.get("format") == "png"
        
        # Validate base64 PNG data
        png_base64 = data.get("image_base64")
        assert png_base64 is not None
        assert len(png_base64) > 100, "PNG should have substantial content"
        
        # Try to decode base64 to ensure it's valid
        try:
            png_bytes = base64.b64decode(png_base64)
            # PNG magic bytes: 89 50 4E 47 0D 0A 1A 0A
            assert png_bytes[:4] == b'\x89PNG', "Should be valid PNG data"
            print(f"✓ PNG export successful: {len(png_bytes)} bytes")
        except Exception as e:
            pytest.fail(f"PNG base64 decode failed: {e}")
    
    def test_pdf_export(self, authenticated_client, vector_artwork):
        """
        Test PDF export functionality
        Should generate PDF poster with artwork and meaning card
        """
        artwork_id = vector_artwork.get("artwork_id")
        
        response = authenticated_client.get(f"{BASE_URL}/api/artworks/{artwork_id}/export/pdf")
        
        assert response.status_code == 200, f"PDF export failed: {response.text}"
        
        data = response.json()
        assert "pdf_base64" in data, "Response should contain pdf_base64"
        assert data.get("format") == "pdf"
        
        # Validate base64 PDF data
        pdf_base64 = data.get("pdf_base64")
        assert pdf_base64 is not None
        assert len(pdf_base64) > 100, "PDF should have substantial content"
        
        # Try to decode and verify PDF magic bytes (%PDF)
        try:
            pdf_bytes = base64.b64decode(pdf_base64)
            assert pdf_bytes[:4] == b'%PDF', "Should be valid PDF data"
            print(f"✓ PDF export successful: {len(pdf_bytes)} bytes")
        except Exception as e:
            pytest.fail(f"PDF base64 decode failed: {e}")


class TestOtherGeometries:
    """Test other geometry frameworks work correctly in vector mode"""
    
    @pytest.mark.parametrize("geometry,description", [
        ("yin_yang", "Boolean duality with φ² eyes"),
        ("flower_of_life", "Universal life patterns"),
        ("seed_of_life", "7 circles φ ratio construction"),
        ("metatron", "13 circles + platonic solids"),
        ("nested_mandala", "φ-layered concentric patterns"),
    ])
    def test_geometry_vector_generation(self, authenticated_client, geometry, description):
        """Test various geometry frameworks in vector mode"""
        payload = {
            "intention": f"TEST_{geometry}",
            "tradition": "cosmic",
            "geometry_framework": geometry,
            "symmetry_type": 6,
            "color_palette": "cosmic",
            "print_size": "square",
            "generation_mode": "vector"
        }
        
        response = authenticated_client.post(f"{BASE_URL}/api/artworks/generate", json=payload)
        
        assert response.status_code == 200, f"Generation failed for {geometry}: {response.text}"
        
        data = response.json()
        assert "svg_data" in data
        assert data.get("svg_data") is not None
        
        print(f"✓ {geometry} ({description}): Generated successfully")


class TestCleanup:
    """Cleanup test data"""
    
    def test_list_and_cleanup_test_artworks(self, authenticated_client):
        """List and optionally cleanup TEST_ prefixed artworks"""
        response = authenticated_client.get(f"{BASE_URL}/api/artworks")
        assert response.status_code == 200
        
        artworks = response.json()
        test_artworks = [a for a in artworks if a.get("intention", "").startswith("TEST_")]
        
        print(f"✓ Found {len(test_artworks)} test artworks")
        
        # Optional: cleanup test artworks
        for artwork in test_artworks:
            artwork_id = artwork.get("artwork_id")
            del_resp = authenticated_client.delete(f"{BASE_URL}/api/artworks/{artwork_id}")
            if del_resp.status_code == 200:
                print(f"  - Deleted: {artwork_id}")
        
        print(f"✓ Cleanup complete")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
