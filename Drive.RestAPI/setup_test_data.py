#!/usr/bin/env python3

import requests
import json
import sys
import argparse
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

TEST_EMAIL = "test777@gmail.com"
TEST_PASSWORD = "Test123456"

def create_csharp_user(base_url):
    print(f"Creating C# user at {base_url}...")
    try:
        if "localhost:5221" in base_url or "localhost:5180" in base_url:
            base_url = base_url.replace("http://localhost:5221", "https://localhost:7225")
            base_url = base_url.replace("http://localhost:5180", "https://localhost:7189")

        login_url = f"{base_url}/api/auth/login"
        response = requests.post(
            login_url,
            json={"email": TEST_EMAIL, "password": TEST_PASSWORD},
            timeout=5
        )
        if response.status_code == 200:
            print(f"  [OK] User already exists")
            return response.json().get("accessToken") or response.json().get("token")

        register_url = f"{base_url}/api/auth/register"
        register_data = {
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD,
            "firstName": "Test",
            "lastName": "User"
        }
        response = requests.post(register_url, json=register_data, timeout=10, verify=False)
        if response.status_code in [200, 201]:
            print(f"  [OK] User created")
            response = requests.post(login_url, json={"email": TEST_EMAIL, "password": TEST_PASSWORD}, timeout=5)
            if response.status_code == 200:
                return response.json().get("accessToken") or response.json().get("token")
    except Exception as e:
        print(f"  [ERROR] Error: {e}")
    return None

def create_django_user(base_url):
    print(f"Creating Django user at {base_url}...")
    try:
        login_url = f"{base_url}/api/auth/login/"
        response = requests.post(
            login_url,
            json={
                "email": TEST_EMAIL,
                "password": TEST_PASSWORD,
                "device_id": "test"
            },
            timeout=5
        )
        if response.status_code == 200:
            print(f"  [OK] User already exists")
            return response.json().get("access_token")

        register_url = f"{base_url}/api/auth/register/"
        register_data = {
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD,
            "first_name": "Test",
            "last_name": "User"
        }
        response = requests.post(register_url, json=register_data, timeout=10, verify=False)
        if response.status_code in [200, 201]:
            print(f"  [OK] User created")
            response = requests.post(login_url, json={
                "email": TEST_EMAIL,
                "password": TEST_PASSWORD,
                "device_id": "test"
            }, timeout=5)
            if response.status_code == 200:
                return response.json().get("access_token")
    except Exception as e:
        print(f"  [ERROR] Error: {e}")
    return None

def create_vehicles(base_url, token, api_type="rest"):
    print(f"Creating vehicles at {base_url}...")

    vehicles = [
        {"make": "Toyota", "model": "Camry", "year": 2020, "licensePlate": "TEST001"},
        {"make": "Honda", "model": "Accord", "year": 2021, "licensePlate": "TEST002"},
        {"make": "Ford", "model": "Fusion", "year": 2019, "licensePlate": "TEST003"},
        {"make": "BMW", "model": "320i", "year": 2022, "licensePlate": "TEST004"},
        {"make": "Mercedes", "model": "C-Class", "year": 2021, "licensePlate": "TEST005"},
    ]

    headers = {"Authorization": f"Bearer {token}"} if token else {}
    created_count = 0

    for vehicle in vehicles:
        try:
            if api_type.lower() == "rest":
                endpoint = f"{base_url}/api/vehicles"
                if "8000" in base_url or "8001" in base_url:
                    endpoint = f"{base_url}/api/vehicles/"
                elif "7225" in base_url or "7189" in base_url:
                    endpoint = f"{base_url}/api/vehicles"
                response = requests.post(endpoint, json=vehicle, headers=headers, timeout=10, verify=False)
            else:
                mutation = f"""
                mutation {{
                    createVehicle(input: {{
                        make: "{vehicle['make']}"
                        model: "{vehicle['model']}"
                        year: {vehicle['year']}
                        licensePlate: "{vehicle['licensePlate']}"
                    }}) {{
                        id
                        make
                        model
                    }}
                }}
                """
                endpoint = f"{base_url}/graphql"
                if "8001" in base_url or "8000" in base_url:
                    endpoint = f"{base_url}/graphql/"
                response = requests.post(
                    endpoint,
                    json={"query": mutation},
                    headers={**headers, "Content-Type": "application/json"},
                    timeout=5
                )

            if response.status_code in [200, 201]:
                created_count += 1
        except Exception as e:
            print(f"  ✗ Error creating vehicle {vehicle['make']}: {e}")

    print(f"  [OK] Created {created_count}/{len(vehicles)} vehicles")
    return created_count

