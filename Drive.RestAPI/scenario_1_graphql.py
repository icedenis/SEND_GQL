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
    except Exception as e:
        print(f"  [ERROR] Authentication error: {e}")
    return None

def get_graphql_query(api_type="csharp"):
    if api_type.lower() == "django":
        return {
            "query": "{ allVehicles { id make model year licensePlate } }"
        }
    elif api_type.lower() == "nodejs":
        return {
            "query": "{ paginatedVehicleList { results { id make model year } } }"
        }
    else:
        return {
            "query": "{ vehicles { id make model year } }"
        }

def test_graphql_api(base_url, port, api_type="csharp"):
    print(f"\n{'='*60}")
    print(f"Testing GraphQL API: {api_type.upper()} on port {port}")
    print(f"Base URL: {base_url}")
    print(f"{'='*60}\n")

    token = None
    if api_type.lower() != "nodejs":
        print("Authenticating...")
        token = get_token(base_url, api_type)
        if not token:
            print("  [ERROR] Failed to authenticate")
            return None
        print("  [OK] Authentication successful")

    if api_type.lower() == "django":
        endpoint = f"{base_url}/graphql/"
    else:
        endpoint = f"{base_url}/graphql"

    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    query_data = get_graphql_query(api_type)

    print(f"\nRunning {NUM_REQUESTS} sequential requests...")
    response_times = []
    successful_requests = 0
    failed_requests = 0

    for i in range(1, NUM_REQUESTS + 1):
        try:
            start_time = time.time()
            response = requests.post(endpoint, json=query_data, headers=headers, timeout=10, verify=False)
            elapsed = (time.time() - start_time) * 1000

            if response.status_code == 200:
                data = response.json()
                if "errors" not in data:
                    response_times.append(elapsed)
                    successful_requests += 1
                    print(f"  Request {i:2d}/{NUM_REQUESTS}: {elapsed:6.2f}ms - [OK]")
                else:
                    failed_requests += 1
                    print(f"  Request {i:2d}/{NUM_REQUESTS}: {elapsed:6.2f}ms - [FAIL] (GraphQL errors)")
            else:
                failed_requests += 1
                try:
                    error_text = response.text[:150] if hasattr(response, 'text') else "No error text"
                except:
                    error_text = "Could not read error"
                print(f"  Request {i:2d}/{NUM_REQUESTS}: {elapsed:6.2f}ms - [FAIL] (Status: {response.status_code}, Error: {error_text})")
        except Exception as e:
            failed_requests += 1
            print(f"  Request {i:2d}/{NUM_REQUESTS}: ERROR - {e}")

    if response_times:
        results = {
            "api_type": api_type,
            "api_protocol": "GraphQL",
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
    parser = argparse.ArgumentParser(description="Scenario 1: Simple Queries - GraphQL API Test")
    parser.add_argument("--port", type=int, required=True, help="Port number where API is running")
    parser.add_argument("--api-type", type=str, choices=["csharp", "django", "nodejs"], default="csharp",
                      help="API type: csharp, django, or nodejs (default: csharp)")
    parser.add_argument("--host", type=str, default="localhost",
                      help="Host address (default: localhost)")

    args = parser.parse_args()

    if args.host == "localhost" and args.api_type == "django":
        base_url = f"http://127.0.0.1:{args.port}"
    elif args.api_type == "csharp":
        if args.port == 5180:
            base_url = f"https://{args.host}:7189"
        else:
            base_url = f"https://{args.host}:{args.port}"
    else:
        base_url = f"http://{args.host}:{args.port}"

    results = test_graphql_api(base_url, args.port, args.api_type)

    if results:
        filename = f"scenario_1_graphql_port_{args.port}_{args.api_type}_results.json"
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"Results saved to: {filename}")
        return 0
    else:
        print("Test failed - no results to save")
        return 1

if __name__ == "__main__":
    sys.exit(main())
