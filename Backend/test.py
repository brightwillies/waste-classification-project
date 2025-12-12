import requests
import json

# Test 1: Home endpoint
print("Testing home endpoint...")
response = requests.get("http://localhost:5000/")
print(f"Status: {response.status_code}")
print(f"Response: {response.text[:100]}...")

# Test 2: Prediction endpoint (if you have an image)
try:
    files = {'file': open('test.jpg', 'rb')}
    print("\nTesting prediction endpoint...")
    response = requests.post("http://localhost:5000/predict", files=files)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
except FileNotFoundError:
    print("\nNo test image found. Testing with dummy data...")
    # Test with invalid file
    response = requests.post("http://localhost:5000/predict")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")