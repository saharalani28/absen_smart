"""
test_api.py
Script untuk testing API endpoints
"""

import requests
import json
import base64

API_URL = "http://localhost:5000/api"

def test_health():
    """Test health check"""
    print("\n=== Testing Health Check ===")
    response = requests.get("http://localhost:5000/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")

def test_login():
    """Test login"""
    print("\n=== Testing Login ===")
    
    data = {
        "username": "dosen",
        "password": "dosen123"
    }
    
    response = requests.post(f"{API_URL}/auth/login", json=data)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Success: {result['success']}")
        print(f"User: {result['user']['nama']}")
        print(f"Token: {result['token'][:50]}...")
        return result['token']
    else:
        print(f"Error: {response.json()}")
        return None

def test_dashboard_stats(token):
    """Test dashboard stats"""
    print("\n=== Testing Dashboard Stats ===")
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    response = requests.get(f"{API_URL}/attendance/dashboard-stats", headers=headers)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Total Mahasiswa: {result['stats']['total_mahasiswa']}")
        print(f"Hadir Hari Ini: {result['stats']['hadir_hari_ini']}")
        print(f"Session Active: {result['stats']['session_active']}")
    else:
        print(f"Error: {response.json()}")

def test_check_model(token):
    """Test check model status"""
    print("\n=== Testing Check Model ===")
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    response = requests.get(f"{API_URL}/face/check-model", headers=headers)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Model Trained: {result['status']['is_trained']}")
        print(f"Model Exists: {result['status']['model_exists']}")
    else:
        print(f"Error: {response.json()}")

def main():
    """Main test function"""
    print("=" * 60)
    print("BACKEND API TESTING")
    print("=" * 60)
    
    # Test health
    test_health()
    
    # Test login
    token = test_login()
    
    if token:
        # Test dengan token
        test_dashboard_stats(token)
        test_check_model(token)
    
    print("\n" + "=" * 60)
    print("TESTING COMPLETED")
    print("=" * 60)

if __name__ == "__main__":
    main()
