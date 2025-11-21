import requests
import time
import sys

def verify_system():
    print("Verifying AI Healthcare Assistant...")
    base_url = "http://localhost:8002"
    
    # 1. Check API Health
    print("\n1. Checking API Health...")
    try:
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            print("API is online!")
        else:
            print(f"API returned status {response.status_code}")
            return
    except requests.exceptions.ConnectionError:
        print("Could not connect to API. Is it running?")
        return

    # 2. Authentication
    print("\n2. Authenticating...")
    email = "test_user@example.com"
    password = "testpassword123"
    token = None

    # Try to login first
    login_data = {"username": email, "password": password}
    response = requests.post(f"{base_url}/api/v1/auth/login", data=login_data)
    
    if response.status_code == 200:
        print("Login successful!")
        token = response.json()["access_token"]
    else:
        # Register if login fails
        print("User not found, registering...")
        register_data = {
            "email": email,
            "password": password,
            "full_name": "Test User"
        }
        response = requests.post(f"{base_url}/api/v1/auth/register", json=register_data)
        if response.status_code == 200:
            print("Registration successful!")
            # Login again
            response = requests.post(f"{base_url}/api/v1/auth/login", data=login_data)
            if response.status_code == 200:
                token = response.json()["access_token"]
            else:
                print(f"Login failed after registration: {response.text}")
                return
        else:
            print(f"Registration failed: {response.text}")
            return

    if not token:
        print("Authentication failed.")
        return

    # 3. Test Diagnosis (BioBERT)
    print("\n3. Testing Symptom Diagnosis (BioBERT)...")
    payload = {
        "symptoms": "I have a severe throbbing headache on one side of my head with nausea and sensitivity to light.",
        "history": "None",
        "name": "Test Patient",
        "age": 30,
        "gender": "Male",
        "chief_problem": "Headache"
    }
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.post(f"{base_url}/api/v1/diagnosis/predict", json=payload, headers=headers)
        if response.status_code == 200:
            result = response.json()
            print("Diagnosis successful!")
            print(f"   - Condition: {result['diagnosis']}")
            print(f"   - Confidence: {result['confidence']}")
            print(f"   - Specialty: {result['speciality']}")
        else:
            print(f"Diagnosis failed: {response.text}")
    except Exception as e:
        print(f"Error testing diagnosis: {e}")

    print("\nVerification Complete!")

if __name__ == "__main__":
    verify_system()
