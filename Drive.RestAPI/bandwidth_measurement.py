#!/usr/bin/env python3

import requests
import json
import argparse
import sys
from datetime import datetime
import urllib3


urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


TEST_EMAIL = "test777@gmail.com"
TEST_PASSWORD = "Test123456"

NUM_REQUESTS = 20

def get_token(base_url, api_type="csharp", is_graphql=False):
    try:
        if is_graphql:
            if api_type.lower() == "django":
                mutation = f"""
                mutation {{
                    login(email: "{TEST_EMAIL}", password: "{TEST_PASSWORD}") {{
                        token
                    }}
                }}
                """
                login_url = f"{base_url}/graphql/"
                response = requests.post(
                    login_url,
                    json={"query": mutation},
                    headers={"Content-Type": "application/json"},
                    timeout=10,
                    verify=False
                )
                if response.status_code == 200:
                    data = response.json()
                    if "errors" not in data:
                        return data.get("data", {}).get("login", {}).get("token")
            elif api_type.lower() == "nodejs":
                mutation = f"""
                mutation {{
                    apiAuthLoginCreate(loginInput: {{ email: "{TEST_EMAIL}", password: "{TEST_PASSWORD}" }}) {{
                        accessToken
                    }}
                }}
                """
                login_url = f"{base_url}/graphql"
                response = requests.post(
                    login_url,
                    json={"query": mutation},
                    headers={"Content-Type": "application/json"},
                    timeout=10,
                    verify=False
                )
                if response.status_code == 200:
                    data = response.json()
                    if "errors" not in data:
                        return data.get("data", {}).get("apiAuthLoginCreate", {}).get("accessToken")
            else:
                mutation = f"""
                mutation {{
                    login(input: {{ email: "{TEST_EMAIL}", password: "{TEST_PASSWORD}", deviceId: "test" }}) {{
                        accessToken
                    }}
                }}
                """
                login_url = f"{base_url}/graphql"
                response = requests.post(
                    login_url,
                    json={"query": mutation},
                    headers={"Content-Type": "application/json"},
                    timeout=10,
                    verify=False
                )
                if response.status_code == 200:
                    data = response.json()
                    if "errors" not in data:
                        return data.get("data", {}).get("login", {}).get("accessToken")
        else:
            if api_type.lower() == "django":
                login_url = f"{base_url}/api/auth/login/"
                login_data = {
                    "email": TEST_EMAIL,
                    "password": TEST_PASSWORD,
                    "device_id": "test"
                }
                response = requests.post(login_url, json=login_data, timeout=10, verify=False)
                if response.status_code == 200:
                    return response.json().get("access_token")
            else:
                login_url = f"{base_url}/api/auth/login"
                login_data = {"email": TEST_EMAIL, "password": TEST_PASSWORD}
                response = requests.post(login_url, json=login_data, timeout=10, verify=False)
                if response.status_code == 200:
                    data = response.json()
                    return data.get("accessToken") or data.get("token")
    except Exception as e:
        pass
    return None

