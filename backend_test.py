#!/usr/bin/env python3
"""
Backend API Testing for Stremio Atmos 4K Add-on
Tests all API endpoints with proper validation
"""
import requests
import json
import sys
from datetime import datetime
from typing import Dict, Any, List

# Use the public endpoint from frontend .env
BACKEND_URL = "https://premium-atmos-tv.preview.emergentagent.com"

class StremioAddonTester:
    def __init__(self, base_url: str = BACKEND_URL):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []
        self.session = requests.Session()
        self.session.timeout = 30

    def log_test(self, name: str, success: bool, details: str = ""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name}")
        else:
            print(f"❌ {name} - {details}")
            self.failed_tests.append({"test": name, "details": details})

    def test_api_endpoint(self, endpoint: str, expected_status: int = 200, 
                         method: str = "GET", data: Dict = None, 
                         validate_json: bool = True) -> Dict[str, Any]:
        """Generic API endpoint tester"""
        url = f"{self.base_url}/api{endpoint}"
        
        try:
            if method == "GET":
                response = self.session.get(url)
            elif method == "POST":
                response = self.session.post(url, json=data)
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            # Check status code
            if response.status_code != expected_status:
                return {
                    "success": False,
                    "error": f"Expected status {expected_status}, got {response.status_code}",
                    "response": response.text[:500]
                }
            
            # Check CORS headers
            cors_headers = {
                'Access-Control-Allow-Origin': response.headers.get('Access-Control-Allow-Origin'),
                'Access-Control-Allow-Headers': response.headers.get('Access-Control-Allow-Headers')
            }
            
            if not cors_headers['Access-Control-Allow-Origin']:
                return {
                    "success": False,
                    "error": "Missing CORS Access-Control-Allow-Origin header",
                    "cors_headers": cors_headers
                }
            
            # Parse JSON if expected
            json_data = None
            if validate_json:
                try:
                    json_data = response.json()
                except json.JSONDecodeError as e:
                    return {
                        "success": False,
                        "error": f"Invalid JSON response: {e}",
                        "response": response.text[:500]
                    }
            
            return {
                "success": True,
                "status_code": response.status_code,
                "json": json_data,
                "headers": dict(response.headers),
                "cors_headers": cors_headers
            }
            
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": f"Request failed: {e}",
                "exception": str(type(e).__name__)
            }

    def test_manifest(self):
        """Test GET /api/manifest.json"""
        print("\n🔍 Testing Stremio Manifest...")
        
        result = self.test_api_endpoint("/manifest.json")
        
        if not result["success"]:
            self.log_test("Manifest endpoint", False, result["error"])
            return
        
        manifest = result["json"]
        
        # Validate required manifest fields
        required_fields = ["id", "name", "version", "resources", "types", "idPrefixes"]
        missing_fields = [field for field in required_fields if field not in manifest]
        
        if missing_fields:
            self.log_test("Manifest structure", False, f"Missing fields: {missing_fields}")
            return
        
        # Validate specific values
        if manifest.get("id") != "com.emergent.atmos4k":
            self.log_test("Manifest ID", False, f"Expected 'com.emergent.atmos4k', got '{manifest.get('id')}'")
            return
        
        if "stream" not in manifest.get("resources", []):
            self.log_test("Manifest resources", False, f"Missing 'stream' in resources: {manifest.get('resources')}")
            return
        
        if not all(t in manifest.get("types", []) for t in ["movie", "series"]):
            self.log_test("Manifest types", False, f"Missing movie/series in types: {manifest.get('types')}")
            return
        
        if "tt" not in manifest.get("idPrefixes", []):
            self.log_test("Manifest idPrefixes", False, f"Missing 'tt' in idPrefixes: {manifest.get('idPrefixes')}")
            return
        
        self.log_test("Manifest endpoint", True)
        self.log_test("Manifest structure", True)
        self.log_test("CORS headers on manifest", True)

    def test_stream_endpoints(self):
        """Test stream endpoints for movies and series"""
        print("\n🔍 Testing Stream Endpoints...")
        
        # Test movie stream
        movie_result = self.test_api_endpoint("/stream/movie/tt15239678.json")
        
        if not movie_result["success"]:
            self.log_test("Movie stream endpoint", False, movie_result["error"])
        else:
            movie_data = movie_result["json"]
            if "streams" not in movie_data:
                self.log_test("Movie stream format", False, "Missing 'streams' key in response")
            elif not isinstance(movie_data["streams"], list):
                self.log_test("Movie stream format", False, "'streams' should be an array")
            else:
                self.log_test("Movie stream endpoint", True)
                self.log_test("Movie stream format", True)
                print(f"   📊 Movie streams returned: {len(movie_data['streams'])}")
        
        # Test series stream
        series_result = self.test_api_endpoint("/stream/series/tt0944947:3:5.json")
        
        if not series_result["success"]:
            self.log_test("Series stream endpoint", False, series_result["error"])
        else:
            series_data = series_result["json"]
            if "streams" not in series_data:
                self.log_test("Series stream format", False, "Missing 'streams' key in response")
            elif not isinstance(series_data["streams"], list):
                self.log_test("Series stream format", False, "'streams' should be an array")
            else:
                self.log_test("Series stream endpoint", True)
                self.log_test("Series stream format", True)
                print(f"   📊 Series streams returned: {len(series_data['streams'])}")

    def test_health_endpoint(self):
        """Test GET /api/health"""
        print("\n🔍 Testing Health Endpoint...")
        
        result = self.test_api_endpoint("/health")
        
        if not result["success"]:
            self.log_test("Health endpoint", False, result["error"])
            return
        
        health = result["json"]
        
        # Validate health structure
        required_fields = ["status", "services", "addon"]
        missing_fields = [field for field in required_fields if field not in health]
        
        if missing_fields:
            self.log_test("Health structure", False, f"Missing fields: {missing_fields}")
            return
        
        # Check services
        services = health.get("services", {})
        if "realdebrid" not in services or "torrentio" not in services:
            self.log_test("Health services", False, f"Missing realdebrid/torrentio in services: {list(services.keys())}")
            return
        
        # Check addon info
        addon = health.get("addon", {})
        if not addon.get("name") or not addon.get("version"):
            self.log_test("Health addon info", False, f"Missing addon name/version: {addon}")
            return
        
        self.log_test("Health endpoint", True)
        self.log_test("Health structure", True)
        
        # Log service statuses
        rd_status = services.get("realdebrid", {}).get("status", "unknown")
        torrentio_status = services.get("torrentio", {}).get("status", "unknown")
        print(f"   📊 Real-Debrid: {rd_status}")
        print(f"   📊 Torrentio: {torrentio_status}")

    def test_configure_endpoint(self):
        """Test GET /api/configure"""
        print("\n🔍 Testing Configure Endpoint...")
        
        result = self.test_api_endpoint("/configure", validate_json=False)
        
        if not result["success"]:
            self.log_test("Configure endpoint", False, result["error"])
            return
        
        # Check content type
        content_type = result["headers"].get("content-type", "")
        if "text/html" not in content_type:
            self.log_test("Configure content type", False, f"Expected HTML, got: {content_type}")
            return
        
        self.log_test("Configure endpoint", True)
        self.log_test("Configure content type", True)

    def test_stats_endpoint(self):
        """Test GET /api/stats"""
        print("\n🔍 Testing Stats Endpoint...")
        
        result = self.test_api_endpoint("/stats")
        
        if not result["success"]:
            self.log_test("Stats endpoint", False, result["error"])
            return
        
        stats = result["json"]
        
        # Validate stats structure
        if "total_requests" not in stats:
            self.log_test("Stats structure", False, "Missing 'total_requests' field")
            return
        
        if not isinstance(stats.get("total_requests"), int):
            self.log_test("Stats types", False, "'total_requests' should be integer")
            return
        
        self.log_test("Stats endpoint", True)
        self.log_test("Stats structure", True)
        print(f"   📊 Total requests: {stats.get('total_requests', 0)}")

    def test_root_endpoint(self):
        """Test GET /api/"""
        print("\n🔍 Testing Root API Endpoint...")
        
        result = self.test_api_endpoint("/")
        
        if not result["success"]:
            self.log_test("Root API endpoint", False, result["error"])
            return
        
        root_data = result["json"]
        
        # Validate root structure
        expected_fields = ["addon", "version", "manifest"]
        missing_fields = [field for field in expected_fields if field not in root_data]
        
        if missing_fields:
            self.log_test("Root API structure", False, f"Missing fields: {missing_fields}")
            return
        
        if root_data.get("manifest") != "/api/manifest.json":
            self.log_test("Root manifest URL", False, f"Expected '/api/manifest.json', got '{root_data.get('manifest')}'")
            return
        
        self.log_test("Root API endpoint", True)
        self.log_test("Root API structure", True)

    def test_invalid_endpoints(self):
        """Test invalid endpoints return proper errors"""
        print("\n🔍 Testing Invalid Endpoints...")
        
        # Test invalid stream type
        result = self.test_api_endpoint("/stream/invalid/tt123456.json", expected_status=200)
        if result["success"]:
            data = result["json"]
            if data.get("streams") == []:
                self.log_test("Invalid stream type handling", True)
            else:
                self.log_test("Invalid stream type handling", False, "Should return empty streams array")
        else:
            self.log_test("Invalid stream type handling", False, result["error"])

    def run_all_tests(self):
        """Run all backend tests"""
        print(f"🚀 Starting Stremio Add-on Backend Tests")
        print(f"📍 Testing endpoint: {self.base_url}")
        print("=" * 60)
        
        # Run all test methods
        self.test_manifest()
        self.test_stream_endpoints()
        self.test_health_endpoint()
        self.test_configure_endpoint()
        self.test_stats_endpoint()
        self.test_root_endpoint()
        self.test_invalid_endpoints()
        
        # Print summary
        print("\n" + "=" * 60)
        print(f"📊 Test Summary: {self.tests_passed}/{self.tests_run} passed")
        
        if self.failed_tests:
            print("\n❌ Failed Tests:")
            for failure in self.failed_tests:
                print(f"   • {failure['test']}: {failure['details']}")
        
        return self.tests_passed == self.tests_run

def main():
    """Main test runner"""
    tester = StremioAddonTester()
    success = tester.run_all_tests()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()