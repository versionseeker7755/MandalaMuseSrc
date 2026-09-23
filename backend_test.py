import requests
import sys
import json
from datetime import datetime
import uuid

class MandalaMuse_API_Tester:
    def __init__(self, base_url="https://sacred-geometry-9.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_base = f"{base_url}/api"
        self.token = None
        self.user_id = None
        self.tests_run = 0
        self.tests_passed = 0
        
        # Generate unique test data
        self.test_email = f"test_{uuid.uuid4().hex[:8]}@mandala-test.com"
        self.test_password = "TestPassword123!"
        self.test_name = f"Test User {uuid.uuid4().hex[:6]}"

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.api_base}/{endpoint}" if not endpoint.startswith('http') else endpoint
        test_headers = {'Content-Type': 'application/json'}
        if headers:
            test_headers.update(headers)
        if self.token:
            test_headers['Authorization'] = f'Bearer {self.token}'

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers)
            elif method == 'DELETE':
                response = requests.delete(url, headers=test_headers)

            print(f"   Status: {response.status_code}")
            
            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed")
                try:
                    return True, response.json() if response.content else {}
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                    return False, error_data
                except:
                    print(f"   Error: {response.text}")
                    return False, {}

        except Exception as e:
            print(f"❌ Failed - Network Error: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test API root endpoint"""
        return self.run_test("Root API", "GET", "", 200)

    def test_register(self):
        """Test user registration"""
        data = {
            "name": self.test_name,
            "email": self.test_email,
            "password": self.test_password
        }
        success, response = self.run_test("User Registration", "POST", "auth/register", 200, data)
        
        if success and 'access_token' in response and 'user' in response:
            self.token = response['access_token']
            self.user_id = response['user']['user_id']
            print(f"   ✓ Token acquired: {self.token[:20]}...")
            print(f"   ✓ User ID: {self.user_id}")
            return True
        return False

    def test_login(self):
        """Test user login with created user"""
        data = {
            "email": self.test_email,
            "password": self.test_password
        }
        success, response = self.run_test("User Login", "POST", "auth/login", 200, data)
        
        if success and 'access_token' in response:
            # Update token in case it's different
            self.token = response['access_token']
            print(f"   ✓ Login successful, token updated")
            return True
        return False

    def test_auth_me(self):
        """Test getting current user info"""
        success, response = self.run_test("Get Current User", "GET", "auth/me", 200)
        
        if success and 'user_id' in response:
            print(f"   ✓ User info retrieved: {response.get('name', 'Unknown')}")
            print(f"   ✓ Credits: {response.get('credits', 0)}")
            return True
        return False

    def test_artworks_list(self):
        """Test getting user's artworks (should be empty for new user)"""
        success, response = self.run_test("List Artworks", "GET", "artworks", 200)
        
        if success and isinstance(response, list):
            print(f"   ✓ Artworks retrieved: {len(response)} items")
            return True
        return False

    def test_presets_list(self):
        """Test getting user's presets (should be empty for new user)"""
        success, response = self.run_test("List Presets", "GET", "presets", 200)
        
        if success and isinstance(response, list):
            print(f"   ✓ Presets retrieved: {len(response)} items")
            return True
        return False

    def test_stripe_checkout(self):
        """Test Stripe checkout creation"""
        data = {
            "package_id": "starter",
            "origin_url": self.base_url
        }
        success, response = self.run_test("Create Stripe Checkout", "POST", "payments/checkout", 200, data)
        
        if success and 'url' in response and 'session_id' in response:
            print(f"   ✓ Checkout created: {response['session_id']}")
            return True
        return False

    def test_invalid_auth(self):
        """Test endpoint with invalid auth"""
        old_token = self.token
        self.token = "invalid_token"
        success, _ = self.run_test("Invalid Auth Test", "GET", "auth/me", 401)
        self.token = old_token  # Restore valid token
        return success

    def run_all_tests(self):
        """Run all tests in sequence"""
        print("🚀 Starting MandalaMuse API Tests")
        print(f"Testing against: {self.base_url}")
        print("=" * 50)
        
        # Basic connectivity
        if not self.test_root_endpoint():
            print("\n❌ Root endpoint failed - stopping tests")
            return self.get_results()
        
        # Authentication flow
        if not self.test_register():
            print("\n❌ Registration failed - stopping tests")
            return self.get_results()
        
        if not self.test_login():
            print("\n❌ Login failed - continuing with registration token")
        
        if not self.test_auth_me():
            print("\n❌ Auth/me failed - authentication issues")
            return self.get_results()
        
        # Protected endpoints
        self.test_artworks_list()
        self.test_presets_list()
        self.test_stripe_checkout()
        
        # Security test
        self.test_invalid_auth()
        
        return self.get_results()

    def get_results(self):
        """Get test results summary"""
        print("\n" + "=" * 50)
        print(f"📊 Test Results: {self.tests_passed}/{self.tests_run} passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All tests passed!")
            return 0
        else:
            print(f"⚠️  {self.tests_run - self.tests_passed} tests failed")
            return 1

def main():
    tester = MandalaMuse_API_Tester()
    return tester.run_all_tests()

if __name__ == "__main__":
    sys.exit(main())