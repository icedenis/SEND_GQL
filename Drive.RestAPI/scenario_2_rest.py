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

NUM_REQUESTS = 5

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

def fetch_vehicles_with_nested_data(base_url, token, api_type="csharp"):
    headers = {"Authorization": f"Bearer {token}"}
    total_time = 0
    http_requests = 0
    total_data_size = 0

    try:
        if api_type.lower() == "django":
            vehicles_url = f"{base_url}/api/vehicles/"
        else:
            vehicles_url = f"{base_url}/api/vehicles"

        start_time = time.time()
        response = requests.get(vehicles_url, headers=headers, timeout=10, verify=False)
        elapsed = (time.time() - start_time) * 1000
        total_time += elapsed
        http_requests += 1
        total_data_size += len(response.content)

        if response.status_code != 200:
            return None, 0, 0

        vehicles = response.json()

        if isinstance(vehicles, dict):
            if "results" in vehicles:
                vehicles_list = vehicles["results"]
            elif "data" in vehicles:
                vehicles_list = vehicles["data"]
            else:
                vehicles_list = [vehicles]
        elif isinstance(vehicles, list):
            vehicles_list = vehicles
        else:
            vehicles_list = []

        for vehicle in vehicles_list[:5]:
            if api_type.lower() == "django":
                profile_url = f"{base_url}/api/profile/me/"
            else:
                profile_url = f"{base_url}/api/profile/me"

            start_time = time.time()
            profile_response = requests.get(profile_url, headers=headers, timeout=10, verify=False)
            elapsed = (time.time() - start_time) * 1000
            total_time += elapsed
            http_requests += 1
            total_data_size += len(profile_response.content)

            if profile_response.status_code == 200:
                profile_data = profile_response.json()
                if isinstance(profile_data, dict):
                    country = profile_data.get("country") or profile_data.get("Country")
                    phone_number = profile_data.get("phone_number") or profile_data.get("phoneNumber")
                    language = profile_data.get("language") or profile_data.get("Language")
                    registration_completed = profile_data.get("registration_completed") or profile_data.get("registrationCompleted")
                    is_terms_accepted = profile_data.get("is_terms_accepted") or profile_data.get("isTermsAccepted")
                    photo_url = profile_data.get("photo_url") or profile_data.get("photoUrl")

                    if vehicle == vehicles_list[0]:
                        print(f"    Profile data verified - Country: {country}, Phone: {phone_number}, Language: {language}")

        return total_time, http_requests, total_data_size

    except Exception as e:
        print(f"  ✗ Error fetching nested data: {e}")
        return None, 0, 0

def test_rest_api(base_url, port, api_type="csharp"):
    print(f"\n{'='*60}")
    print(f"Testing REST API (Complex Queries): {api_type.upper()} on port {port}")
    print(f"Base URL: {base_url}")
    print(f"{'='*60}\n")

    print("Authenticating...")
    token = get_token(base_url, api_type)
    if not token:
        print("  [ERROR] Failed to authenticate")
        return None

    print("  [OK] Authentication successful")

    print(f"\nRunning {NUM_REQUESTS} sequential complex queries...")
    total_times = []
    http_requests_counts = []
    data_sizes = []
    successful_requests = 0
    failed_requests = 0

    for i in range(1, NUM_REQUESTS + 1):
        try:
            total_time, http_requests, data_size = fetch_vehicles_with_nested_data(
                base_url, token, api_type
            )

            if total_time is not None:
                total_times.append(total_time)
                http_requests_counts.append(http_requests)
                data_sizes.append(data_size)
                successful_requests += 1
                print(f"  Request {i}/{NUM_REQUESTS}: {total_time:6.2f}ms, {http_requests} HTTP calls, {data_size} bytes - [OK]")
            else:
                failed_requests += 1
                print(f"  Request {i}/{NUM_REQUESTS}: FAILED - [FAIL]")
        except Exception as e:
            failed_requests += 1
            print(f"  Request {i}/{NUM_REQUESTS}: ERROR - {e}")

    if total_times:
        results = {
            "api_type": api_type,
            "api_protocol": "REST",
            "port": port,
            "base_url": base_url,
            "scenario": 2,
            "scenario_name": "Complex Queries (Nested Data)",
            "test_date": datetime.now().isoformat(),
            "num_requests": NUM_REQUESTS,
            "successful_requests": successful_requests,
            "failed_requests": failed_requests,
            "success_rate": f"{successful_requests}/{NUM_REQUESTS} ({successful_requests/NUM_REQUESTS*100:.1f}%)",
            "response_times_ms": {
                "median": statistics.median(total_times),
                "average": statistics.mean(total_times),
                "min": min(total_times),
                "max": max(total_times),
                "stddev": statistics.stdev(total_times) if len(total_times) > 1 else 0.0
            },
            "http_requests": {
                "median": statistics.median(http_requests_counts),
                "average": statistics.mean(http_requests_counts),
                "min": min(http_requests_counts),
                "max": max(http_requests_counts)
            },
            "data_size_bytes": {
                "median": statistics.median(data_sizes),
                "average": statistics.mean(data_sizes),
                "min": min(data_sizes),
                "max": max(data_sizes)
            },
            "all_response_times": total_times,
            "all_http_requests": http_requests_counts,
            "all_data_sizes": data_sizes
        }

        print(f"\n{'='*60}")
        print("Results Summary")
        print(f"{'='*60}")
        print(f"Successful Requests: {successful_requests}/{NUM_REQUESTS}")
        print(f"Failed Requests: {failed_requests}")
        print(f"\nTotal Response Times (ms):")
        print(f"  Median:  {results['response_times_ms']['median']:.2f}")
        print(f"  Average: {results['response_times_ms']['average']:.2f}")
        print(f"  Min:     {results['response_times_ms']['min']:.2f}")
        print(f"  Max:     {results['response_times_ms']['max']:.2f}")
        print(f"\nHTTP Requests per Query (N+1 problem):")
        print(f"  Median:  {results['http_requests']['median']:.1f}")
        print(f"  Average: {results['http_requests']['average']:.1f}")
        print(f"  Min:     {results['http_requests']['min']}")
        print(f"  Max:     {results['http_requests']['max']}")
        print(f"\nData Size (bytes):")
        print(f"  Median:  {results['data_size_bytes']['median']:.0f}")
        print(f"  Average: {results['data_size_bytes']['average']:.0f}")
        print(f"{'='*60}\n")

        return results
    else:
        print("\n[ERROR] No successful requests to calculate statistics")
        return None

def main():
    parser = argparse.ArgumentParser(description="Scenario 2: Complex Queries - REST API Test")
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
        filename = f"scenario_2_rest_port_{args.port}_{args.api_type}_results.json"
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"Results saved to: {filename}")
        return 0
    else:
        print("Test failed - no results to save")
        return 1

if __name__ == "__main__":
    sys.exit(main())
