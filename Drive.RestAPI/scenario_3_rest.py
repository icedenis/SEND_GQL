#!/usr/bin/env python3

import requests
import time
import statistics
import json
import argparse
import sys
from datetime import datetime
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

TEST_EMAIL = "test777@gmail.com"
TEST_PASSWORD = "Test123456"

NUM_REQUESTS = 20

def get_token(base_url, api_type="csharp"):
    try:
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
        print(f"  [ERROR] Authentication error: {e}")
    return None

def test_create_operation(base_url, token, api_type="csharp"):
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    response_times = []

    if api_type.lower() == "django":
        endpoint = f"{base_url}/api/vehicles/"
    else:
        endpoint = f"{base_url}/api/vehicles"

    for i in range(NUM_REQUESTS):
        try:
            vehicle_data = {
                "make": f"TestMake{i}",
                "model": f"TestModel{i}",
                "year": 2020 + (i % 5),
                "registration_number": f"TEST-{i:04d}-{int(time.time())}"
            }

            start_time = time.time()
            response = requests.post(endpoint, json=vehicle_data, headers=headers, timeout=10, verify=False)
            elapsed = (time.time() - start_time) * 1000

            if response.status_code in [200, 201]:
                response_times.append(elapsed)
                created_id = response.json().get("id") or response.json().get("data", {}).get("id")
                if created_id:
                    if api_type.lower() == "django":
                        delete_url = f"{base_url}/api/vehicles/{created_id}/"
                    else:
                        delete_url = f"{base_url}/api/vehicles/{created_id}"
                    requests.delete(delete_url, headers=headers, timeout=5, verify=False)
            else:
                error_msg = response.text[:200] if response.text else "No error message"
                print(f"    Create {i+1}: FAILED (Status: {response.status_code}) - {error_msg}")
        except Exception as e:
            print(f"    Create {i+1}: ERROR - {e}")

    return response_times

def test_update_operation(base_url, token, api_type="csharp"):
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    response_times = []

    if api_type.lower() == "django":
        vehicles_url = f"{base_url}/api/vehicles/"
    else:
        vehicles_url = f"{base_url}/api/vehicles"

    get_response = requests.get(vehicles_url, headers=headers, timeout=10, verify=False)
    if get_response.status_code != 200:
        print("  [ERROR] Could not fetch vehicles for update test")
        return []

    vehicles = get_response.json()
    if isinstance(vehicles, dict):
        vehicles_list = vehicles.get("results", vehicles.get("data", []))
    else:
        vehicles_list = vehicles if isinstance(vehicles, list) else []

    if not vehicles_list:
        print("  [ERROR] No vehicles found for update test")
        return []

    vehicle = vehicles_list[0]
    vehicle_id = vehicle.get("id")
    if not vehicle_id:
        print("  [ERROR] No vehicle ID found")
        return []

    existing_registration = vehicle.get("registration_number", f"UPD-{vehicle_id}")

    for i in range(NUM_REQUESTS):
        try:
            if api_type.lower() == "django":
                update_url = f"{base_url}/api/vehicles/{vehicle_id}/"
            else:
                update_url = f"{base_url}/api/vehicles/{vehicle_id}"

            update_data = {
                "make": f"UpdatedMake{i}",
                "model": f"UpdatedModel{i}",
                "year": 2021 + (i % 5)
            }

            if api_type.lower() == "django":
                update_data["registration_number"] = existing_registration

            start_time = time.time()
            response = requests.put(update_url, json=update_data, headers=headers, timeout=10, verify=False)
            elapsed = (time.time() - start_time) * 1000

            if response.status_code in [200, 204]:
                response_times.append(elapsed)
            else:
                error_msg = response.text[:200] if response.text else "No error message"
                print(f"    Update {i+1}: FAILED (Status: {response.status_code}) - {error_msg}")
        except Exception as e:
            print(f"    Update {i+1}: ERROR - {e}")

    return response_times

def test_delete_operation(base_url, token, api_type="csharp"):
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    response_times = []

    for i in range(NUM_REQUESTS):
        try:
            if api_type.lower() == "django":
                create_url = f"{base_url}/api/vehicles/"
            else:
                create_url = f"{base_url}/api/vehicles"

            vehicle_data = {
                "make": f"DeleteMake{i}",
                "model": f"DeleteModel{i}",
                "year": 2020,
                "registration_number": f"DEL-{i:04d}-{int(time.time())}"
            }

            create_response = requests.post(create_url, json=vehicle_data, headers=headers, timeout=10, verify=False)
            if create_response.status_code not in [200, 201]:
                error_msg = create_response.text[:200] if create_response.text else "No error message"
                print(f"    Delete {i+1}: Could not create vehicle for deletion (Status: {create_response.status_code}) - {error_msg}")
                continue

            created_id = create_response.json().get("id") or create_response.json().get("data", {}).get("id")
            if not created_id:
                print(f"    Delete {i+1}: Could not get created vehicle ID")
                continue

            if api_type.lower() == "django":
                delete_url = f"{base_url}/api/vehicles/{created_id}/"
            else:
                delete_url = f"{base_url}/api/vehicles/{created_id}"

            start_time = time.time()
            response = requests.delete(delete_url, headers=headers, timeout=10, verify=False)
            elapsed = (time.time() - start_time) * 1000

            if response.status_code in [200, 204, 404]:
                response_times.append(elapsed)
            else:
                print(f"    Delete {i+1}: FAILED (Status: {response.status_code})")
        except Exception as e:
            print(f"    Delete {i+1}: ERROR - {e}")

    return response_times

