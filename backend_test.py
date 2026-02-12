import requests
import sys
import json
from datetime import datetime
import uuid

class OceanPointsAPITester:
    def __init__(self, base_url="https://oceanpoints.preview.emergentagent.com"):
        self.base_url = base_url
        self.token = None
        self.user_id = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details=""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name}")
        else:
            print(f"❌ {name} - {details}")
        
        self.test_results.append({
            "test": name,
            "success": success,
            "details": details
        })

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.base_url}/api/{endpoint}"
        test_headers = {'Content-Type': 'application/json'}
        
        if self.token:
            test_headers['Authorization'] = f'Bearer {self.token}'
        if headers:
            test_headers.update(headers)

        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers, timeout=10)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=test_headers, timeout=10)
            elif method == 'DELETE':
                response = requests.delete(url, headers=test_headers, timeout=10)

            success = response.status_code == expected_status
            details = f"Status: {response.status_code}"
            
            if not success:
                details += f", Expected: {expected_status}"
                try:
                    error_data = response.json()
                    details += f", Response: {error_data}"
                except:
                    details += f", Response: {response.text[:200]}"
            
            self.log_test(name, success, details)
            
            if success:
                try:
                    return response.json()
                except:
                    return {"status": "success"}
            return None

        except Exception as e:
            self.log_test(name, False, f"Exception: {str(e)}")
            return None

    def test_user_registration(self):
        """Test user registration"""
        test_username = f"testuser_{datetime.now().strftime('%H%M%S')}"
        test_email = f"test_{datetime.now().strftime('%H%M%S')}@test.com"
        test_password = "testpass123"
        
        result = self.run_test(
            "User Registration",
            "POST",
            "auth/register",
            200,
            data={
                "username": test_username,
                "email": test_email,
                "password": test_password
            }
        )
        
        if result and 'token' in result and 'user' in result:
            self.token = result['token']
            self.user_id = result['user']['id']
            return True
        return False

    def test_user_login(self):
        """Test login with demo user"""
        result = self.run_test(
            "User Login (Demo)",
            "POST",
            "auth/login",
            200,
            data={
                "email": "demo@example.com",
                "password": "demo123456"
            }
        )
        
        if result and 'token' in result:
            self.token = result['token']
            self.user_id = result['user']['id']
            return True
        return False

    def test_auth_me(self):
        """Test get current user"""
        result = self.run_test(
            "Get Current User",
            "GET",
            "auth/me",
            200
        )
        return result is not None

    def test_get_all_fish(self):
        """Test get all fish"""
        result = self.run_test(
            "Get All Fish",
            "GET",
            "fish",
            200
        )
        
        if result and isinstance(result, list) and len(result) == 29:
            self.log_test("Fish Count Validation", True, f"Found {len(result)} fish")
            return True
        else:
            self.log_test("Fish Count Validation", False, f"Expected 29 fish, got {len(result) if result else 0}")
            return False

    def test_get_fish_by_id(self):
        """Test get specific fish"""
        result = self.run_test(
            "Get Fish by ID",
            "GET",
            "fish/fish_1",
            200
        )
        
        if result and 'name' in result and 'rarity' in result:
            return True
        return False

    def test_aquarium(self):
        """Test aquarium endpoint"""
        result = self.run_test(
            "Get Aquarium",
            "GET",
            "aquarium",
            200
        )
        
        if result and 'fish' in result and 'next_refresh' in result:
            fish_count = len(result['fish'])
            if 8 <= fish_count <= 12:
                self.log_test("Aquarium Fish Count", True, f"Found {fish_count} fish")
                return True
            else:
                self.log_test("Aquarium Fish Count", False, f"Expected 8-12 fish, got {fish_count}")
        return False

    def test_case_status(self):
        """Test case status"""
        result = self.run_test(
            "Get Case Status",
            "GET",
            "case/status",
            200
        )
        
        if result and 'spins_available' in result:
            return True
        return False

    def test_case_reel(self):
        """Test case reel generation"""
        result = self.run_test(
            "Get Case Reel",
            "GET",
            "case/reel",
            200
        )
        
        if result and 'reel' in result and len(result['reel']) == 30:
            return True
        return False

    def test_case_open(self):
        """Test case opening"""
        result = self.run_test(
            "Open Case",
            "POST",
            "case/open",
            200
        )
        
        if result and 'fish' in result and 'points_earned' in result:
            return True
        return False

    def test_add_spins(self):
        """Test admin add spins endpoint"""
        if not self.user_id:
            self.log_test("Add Spins", False, "No user_id available")
            return False
            
        result = self.run_test(
            "Add Spins (Admin)",
            "POST",
            "case/add-spins",
            200,
            data={
                "user_id": self.user_id,
                "amount": 5
            }
        )
        
        if result and 'message' in result:
            return True
        return False

    def test_leaderboard(self):
        """Test leaderboard"""
        result = self.run_test(
            "Get Leaderboard",
            "GET",
            "leaderboard",
            200
        )
        
        if result and isinstance(result, list):
            return True
        return False

    def test_user_collection(self):
        """Test user collection"""
        result = self.run_test(
            "Get User Collection",
            "GET",
            "user/collection",
            200
        )
        
        if result and 'fish' in result and 'total' in result:
            return True
        return False

    def test_invalid_endpoints(self):
        """Test error handling"""
        # Test invalid fish ID
        self.run_test(
            "Invalid Fish ID",
            "GET",
            "fish/invalid_id",
            404
        )
        
        # Test unauthorized access
        old_token = self.token
        self.token = "invalid_token"
        self.run_test(
            "Invalid Token",
            "GET",
            "auth/me",
            401
        )
        self.token = old_token

    def run_all_tests(self):
        """Run all tests"""
        print("🐠 Starting OceanPoints API Tests...")
        print(f"🌐 Testing against: {self.base_url}")
        print("=" * 50)

        # Test registration first
        if not self.test_user_registration():
            print("❌ Registration failed, trying with demo login...")
            if not self.test_user_login():
                print("❌ Both registration and demo login failed, stopping tests")
                return False

        # Run authenticated tests
        self.test_auth_me()
        self.test_get_all_fish()
        self.test_get_fish_by_id()
        self.test_aquarium()
        self.test_case_status()
        self.test_case_reel()
        
        # Add spins before testing case opening
        self.test_add_spins()
        self.test_case_open()
        
        self.test_leaderboard()
        self.test_user_collection()
        self.test_invalid_endpoints()

        # Print results
        print("\n" + "=" * 50)
        print(f"📊 Tests completed: {self.tests_passed}/{self.tests_run}")
        print(f"✅ Success rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        if self.tests_passed < self.tests_run:
            print("\n❌ Failed tests:")
            for result in self.test_results:
                if not result['success']:
                    print(f"  - {result['test']}: {result['details']}")

        return self.tests_passed == self.tests_run

def main():
    tester = OceanPointsAPITester()
    success = tester.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())