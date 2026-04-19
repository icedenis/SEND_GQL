#!/usr/bin/env python3

import requests
import time
import statistics
import json
import argparse
import sys
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

TEST_EMAIL = "test777@gmail.com"
TEST_PASSWORD = "Test123456"

CONCURRENT_LEVELS = [10, 20, 50, 100, 200]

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
                return None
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
            elif api_type.lower() == "nodejs":
                return None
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

def make_request(base_url, token, api_type, request_id, is_graphql=False):
    try:
        if is_graphql:
            endpoint = f"{base_url}/graphql" if api_type.lower() != "django" else f"{base_url}/graphql/"
            headers = {"Content-Type": "application/json"}
            if token:
                headers["Authorization"] = f"Bearer {token}"

            if api_type.lower() == "django":
                query = "{ allVehicles { id make model year } }"
            elif api_type.lower() == "nodejs":
                query = "{ paginatedVehicleList { results { id make model year } } }"
            else:
                query = "{ vehicles { id make model year } }"

            start_time = time.time()
            response = requests.post(endpoint, json={"query": query}, headers=headers, timeout=30, verify=False)
            elapsed = (time.time() - start_time) * 1000

            if response.status_code == 200:
                data = response.json()
                success = "errors" not in data
            else:
                success = False

            return {
                "request_id": request_id,
                "response_time_ms": elapsed,
                "status_code": response.status_code,
                "success": success
            }
        else:
            headers = {"Authorization": f"Bearer {token}"} if token else {}
            if api_type.lower() == "django":
                endpoint = f"{base_url}/api/vehicles/"
            else:
                endpoint = f"{base_url}/api/vehicles"

            start_time = time.time()
            response = requests.get(endpoint, headers=headers, timeout=30, verify=False)
            elapsed = (time.time() - start_time) * 1000

            return {
                "request_id": request_id,
                "response_time_ms": elapsed,
                "status_code": response.status_code,
                "success": response.status_code == 200
            }
    except Exception as e:
        return {
            "request_id": request_id,
            "response_time_ms": None,
            "status_code": None,
            "success": False,
            "error": str(e)
        }

def test_concurrent_level(base_url, token, api_type, concurrent_users, is_graphql=False):
    print(f"  Testing {concurrent_users} concurrent users...")

    response_times = []
    successful_requests = 0
    failed_requests = 0
    errors = []

    with ThreadPoolExecutor(max_workers=concurrent_users) as executor:
        futures = [
            executor.submit(make_request, base_url, token, api_type, i, is_graphql)
            for i in range(concurrent_users)
        ]

        for future in as_completed(futures):
            result = future.result()
            if result["success"] and result["response_time_ms"] is not None:
                response_times.append(result["response_time_ms"])
                successful_requests += 1
            else:
                failed_requests += 1
                if "error" in result:
                    errors.append(result["error"])

    return {
        "concurrent_users": concurrent_users,
        "response_times": response_times,
        "successful_requests": successful_requests,
        "failed_requests": failed_requests,
        "success_rate": successful_requests / concurrent_users if concurrent_users > 0 else 0,
        "errors": errors[:5]
    }

def test_load(base_url, port, api_type="csharp"):
    print(f"\n{'='*60}")
    print(f"Testing Load Capacity: {api_type.upper()} on port {port}")
    print(f"Base URL: {base_url}")
    print(f"{'='*60}\n")

    is_graphql = port in [8001, 7189, 5180, 3000] or api_type.lower() == "nodejs"

    print("Authenticating...")
    token = get_token(base_url, api_type, is_graphql)
    if not token and api_type.lower() not in ["nodejs"]:
        print("  [ERROR] Failed to authenticate")
        return None

    if token:
        print("  [OK] Authentication successful")
    else:
        print("  [OK] No authentication required")

    results_by_level = []
    max_concurrent_users = 0

    for level in CONCURRENT_LEVELS:
        level_result = test_concurrent_level(base_url, token, api_type, level, is_graphql)
        results_by_level.append(level_result)

        if level_result["response_times"]:
            median_time = statistics.median(level_result["response_times"])
            print(f"    Median response time: {median_time:.2f}ms")
            print(f"    Success rate: {level_result['success_rate']*100:.1f}%")

            if median_time < 1000:
                max_concurrent_users = level
            else:
                print(f"    [WARNING] Median response time exceeds 1000ms threshold")
                break
        else:
            print(f"    [ERROR] No successful requests")
            break

    results = {
        "api_type": api_type,
        "api_protocol": "GraphQL" if is_graphql else "REST",
        "port": port,
        "base_url": base_url,
        "scenario": 5,
        "scenario_name": "Load Testing (Concurrent User Capacity)",
        "test_date": datetime.now().isoformat(),
        "max_concurrent_users": max_concurrent_users,
        "concurrent_levels": []
    }

    for level_result in results_by_level:
        if level_result["response_times"]:
            level_stats = {
                "concurrent_users": level_result["concurrent_users"],
                "successful_requests": level_result["successful_requests"],
                "failed_requests": level_result["failed_requests"],
                "success_rate": level_result["success_rate"],
                "response_times_ms": {
                    "median": statistics.median(level_result["response_times"]),
                    "average": statistics.mean(level_result["response_times"]),
                    "min": min(level_result["response_times"]),
                    "max": max(level_result["response_times"]),
                    "p95": sorted(level_result["response_times"])[int(len(level_result["response_times"]) * 0.95)] if len(level_result["response_times"]) > 0 else None,
                    "p99": sorted(level_result["response_times"])[int(len(level_result["response_times"]) * 0.99)] if len(level_result["response_times"]) > 0 else None,
                    "stddev": statistics.stdev(level_result["response_times"]) if len(level_result["response_times"]) > 1 else 0.0
                }
            }
            results["concurrent_levels"].append(level_stats)

    print(f"\n{'='*60}")
    print("Results Summary")
    print(f"{'='*60}")
    print(f"Maximum Concurrent Users (< 1000ms median): {max_concurrent_users}")
    print(f"\nConcurrent Level Results:")
    for level_stats in results["concurrent_levels"]:
        print(f"\n  {level_stats['concurrent_users']} concurrent users:")
        print(f"    Success Rate: {level_stats['success_rate']*100:.1f}%")
        print(f"    Median:  {level_stats['response_times_ms']['median']:.2f}ms")
        print(f"    Average: {level_stats['response_times_ms']['average']:.2f}ms")
        print(f"    P95:     {level_stats['response_times_ms']['p95']:.2f}ms")
        print(f"    P99:     {level_stats['response_times_ms']['p99']:.2f}ms")
    print(f"{'='*60}\n")

    return results

def main():
    parser = argparse.ArgumentParser(description="Scenario 5: Load Testing - Concurrent User Capacity")
    parser.add_argument("--port", type=int, required=True, help="Port number where API is running")
    parser.add_argument("--api-type", type=str, choices=["csharp", "django", "nodejs"], default="csharp",
                      help="API type: csharp, django, or nodejs (default: csharp)")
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

    results = test_load(base_url, args.port, args.api_type)

    if results:
        filename = f"scenario_5_load_test_port_{args.port}_{args.api_type}_results.json"
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"Results saved to: {filename}")
        return 0
    else:
        print("Test failed - no results to save")
        return 1

if __name__ == "__main__":
    sys.exit(main())
