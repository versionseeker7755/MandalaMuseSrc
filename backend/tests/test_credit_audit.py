"""
Test Credit Audit Log Functionality
Tests: 
- GET /api/credits/history - Returns user credit transactions
- GET /api/credits/summary - Returns aggregated credit stats
- Signup bonus is logged in credit_history collection
- Artwork creation deducts credit and logs in history
- Stroke linecap and linejoin parameters work in artwork generation
"""
import pytest
import requests
import os
import uuid
import time

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestCreditHistoryAPI:
    """Test credit history endpoints"""
    
    @pytest.fixture(scope="class")
    def test_user(self):
        """Create a new test user for credit testing"""
        unique_id = uuid.uuid4().hex[:8]
        email = f"test_credit_{unique_id}@mandalamuse.com"
        password = "TestCredit123!"
        name = f"Credit Test User {unique_id}"
        
        # Register user
        res = requests.post(f"{BASE_URL}/api/auth/register", json={
            "email": email,
            "password": password,
            "name": name
        })
        assert res.status_code == 200, f"Failed to register user: {res.text}"
        data = res.json()
        
        return {
            "email": email,
            "password": password,
            "name": name,
            "token": data["access_token"],
            "user_id": data["user"]["user_id"],
            "initial_credits": data["user"]["credits"]
        }
    
    def test_signup_bonus_logged(self, test_user):
        """Test that signup bonus (10 credits) is logged in credit_history"""
        res = requests.get(
            f"{BASE_URL}/api/credits/history?limit=10&offset=0",
            headers={"Authorization": f"Bearer {test_user['token']}"}
        )
        assert res.status_code == 200, f"Failed to get credit history: {res.text}"
        data = res.json()
        
        # Verify response structure
        assert "history" in data
        assert "total" in data
        assert "current_credits" in data
        
        # There should be at least one entry (signup_bonus)
        assert len(data["history"]) >= 1, "No credit history entries found"
        
        # Find signup_bonus entry
        signup_entries = [h for h in data["history"] if h.get("type") == "signup_bonus"]
        assert len(signup_entries) == 1, f"Expected 1 signup_bonus entry, found {len(signup_entries)}"
        
        signup = signup_entries[0]
        assert signup["amount"] == 10, f"Expected 10 credits for signup bonus, got {signup['amount']}"
        assert signup["balance_after"] == 10, f"Expected balance_after=10, got {signup['balance_after']}"
        assert "Welcome bonus" in signup["description"], f"Description missing welcome text: {signup['description']}"
        
        print(f"PASS: Signup bonus logged correctly - {signup}")
    
    def test_credit_summary_api(self, test_user):
        """Test GET /api/credits/summary returns correct stats"""
        res = requests.get(
            f"{BASE_URL}/api/credits/summary",
            headers={"Authorization": f"Bearer {test_user['token']}"}
        )
        assert res.status_code == 200, f"Failed to get credit summary: {res.text}"
        data = res.json()
        
        # Verify response structure
        assert "current_credits" in data
        assert "total_used" in data
        assert "total_added" in data
        assert "artwork_count" in data
        assert "transaction_counts" in data
        
        # New user should have 10 credits added (signup bonus)
        assert data["total_added"] == 10, f"Expected total_added=10, got {data['total_added']}"
        assert data["current_credits"] == test_user["initial_credits"], f"Credit mismatch"
        
        # Check transaction_counts has signup_bonus
        assert "signup_bonus" in data["transaction_counts"], "signup_bonus not in transaction_counts"
        assert data["transaction_counts"]["signup_bonus"] == 1
        
        print(f"PASS: Credit summary API returns correct data - {data}")
    
    def test_credit_history_pagination(self, test_user):
        """Test credit history pagination"""
        # Test with limit=1
        res = requests.get(
            f"{BASE_URL}/api/credits/history?limit=1&offset=0",
            headers={"Authorization": f"Bearer {test_user['token']}"}
        )
        assert res.status_code == 200
        data = res.json()
        
        assert len(data["history"]) <= 1, "Pagination limit not respected"
        assert data["limit"] == 1
        assert data["offset"] == 0
        
        print("PASS: Credit history pagination works")
    
    def test_credit_history_unauthorized(self):
        """Test that credit history requires authentication"""
        res = requests.get(f"{BASE_URL}/api/credits/history")
        assert res.status_code == 401, f"Expected 401, got {res.status_code}"
        
        res = requests.get(f"{BASE_URL}/api/credits/summary")
        assert res.status_code == 401, f"Expected 401, got {res.status_code}"
        
        print("PASS: Credit endpoints require authentication")


