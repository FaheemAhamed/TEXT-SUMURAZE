import requests
import sys
import json
from datetime import datetime

class SummarizationAPITester:
    def __init__(self, base_url="https://summarysuite.preview.emergentagent.com"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details=""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
        
        result = {
            "test_name": name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        self.test_results.append(result)
        
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"{status} - {name}")
        if details:
            print(f"   Details: {details}")

    def test_root_endpoint(self):
        """Test the root API endpoint"""
        try:
            response = requests.get(f"{self.base_url}/api/", timeout=10)
            success = response.status_code == 200
            details = f"Status: {response.status_code}, Response: {response.json() if success else response.text}"
            self.log_test("Root API Endpoint", success, details)
            return success
        except Exception as e:
            self.log_test("Root API Endpoint", False, f"Exception: {str(e)}")
            return False

    def test_summarize_valid_text(self):
        """Test summarization with valid text"""
        test_text = "Artificial intelligence (AI) is intelligence demonstrated by machines, in contrast to the natural intelligence displayed by humans and animals. Leading AI textbooks define the field as the study of 'intelligent agents': any device that perceives its environment and takes actions that maximize its chance of successfully achieving its goals. Colloquially, the term 'artificial intelligence' is often used to describe machines that mimic 'cognitive' functions that humans associate with the human mind, such as 'learning' and 'problem solving'."
        
        try:
            response = requests.post(
                f"{self.base_url}/api/summarize",
                json={"text": test_text},
                headers={"Content-Type": "application/json"},
                timeout=60  # Longer timeout for AI processing
            )
            
            success = response.status_code == 200
            if success:
                data = response.json()
                summaries = data.get("summaries", [])
                
                # Check if we got summaries from all 3 models
                expected_models = ["BART", "T5", "PEGASUS"]
                found_models = [s.get("model_name") for s in summaries]
                
                model_check = all(model in found_models for model in expected_models)
                
                # Check if summaries have content or errors
                summary_details = []
                for summary in summaries:
                    model_name = summary.get("model_name", "Unknown")
                    if summary.get("error"):
                        summary_details.append(f"{model_name}: ERROR - {summary['error']}")
                    elif summary.get("summary"):
                        summary_details.append(f"{model_name}: SUCCESS - {len(summary['summary'])} chars")
                    else:
                        summary_details.append(f"{model_name}: NO CONTENT")
                
                details = f"Models found: {len(summaries)}/3, All expected models: {model_check}, Details: {'; '.join(summary_details)}"
                self.log_test("Summarize Valid Text", success and len(summaries) == 3, details)
                return success and len(summaries) == 3
            else:
                self.log_test("Summarize Valid Text", False, f"Status: {response.status_code}, Response: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Summarize Valid Text", False, f"Exception: {str(e)}")
            return False

    def test_summarize_short_text(self):
        """Test summarization with text that's too short (should fail)"""
        short_text = "Hi there"  # Less than 10 characters
        
        try:
            response = requests.post(
                f"{self.base_url}/api/summarize",
                json={"text": short_text},
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            # Should return 400 Bad Request
            success = response.status_code == 400
            details = f"Status: {response.status_code}, Response: {response.json() if response.status_code == 400 else response.text}"
            self.log_test("Summarize Short Text (Error Handling)", success, details)
            return success
            
        except Exception as e:
            self.log_test("Summarize Short Text (Error Handling)", False, f"Exception: {str(e)}")
            return False

    def test_summarize_empty_text(self):
        """Test summarization with empty text (should fail)"""
        try:
            response = requests.post(
                f"{self.base_url}/api/summarize",
                json={"text": ""},
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            # Should return 400 Bad Request
            success = response.status_code == 400
            details = f"Status: {response.status_code}, Response: {response.json() if response.status_code == 400 else response.text}"
            self.log_test("Summarize Empty Text (Error Handling)", success, details)
            return success
            
        except Exception as e:
            self.log_test("Summarize Empty Text (Error Handling)", False, f"Exception: {str(e)}")
            return False

    def test_summarize_no_body(self):
        """Test summarization with no request body (should fail)"""
        try:
            response = requests.post(
                f"{self.base_url}/api/summarize",
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            # Should return 422 Unprocessable Entity
            success = response.status_code == 422
            details = f"Status: {response.status_code}, Response: {response.text}"
            self.log_test("Summarize No Body (Error Handling)", success, details)
            return success
            
        except Exception as e:
            self.log_test("Summarize No Body (Error Handling)", False, f"Exception: {str(e)}")
            return False

    def test_contact_valid_submission(self):
        """Test contact form submission with valid data"""
        contact_data = {
            "name": "Test User",
            "email": "test@example.com",
            "message": "This is a test message for the contact form."
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/api/contact",
                json=contact_data,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            success = response.status_code == 200
            if success:
                data = response.json()
                success_field = data.get("success", False)
                message = data.get("message", "")
                details = f"Status: {response.status_code}, Success: {success_field}, Message: {message}"
                self.log_test("Contact Form Valid Submission", success and success_field, details)
                return success and success_field
            else:
                details = f"Status: {response.status_code}, Response: {response.text}"
                self.log_test("Contact Form Valid Submission", False, details)
                return False
                
        except Exception as e:
            self.log_test("Contact Form Valid Submission", False, f"Exception: {str(e)}")
            return False

    def test_contact_missing_fields(self):
        """Test contact form with missing required fields (should fail)"""
        contact_data = {
            "name": "Test User",
            "email": "",  # Missing email
            "message": "Test message"
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/api/contact",
                json=contact_data,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            # Should return 422 for validation error
            success = response.status_code == 422
            details = f"Status: {response.status_code}, Response: {response.text}"
            self.log_test("Contact Form Missing Fields (Error Handling)", success, details)
            return success
            
        except Exception as e:
            self.log_test("Contact Form Missing Fields (Error Handling)", False, f"Exception: {str(e)}")
            return False

    def run_all_tests(self):
        """Run all backend tests"""
        print("🚀 Starting Backend API Tests for Text Summarization App")
        print(f"Testing against: {self.base_url}")
        print("=" * 60)
        
        # Test basic connectivity first
        if not self.test_root_endpoint():
            print("❌ Root endpoint failed - stopping tests")
            return False
        
        # Test main functionality
        self.test_summarize_valid_text()
        self.test_contact_valid_submission()
        
        # Test error handling
        self.test_summarize_short_text()
        self.test_summarize_empty_text()
        self.test_summarize_no_body()
        self.test_contact_missing_fields()
        
        # Print summary
        print("\n" + "=" * 60)
        print(f"📊 Backend Test Results: {self.tests_passed}/{self.tests_run} tests passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All backend tests passed!")
            return True
        else:
            print("⚠️  Some backend tests failed. Check details above.")
            return False

def main():
    tester = SummarizationAPITester()
    success = tester.run_all_tests()
    
    # Save detailed results
    with open("/app/backend_test_results.json", "w") as f:
        json.dump({
            "summary": {
                "total_tests": tester.tests_run,
                "passed_tests": tester.tests_passed,
                "success_rate": f"{(tester.tests_passed/tester.tests_run)*100:.1f}%" if tester.tests_run > 0 else "0%",
                "timestamp": datetime.now().isoformat()
            },
            "detailed_results": tester.test_results
        }, f, indent=2)
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())