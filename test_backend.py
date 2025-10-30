#!/usr/bin/env python3
import requests
import json

def test_backend():
    base_url = "http://127.0.0.1:5000"
    
    print("🧪 Testing HashMedical Backend...")
    
    # Test 1: Check if server is running
    try:
        response = requests.get(f"{base_url}/api/products/")
        print(f"✅ Server is running - Status: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("❌ Server is not running. Please start the backend first.")
        return
    
    # Test 2: Test admin login
    login_data = {
        "email": "admin@hashmedical.com",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f"{base_url}/api/admin/login", 
                               headers={"Content-Type": "application/json"},
                               data=json.dumps(login_data))
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Admin login successful")
            print(f"   Token: {data['access_token'][:20]}...")
            return data['access_token']
        else:
            print(f"❌ Admin login failed - Status: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ Login error: {e}")
    
    return None

if __name__ == "__main__":
    test_backend()