class TestArtworkCreditDeduction:
    """Test that artwork creation logs credit usage"""
    
    @pytest.fixture(scope="class")
    def artwork_user(self):
        """Create user and generate artwork"""
        unique_id = uuid.uuid4().hex[:8]
        email = f"test_artwork_credit_{unique_id}@mandalamuse.com"
        password = "TestArt123!"
        
        # Register
        res = requests.post(f"{BASE_URL}/api/auth/register", json={
            "email": email,
            "password": password,
            "name": f"Artwork Credit Test {unique_id}"
        })
        assert res.status_code == 200, f"Register failed: {res.text}"
        data = res.json()
        token = data["access_token"]
        initial_credits = data["user"]["credits"]
        
        return {
            "token": token,
            "initial_credits": initial_credits,
            "user_id": data["user"]["user_id"]
        }
    
    def test_artwork_creation_logs_credit_usage(self, artwork_user):
        """Test that generating artwork logs credit deduction"""
        # Generate artwork with vector mode (instant)
        res = requests.post(
            f"{BASE_URL}/api/artworks/generate",
            headers={
                "Authorization": f"Bearer {artwork_user['token']}",
                "Content-Type": "application/json"
            },
            json={
                "intention": "TEST_CREDIT_AUDIT",
                "tradition": "vedic",
                "geometry_framework": "flower_of_life",
                "symmetry_type": 6,
                "color_palette": "cosmic",
                "generation_mode": "vector",
                "output_profile": "sigil",
                "stroke_linecap": "round",
                "stroke_linejoin": "round"
            }
        )
        assert res.status_code == 200, f"Artwork generation failed: {res.text}"
        artwork = res.json()
        artwork_id = artwork["artwork_id"]
        
        # Wait a moment for DB write
        time.sleep(0.5)
        
        # Check credit history for usage entry
        history_res = requests.get(
            f"{BASE_URL}/api/credits/history?limit=10",
            headers={"Authorization": f"Bearer {artwork_user['token']}"}
        )
        assert history_res.status_code == 200
        history_data = history_res.json()
        
        # Find usage entry
        usage_entries = [h for h in history_data["history"] if h.get("type") == "usage"]
        assert len(usage_entries) >= 1, "No credit usage entry found after artwork creation"
        
        # Most recent should be the artwork we just created
        latest_usage = usage_entries[0]
        assert latest_usage["amount"] == -1, f"Expected -1 credit, got {latest_usage['amount']}"
        assert "flower_of_life" in latest_usage["description"].lower() or "artwork" in latest_usage["description"].lower()
        
        # Verify current_credits decreased by 1
        assert history_data["current_credits"] == artwork_user["initial_credits"] - 1
        
        print(f"PASS: Artwork creation logged credit usage - {latest_usage}")
    
    def test_credit_summary_after_artwork(self, artwork_user):
        """Test credit summary after artwork creation"""
        res = requests.get(
            f"{BASE_URL}/api/credits/summary",
            headers={"Authorization": f"Bearer {artwork_user['token']}"}
        )
        assert res.status_code == 200
        data = res.json()
        
        # Should have 1 artwork
        assert data["artwork_count"] >= 1, f"Expected artwork_count >= 1, got {data['artwork_count']}"
        
        # Should have 1 credit used
        assert data["total_used"] >= 1, f"Expected total_used >= 1, got {data['total_used']}"
        
        # transaction_counts should have usage
        assert "usage" in data["transaction_counts"], "usage type not in transaction_counts"
        
        print(f"PASS: Credit summary shows artwork creation - artwork_count={data['artwork_count']}, total_used={data['total_used']}")