def measure_rest_bandwidth(base_url, token, api_type, field_selection):
    headers = {"Authorization": f"Bearer {token}"}

    if api_type.lower() == "django":
        endpoint = f"{base_url}/api/vehicles/"
    else:
        endpoint = f"{base_url}/api/vehicles"

    payload_sizes = []

    for i in range(NUM_REQUESTS):
        try:
            response = requests.get(endpoint, headers=headers, timeout=10, verify=False)
            if response.status_code == 200:
                request_size = len(json.dumps({}).encode('utf-8'))
                response_size = len(response.content)
                total_size = request_size + response_size
                payload_sizes.append(total_size)
        except:
            pass

    if payload_sizes:
        return {
            "median": sorted(payload_sizes)[len(payload_sizes) // 2],
            "average": sum(payload_sizes) / len(payload_sizes),
            "min": min(payload_sizes),
            "max": max(payload_sizes)
        }
    return None

def measure_graphql_bandwidth(base_url, token, api_type, field_selection):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    endpoint = f"{base_url}/graphql" if api_type.lower() != "django" else f"{base_url}/graphql/"

    if api_type.lower() == "django":
        if field_selection == "make_model":
            query = """
            {
                allVehicles {
                    make
                    model
                }
            }
            """
        elif field_selection == "make_model_year":
            query = """
            {
                allVehicles {
                    make
                    model
                    year
                }
            }
            """
        else:
            query = """
            {
                allVehicles {
                    id
                    make
                    model
                    year
                    licensePlate
                }
            }
            """
    elif api_type.lower() == "nodejs":
        if field_selection == "make_model":
            query = """
            {
                paginatedVehicleList {
                    results {
                        make
                        model
                    }
                }
            }
            """
        elif field_selection == "make_model_year":
            query = """
            {
                paginatedVehicleList {
                    results {
                        make
                        model
                        year
                    }
                }
            }
            """
        else:
            query = """
            {
                paginatedVehicleList {
                    results {
                        id
                        make
                        model
                        year
                        registrationNumber
                    }
                }
            }
            """
    else:
        if field_selection == "make_model":
            query = """
            {
                vehicles {
                    make
                    model
                }
            }
            """
        elif field_selection == "make_model_year":
            query = """
            {
                vehicles {
                    make
                    model
                    year
                }
            }
            """
        else:
            query = """
            {
                vehicles {
                    id
                    make
                    model
                    year
                    licensePlate
                }
            }
            """

    payload_sizes = []

    for i in range(NUM_REQUESTS):
        try:
            request_body = json.dumps({"query": query})
            request_size = len(request_body.encode('utf-8'))

            response = requests.post(endpoint, json={"query": query}, headers=headers, timeout=10, verify=False)
            if response.status_code == 200:
                response_size = len(response.content)
                total_size = request_size + response_size
                payload_sizes.append(total_size)
        except:
            pass

    if payload_sizes:
        return {
            "median": sorted(payload_sizes)[len(payload_sizes) // 2],
            "average": sum(payload_sizes) / len(payload_sizes),
            "min": min(payload_sizes),
            "max": max(payload_sizes)
        }
    return None

def measure_bandwidth(base_url, port, api_type, protocol):
    print(f"\n{'='*60}")
    print(f"Bandwidth Measurement: {api_type.upper()} {protocol} on port {port}")
    print(f"Base URL: {base_url}")
    print(f"{'='*60}\n")

    is_graphql = protocol.lower() == "graphql"

    print("Authenticating...")
    token = get_token(base_url, api_type, is_graphql)
    if not token:
        print(f"  [WARNING] Authentication failed, trying again...")
        try:
            if is_graphql and api_type.lower() == "django":
                mutation = f"""
                mutation {{
                    login(email: "{TEST_EMAIL}", password: "{TEST_PASSWORD}") {{
                        token
                    }}
                }}
                """
                login_url = f"{base_url}/graphql/"
                response = requests.post(
                    login_url,
                    json={"query": mutation},
                    headers={"Content-Type": "application/json"},
                    timeout=10,
                    verify=False
                )
                print(f"  Response status: {response.status_code}")
                print(f"  Response: {response.text[:200]}")
                if response.status_code == 200:
                    data = response.json()
                    if "errors" in data:
                        print(f"  GraphQL errors: {data.get('errors')}")
                    else:
                        token = data.get("data", {}).get("login", {}).get("token")
        except Exception as e:
            print(f"  Error: {e}")

    if not token and api_type.lower() not in ["nodejs"]:
        print("  [ERROR] Failed to authenticate")
        return None

    if token:
        print("  [OK] Authentication successful")
    else:
        print("  [OK] No authentication required")

    results = {
        "api_type": api_type,
        "api_protocol": protocol,
        "port": port,
        "base_url": base_url,
        "test_date": datetime.now().isoformat(),
        "scenarios": {}
    }

    scenarios = [
        ("make_model", "Only make, model"),
        ("make_model_year", "make, model, year"),
        ("all_fields", "All fields")
    ]

    for scenario_key, scenario_name in scenarios:
        print(f"\nMeasuring: {scenario_name}...")

        if is_graphql:
            bandwidth = measure_graphql_bandwidth(base_url, token, api_type, scenario_key)
        else:
            bandwidth = measure_rest_bandwidth(base_url, token, api_type, scenario_key)

        if bandwidth:
            results["scenarios"][scenario_key] = {
                "name": scenario_name,
                "bandwidth_bytes": bandwidth
            }
            print(f"  Median: {bandwidth['median']} bytes")
            print(f"  Average: {bandwidth['average']:.0f} bytes")

    print(f"\n{'='*60}")
    print("Results Summary")
    print(f"{'='*60}")
    for scenario_key, scenario_data in results["scenarios"].items():
        print(f"\n{scenario_data['name']}:")
        print(f"  Median: {scenario_data['bandwidth_bytes']['median']} bytes")
        print(f"  Average: {scenario_data['bandwidth_bytes']['average']:.0f} bytes")
    print(f"{'='*60}\n")

    return results

def main():
    parser = argparse.ArgumentParser(description="Bandwidth Measurement Script")
    parser.add_argument("--port", type=int, required=True, help="Port number where API is running")
    parser.add_argument("--api-type", type=str, choices=["csharp", "django", "nodejs"], default="csharp",
                      help="API type: csharp or django (default: csharp)")
    parser.add_argument("--protocol", type=str, choices=["rest", "graphql"], required=True,
                      help="Protocol: rest or graphql")
    parser.add_argument("--host", type=str, default="localhost",
                      help="Host address (default: localhost)")

    args = parser.parse_args()

    if args.host == "localhost" and args.api_type == "django":
        base_url = f"http://127.0.0.1:{args.port}"
    elif args.api_type == "csharp":
        if args.port == 5221:
            base_url = f"https://{args.host}:7225"
        elif args.port == 5180:
            base_url = f"https://{args.host}:7189"
        else:
            base_url = f"https://{args.host}:{args.port}"
    else:
        base_url = f"http://{args.host}:{args.port}"

    results = measure_bandwidth(base_url, args.port, args.api_type, args.protocol)

    if results:
        filename = f"bandwidth_{args.protocol}_port_{args.port}_{args.api_type}_results.json"
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"Results saved to: {filename}")
        return 0
    else:
        print("Measurement failed - no results to save")
        return 1

if __name__ == "__main__":
    sys.exit(main())