def test_rest_api(base_url, port, api_type="csharp"):
    print(f"\n{'='*60}")
    print(f"Testing REST API (Mutations): {api_type.upper()} on port {port}")
    print(f"Base URL: {base_url}")
    print(f"{'='*60}\n")

    print("Authenticating...")
    token = get_token(base_url, api_type)
    if not token:
        print("  [ERROR] Failed to authenticate")
        return None

    print("  [OK] Authentication successful")

    print(f"\nTesting CREATE operation ({NUM_REQUESTS} requests)...")
    create_times = test_create_operation(base_url, token, api_type)

    print(f"\nTesting UPDATE operation ({NUM_REQUESTS} requests)...")
    update_times = test_update_operation(base_url, token, api_type)

    print(f"\nTesting DELETE operation ({NUM_REQUESTS} requests)...")
    delete_times = test_delete_operation(base_url, token, api_type)

    results = {
        "api_type": api_type,
        "api_protocol": "REST",
        "port": port,
        "base_url": base_url,
        "scenario": 3,
        "scenario_name": "Mutations (Create, Update, Delete)",
        "test_date": datetime.now().isoformat(),
        "num_requests": NUM_REQUESTS,
        "operations": {}
    }

    if create_times:
        results["operations"]["create"] = {
            "successful_requests": len(create_times),
            "response_times_ms": {
                "median": statistics.median(create_times),
                "average": statistics.mean(create_times),
                "min": min(create_times),
                "max": max(create_times),
                "stddev": statistics.stdev(create_times) if len(create_times) > 1 else 0.0
            },
            "all_response_times": create_times
        }

    if update_times:
        results["operations"]["update"] = {
            "successful_requests": len(update_times),
            "response_times_ms": {
                "median": statistics.median(update_times),
                "average": statistics.mean(update_times),
                "min": min(update_times),
                "max": max(update_times),
                "stddev": statistics.stdev(update_times) if len(update_times) > 1 else 0.0
            },
            "all_response_times": update_times
        }

    if delete_times:
        results["operations"]["delete"] = {
            "successful_requests": len(delete_times),
            "response_times_ms": {
                "median": statistics.median(delete_times),
                "average": statistics.mean(delete_times),
                "min": min(delete_times),
                "max": max(delete_times),
                "stddev": statistics.stdev(delete_times) if len(delete_times) > 1 else 0.0
            },
            "all_response_times": delete_times
        }

    print(f"\n{'='*60}")
    print("Results Summary")
    print(f"{'='*60}")

    if create_times:
        print(f"\nCREATE Operation:")
        print(f"  Successful: {len(create_times)}/{NUM_REQUESTS}")
        print(f"  Median:  {results['operations']['create']['response_times_ms']['median']:.2f}ms")
        print(f"  Average: {results['operations']['create']['response_times_ms']['average']:.2f}ms")

    if update_times:
        print(f"\nUPDATE Operation:")
        print(f"  Successful: {len(update_times)}/{NUM_REQUESTS}")
        print(f"  Median:  {results['operations']['update']['response_times_ms']['median']:.2f}ms")
        print(f"  Average: {results['operations']['update']['response_times_ms']['average']:.2f}ms")

    if delete_times:
        print(f"\nDELETE Operation:")
        print(f"  Successful: {len(delete_times)}/{NUM_REQUESTS}")
        print(f"  Median:  {results['operations']['delete']['response_times_ms']['median']:.2f}ms")
        print(f"  Average: {results['operations']['delete']['response_times_ms']['average']:.2f}ms")

    print(f"{'='*60}\n")

    return results

def main():
    parser = argparse.ArgumentParser(description="Scenario 3: Mutations - REST API Test")
    parser.add_argument("--port", type=int, required=True, help="Port number where API is running")
    parser.add_argument("--api-type", type=str, choices=["csharp", "django"], default="csharp",
                      help="API type: csharp or django (default: csharp)")
    parser.add_argument("--host", type=str, default="localhost",
                      help="Host address (default: localhost)")

    args = parser.parse_args()

    if args.host == "localhost" and args.api_type == "django":
        base_url = f"http://127.0.0.1:{args.port}"
    elif args.api_type == "csharp":
        if args.port == 5221:
            base_url = f"https://{args.host}:7225"
        else:
            base_url = f"https://{args.host}:{args.port}"
    else:
        base_url = f"http://{args.host}:{args.port}"

    results = test_rest_api(base_url, args.port, args.api_type)

    if results:
        filename = f"scenario_3_rest_port_{args.port}_{args.api_type}_results.json"
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"Results saved to: {filename}")
        return 0
    else:
        print("Test failed - no results to save")
        return 1

if __name__ == "__main__":
    sys.exit(main())