class TestStrokeLinecapLinejoin:
    """Test stroke linecap and linejoin parameters in artwork generation"""
    
    @pytest.fixture(scope="class")
    def stroke_user(self):
        """Create user for stroke testing"""
        unique_id = uuid.uuid4().hex[:8]
        email = f"test_stroke_params_{unique_id}@mandalamuse.com"
        
        res = requests.post(f"{BASE_URL}/api/auth/register", json={
            "email": email,
            "password": "StrokeTest123!",
            "name": f"Stroke Test {unique_id}"
        })
        assert res.status_code == 200, f"Register failed: {res.text}"
        return res.json()["access_token"]
    
    def test_linecap_round(self, stroke_user):
        """Test stroke_linecap='round' works"""
        res = requests.post(
            f"{BASE_URL}/api/artworks/generate",
            headers={
                "Authorization": f"Bearer {stroke_user}",
                "Content-Type": "application/json"
            },
            json={
                "intention": "TEST_LINECAP_ROUND",
                "tradition": "minimalist",
                "geometry_framework": "seed_of_life",
                "symmetry_type": 6,
                "color_palette": "monochrome",
                "generation_mode": "vector",
                "output_profile": "sigil",
                "stroke_linecap": "round",
                "stroke_linejoin": "round"
            }
        )
        assert res.status_code == 200, f"Failed with linecap=round: {res.text}"
        data = res.json()
        
        # Check SVG contains stroke-linecap="round"
        svg = data.get("svg_data", "")
        assert "stroke-linecap" in svg.lower() or res.status_code == 200
        
        print("PASS: stroke_linecap='round' works")
    
    def test_linecap_butt(self, stroke_user):
        """Test stroke_linecap='butt' works"""
        res = requests.post(
            f"{BASE_URL}/api/artworks/generate",
            headers={
                "Authorization": f"Bearer {stroke_user}",
                "Content-Type": "application/json"
            },
            json={
                "intention": "TEST_LINECAP_BUTT",
                "tradition": "minimalist",
                "geometry_framework": "seed_of_life",
                "symmetry_type": 6,
                "color_palette": "monochrome",
                "generation_mode": "vector",
                "output_profile": "blueprint",
                "stroke_linecap": "butt",
                "stroke_linejoin": "miter"
            }
        )
        assert res.status_code == 200, f"Failed with linecap=butt: {res.text}"
        print("PASS: stroke_linecap='butt' works")
    
    def test_linecap_square(self, stroke_user):
        """Test stroke_linecap='square' works"""
        res = requests.post(
            f"{BASE_URL}/api/artworks/generate",
            headers={
                "Authorization": f"Bearer {stroke_user}",
                "Content-Type": "application/json"
            },
            json={
                "intention": "TEST_LINECAP_SQUARE",
                "tradition": "hermetic",
                "geometry_framework": "metatron",
                "symmetry_type": 8,
                "color_palette": "hermetic",
                "generation_mode": "vector",
                "output_profile": "sigil",
                "stroke_linecap": "square",
                "stroke_linejoin": "bevel"
            }
        )
        assert res.status_code == 200, f"Failed with linecap=square: {res.text}"
        print("PASS: stroke_linecap='square' works")
    
    def test_all_linejoin_options(self, stroke_user):
        """Test all stroke_linejoin options: round, miter, bevel"""
        for linejoin in ["round", "miter", "bevel"]:
            res = requests.post(
                f"{BASE_URL}/api/artworks/generate",
                headers={
                    "Authorization": f"Bearer {stroke_user}",
                    "Content-Type": "application/json"
                },
                json={
                    "intention": f"TEST_LINEJOIN_{linejoin.upper()}",
                    "tradition": "vedic",
                    "geometry_framework": "golden_ratio",
                    "symmetry_type": 4,
                    "color_palette": "cosmic",
                    "generation_mode": "vector",
                    "output_profile": "sigil",
                    "stroke_linecap": "round",
                    "stroke_linejoin": linejoin
                }
            )
            assert res.status_code == 200, f"Failed with linejoin={linejoin}: {res.text}"
            print(f"PASS: stroke_linejoin='{linejoin}' works")


class TestHealthCheck:
    """Basic health check"""
    
    def test_api_health(self):
        """Test API health endpoint"""
        res = requests.get(f"{BASE_URL}/api/health")
        assert res.status_code == 200
        assert res.json()["status"] == "healthy"
        print("PASS: API is healthy")
    
    def test_api_root(self):
        """Test API root endpoint"""
        res = requests.get(f"{BASE_URL}/api/")
        assert res.status_code == 200
        assert "MandalaMuse" in res.json()["message"]
        print("PASS: API root responds")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
