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

def test_rest_api(base_url, port, api_type="csharp"):
    print(f"\n{'='*60}")
    print(f"Testing REST API: {api_type.upper()} on port {port}")
    print(f"Base URL: {base_url}")
    print(f"{'='*60}\n")

    print("Authenticating...")
    token = get_token(base_url, api_type)
    if not token:
        print("  [ERROR] Failed to authenticate")
        return None

    print("  [OK] Authentication successful")

    if api_type.lower() == "django":
        endpoint = f"{base_url}/api/vehicles/"
    else:
        endpoint = f"{base_url}/api/vehicles"

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    print(f"\nRunning {NUM_REQUESTS} sequential requests...")
    response_times = []
    successful_requests = 0
    failed_requests = 0

    for i in range(1, NUM_REQUESTS + 1):
        try:
            start_time = time.time()
            response = requests.get(endpoint, headers=headers, timeout=10, verify=False)
            elapsed = (time.time() - start_time) * 1000

            if response.status_code == 200:
                response_times.append(elapsed)
                successful_requests += 1
                print(f"  Request {i:2d}/{NUM_REQUESTS}: {elapsed:6.2f}ms - [OK]")
            else:
                failed_requests += 1
                print(f"  Request {i:2d}/{NUM_REQUESTS}: {elapsed:6.2f}ms - [FAIL] (Status: {response.status_code})")
        except Exception as e:
            failed_requests += 1
            print(f"  Request {i:2d}/{NUM_REQUESTS}: ERROR - {e}")

    if response_times:
        results = {
            "api_type": api_type,
            "api_protocol": "REST",
            "port": port,
            "base_url": base_url,
            "scenario": 1,
            "scenario_name": "Simple Queries",
            "test_date": datetime.now().isoformat(),
            "num_requests": NUM_REQUESTS,
            "successful_requests": successful_requests,
            "failed_requests": failed_requests,
            "success_rate": f"{successful_requests}/{NUM_REQUESTS} ({successful_requests/NUM_REQUESTS*100:.1f}%)",
            "response_times_ms": {
                "median": statistics.median(response_times),
                "average": statistics.mean(response_times),
                "min": min(response_times),
                "max": max(response_times),
                "stddev": statistics.stdev(response_times) if len(response_times) > 1 else 0.0
            },
            "all_response_times": response_times
        }

        print(f"\n{'='*60}")
        print("Results Summary")
        print(f"{'='*60}")
        print(f"Successful Requests: {successful_requests}/{NUM_REQUESTS}")
        print(f"Failed Requests: {failed_requests}")
        print(f"\nResponse Times (ms):")
        print(f"  Median:  {results['response_times_ms']['median']:.2f}")
        print(f"  Average: {results['response_times_ms']['average']:.2f}")
        print(f"  Min:     {results['response_times_ms']['min']:.2f}")
        print(f"  Max:     {results['response_times_ms']['max']:.2f}")
        print(f"  StdDev:  {results['response_times_ms']['stddev']:.2f}")
        print(f"{'='*60}\n")

        return results
    else:
        print("\n[ERROR] No successful requests to calculate statistics")
        return None

def main():
    parser = argparse.ArgumentParser(description="Scenario 1: Simple Queries - REST API Test")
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
        filename = f"scenario_1_rest_port_{args.port}_{args.api_type}_results.json"
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"Results saved to: {filename}")
        return 0
    else:
        print("Test failed - no results to save")
        return 1

if __name__ == "__main__":
    sys.exit(main())
