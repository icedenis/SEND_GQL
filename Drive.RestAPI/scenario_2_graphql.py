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

def get_complex_graphql_query(api_type="csharp"):
    if api_type.lower() == "django":
        return {
            "query": """
            {
                allVehicles {
                    id
                    make
                    model
                    year
                    licensePlate
                    user {
                        id
                        email
                        firstName
                        lastName
                        profile {
                            phoneNumber
                            country
                            language
                            photoUrl
                            registrationCompleted
                            isTermsAccepted
                        }
                    }
                }
            }
            """
        }
    elif api_type.lower() == "nodejs":
        return {
            "query": "{ paginatedVehicleList { results { id make model year } } }"
        }
    else:
        return {
            "query": """
            {
                vehicles {
                    id
                    make
                    model
                    year
                    user {
                        id
                        email
                        firstName
                        lastName
                        profile {
                            phoneNumber
                            country
                            language
                            photoUrl
                            registrationCompleted
                            isTermsAccepted
                        }
                    }
                }
            }
            """
        }

def test_graphql_api(base_url, port, api_type="csharp"):
    print(f"\n{'='*60}")
    print(f"Testing GraphQL API (Complex Queries): {api_type.upper()} on port {port}")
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

    query_data = get_complex_graphql_query(api_type)

    print(f"\nRunning {NUM_REQUESTS} sequential complex queries...")
    response_times = []
    data_sizes = []
    successful_requests = 0
    failed_requests = 0

    for i in range(1, NUM_REQUESTS + 1):
        try:
            start_time = time.time()
            response = requests.post(endpoint, json=query_data, headers=headers, timeout=10, verify=False)
            elapsed = (time.time() - start_time) * 1000
            data_size = len(response.content)

            if response.status_code == 200:
                data = response.json()
                if "errors" not in data:
                    if i == 1 and api_type.lower() != "nodejs":
                        try:
                            vehicles = data.get("data", {}).get("vehicles") or data.get("data", {}).get("allVehicles") or []
                            if vehicles and len(vehicles) > 0:
                                first_vehicle = vehicles[0]
                                profile = first_vehicle.get("user", {}).get("profile") if first_vehicle.get("user") else None
                                if profile:
                                    country = profile.get("country")
                                    phone = profile.get("phoneNumber")
                                    print(f"    Profile data verified - Country: {country}, Phone: {phone}")
                        except:
                            pass

                    response_times.append(elapsed)
                    data_sizes.append(data_size)
                    successful_requests += 1
                    print(f"  Request {i}/{NUM_REQUESTS}: {elapsed:6.2f}ms, {data_size} bytes - [OK]")
                else:
                    failed_requests += 1
                    print(f"  Request {i}/{NUM_REQUESTS}: {elapsed:6.2f}ms - [FAIL] (GraphQL errors: {data.get('errors', [])})")
            else:
                failed_requests += 1
                try:
                    error_text = response.text[:200] if hasattr(response, 'text') else "No error text"
                except:
                    error_text = "Could not read error"
                print(f"  Request {i}/{NUM_REQUESTS}: {elapsed:6.2f}ms - [FAIL] (Status: {response.status_code}, Error: {error_text})")
        except Exception as e:
            failed_requests += 1
            print(f"  Request {i}/{NUM_REQUESTS}: ERROR - {e}")

    if response_times:
        results = {
            "api_type": api_type,
            "api_protocol": "GraphQL",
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
                "median": statistics.median(response_times),
                "average": statistics.mean(response_times),
                "min": min(response_times),
                "max": max(response_times),
                "stddev": statistics.stdev(response_times) if len(response_times) > 1 else 0.0
            },
            "http_requests": {
                "median": 1,
                "average": 1,
                "min": 1,
                "max": 1
            },
            "data_size_bytes": {
                "median": statistics.median(data_sizes),
                "average": statistics.mean(data_sizes),
                "min": min(data_sizes),
                "max": max(data_sizes)
            },
            "all_response_times": response_times,
            "all_data_sizes": data_sizes,
            "note": "GraphQL uses single query for nested data (no N+1 problem)"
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
        print(f"\nHTTP Requests per Query:")
        print(f"  Single query (GraphQL advantage - no N+1 problem)")
        print(f"\nData Size (bytes):")
        print(f"  Median:  {results['data_size_bytes']['median']:.0f}")
        print(f"  Average: {results['data_size_bytes']['average']:.0f}")
        print(f"{'='*60}\n")

        return results
    else:
        print("\n[ERROR] No successful requests to calculate statistics")
        return None

def main():
    parser = argparse.ArgumentParser(description="Scenario 2: Complex Queries - GraphQL API Test")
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
        filename = f"scenario_2_graphql_port_{args.port}_{args.api_type}_results.json"
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"Results saved to: {filename}")
        return 0
    else:
        print("Test failed - no results to save")
        return 1

if __name__ == "__main__":
    sys.exit(main())