def create_profile(base_url, token, api_type="rest"):
    print(f"Checking/updating profile at {base_url}...")

    profile_data = {
        "phoneNumber": "+1234567890",
        "country": "USA",
        "language": "en",
        "photoUrl": "https://example.com/photo.jpg",
        "registrationCompleted": True
    }

    headers = {"Authorization": f"Bearer {token}"} if token else {}

    try:
        if api_type.lower() == "rest":
            if "8000" in base_url or "8001" in base_url:
                endpoint = f"{base_url}/api/profile/me/"
                get_response = requests.get(endpoint, headers=headers, timeout=10, verify=False)
                if get_response.status_code == 200:
                    print(f"  [OK] Profile already exists")
                    return True
                response = requests.post(endpoint, json=profile_data, headers=headers, timeout=10, verify=False)
            else:
                endpoint = f"{base_url}/api/profile/me"
                get_response = requests.get(endpoint, headers=headers, timeout=10, verify=False)
                if get_response.status_code == 200:
                    print(f"  [OK] Profile already exists")
                    return True
                response = requests.post(endpoint, json=profile_data, headers=headers, timeout=10, verify=False)
        else:
            query = """
            query {
                me {
                    profile {
                        id
                        phoneNumber
                        country
                    }
                }
            }
            """
            endpoint = f"{base_url}/graphql"
            if "8001" in base_url or "8000" in base_url:
                endpoint = f"{base_url}/graphql/"
            get_response = requests.post(
                endpoint,
                json={"query": query},
                headers={**headers, "Content-Type": "application/json"},
                timeout=10,
                verify=False
            )
            if get_response.status_code == 200 and "errors" not in get_response.json():
                print(f"  [OK] Profile already exists")
                return True

            mutation = f"""
            mutation {{
                updateProfile(input: {{
                    phoneNumber: "{profile_data['phoneNumber']}"
                    country: "{profile_data['country']}"
                    language: "{profile_data['language']}"
                    photoUrl: "{profile_data['photoUrl']}"
                    registrationCompleted: {str(profile_data['registrationCompleted']).lower()}
                }}) {{
                    id
                    phoneNumber
                    country
                }}
            }}
            """
            response = requests.post(
                endpoint,
                json={"query": mutation},
                headers={**headers, "Content-Type": "application/json"},
                timeout=10,
                verify=False
            )

        if response.status_code in [200, 201]:
            print(f"  [OK] Profile created/updated")
            return True
        else:
            print(f"  [INFO] Profile may already exist or endpoint not available (status {response.status_code})")
            print(f"        Profile data may be auto-created or managed separately")
            return False
    except Exception as e:
        print(f"  [INFO] Profile endpoint not accessible: {e}")
        print(f"        Profile may be auto-created or managed separately")
        return False

def main():
    parser = argparse.ArgumentParser(description="Setup test data for scenarios 1 and 2")
    parser.add_argument("--csharp-rest", type=str, help="C# REST API base URL (e.g., http://localhost:5221)")
    parser.add_argument("--csharp-graphql", type=str, help="C# GraphQL API base URL (e.g., http://localhost:5180)")
    parser.add_argument("--django-rest", type=str, help="Django REST API base URL (e.g., http://localhost:8000)")
    parser.add_argument("--django-graphql", type=str, help="Django GraphQL API base URL (e.g., http://localhost:8001)")

    args = parser.parse_args()

    print("=" * 60)
    print("Setting up test data for Scenarios 1 and 2")
    print("=" * 60)
    print(f"Test User: {TEST_EMAIL}")
    print()

    if args.csharp_rest:
        token = create_csharp_user(args.csharp_rest)
        if token:
            create_vehicles(args.csharp_rest, token, "rest")
            create_profile(args.csharp_rest, token, "rest")

    if args.csharp_graphql:
        token = create_csharp_user(args.csharp_graphql.replace("/graphql", ""))
        if token:
            create_vehicles(args.csharp_graphql, token, "graphql")
            create_profile(args.csharp_graphql, token, "graphql")

    if args.django_rest:
        token = create_django_user(args.django_rest)
        if token:
            create_vehicles(args.django_rest, token, "rest")
            create_profile(args.django_rest, token, "rest")

    if args.django_graphql:
        token = create_django_user(args.django_graphql.replace("/graphql", ""))
        if token:
            create_vehicles(args.django_graphql, token, "graphql")
            create_profile(args.django_graphql, token, "graphql")

    print()
    print("=" * 60)
    print("Setup complete!")
    print("=" * 60)

if __name__ == "__main__":
    main()
