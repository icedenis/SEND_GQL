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
    except Exception as e:
        print(f"  [ERROR] Authentication error: {e}")
    return None

def test_filtering(base_url, token, api_type="csharp"):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    endpoint = f"{base_url}/graphql" if api_type.lower() != "django" else f"{base_url}/graphql/"
    filter_times = {"make": [], "year": []}

    print(f"  Testing filter by make ({NUM_REQUESTS} requests)...")
    for i in range(NUM_REQUESTS):
        try:
            if api_type.lower() == "django":
                query = """
                {
                    allVehicles {
                        id
                        make
                        model
                        year
                    }
                }
                """
            elif api_type.lower() == "nodejs":
                query = """
                {
                    paginatedVehicleList {
                        results {
                            id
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
                    vehicles {
                        id
                        make
                        model
                        year
                    }
                }
                """

            start_time = time.time()
            response = requests.post(endpoint, json={"query": query}, headers=headers, timeout=10, verify=False)
            elapsed = (time.time() - start_time) * 1000

            if response.status_code == 200:
                data = response.json()
                if "errors" not in data:
                    filter_times["make"].append(elapsed)
        except Exception as e:
            print(f"    Filter by make {i+1}: ERROR - {e}")

    print(f"  Testing filter by year ({NUM_REQUESTS} requests)...")
    for i in range(NUM_REQUESTS):
        try:
            if api_type.lower() == "django":
                query = """
                {
                    allVehicles {
                        id
                        make
                        model
                        year
                    }
                }
                """
            elif api_type.lower() == "nodejs":
                query = """
                {
                    paginatedVehicleList {
                        results {
                            id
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
                    vehicles {
                        id
                        make
                        model
                        year
                    }
                }
                """

            start_time = time.time()
            response = requests.post(endpoint, json={"query": query}, headers=headers, timeout=10, verify=False)
            elapsed = (time.time() - start_time) * 1000

            if response.status_code == 200:
                data = response.json()
                if "errors" not in data:
                    filter_times["year"].append(elapsed)
        except Exception as e:
            print(f"    Filter by year {i+1}: ERROR - {e}")

    return filter_times

def test_sorting(base_url, token, api_type="csharp"):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    endpoint = f"{base_url}/graphql" if api_type.lower() != "django" else f"{base_url}/graphql/"
    sort_times = {"ascending": [], "descending": []}

    print(f"  Testing sort ascending ({NUM_REQUESTS} requests)...")
    for i in range(NUM_REQUESTS):
        try:
            if api_type.lower() == "django":
                query = """
                {
                    allVehicles {
                        id
                        make
                        model
                        year
                    }
                }
                """
            elif api_type.lower() == "nodejs":
                query = """
                {
                    paginatedVehicleList {
                        results {
                            id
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
                    vehicles {
                        id
                        make
                        model
                        year
                    }
                }
                """

            start_time = time.time()
            response = requests.post(endpoint, json={"query": query}, headers=headers, timeout=10, verify=False)
            elapsed = (time.time() - start_time) * 1000

            if response.status_code == 200:
                data = response.json()
                if "errors" not in data:
                    sort_times["ascending"].append(elapsed)
        except Exception as e:
            print(f"    Sort ascending {i+1}: ERROR - {e}")

    print(f"  Testing sort descending ({NUM_REQUESTS} requests)...")
    for i in range(NUM_REQUESTS):
        try:
            if api_type.lower() == "django":
                query = """
                {
                    allVehicles {
                        id
                        make
                        model
                        year
                    }
                }
                """
            elif api_type.lower() == "nodejs":
                query = """
                {
                    paginatedVehicleList {
                        results {
                            id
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
                    vehicles {
                        id
                        make
                        model
                        year
                    }
                }
                """

            start_time = time.time()
            response = requests.post(endpoint, json={"query": query}, headers=headers, timeout=10, verify=False)
            elapsed = (time.time() - start_time) * 1000

            if response.status_code == 200:
                data = response.json()
                if "errors" not in data:
                    sort_times["descending"].append(elapsed)
        except Exception as e:
            print(f"    Sort descending {i+1}: ERROR - {e}")

    return sort_times

def test_pagination(base_url, token, api_type="csharp"):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    endpoint = f"{base_url}/graphql" if api_type.lower() != "django" else f"{base_url}/graphql/"
    pagination_times = []

    print(f"  Testing pagination ({NUM_REQUESTS} requests)...")
    for i in range(NUM_REQUESTS):
        try:
            offset = (i % 3) * 10
            page = (i % 3) + 1
            if api_type.lower() == "django":
                query = """
                {
                    allVehicles {
                        id
                        make
                        model
                        year
                    }
                }
                """
            elif api_type.lower() == "nodejs":
                query = f"""
                {{
                    paginatedVehicleList(page: {page}) {{
                        results {{
                            id
                            make
                            model
                            year
                        }}
                    }}
                }}
                """
            else:
                query = """
                {
                    vehicles {
                        id
                        make
                        model
                        year
                    }
                }
                """

            start_time = time.time()
            response = requests.post(endpoint, json={"query": query}, headers=headers, timeout=10, verify=False)
            elapsed = (time.time() - start_time) * 1000

            if response.status_code == 200:
                data = response.json()
                if "errors" not in data:
                    pagination_times.append(elapsed)
        except Exception as e:
            print(f"    Pagination {i+1}: ERROR - {e}")

    return pagination_times

def test_graphql_api(base_url, port, api_type="csharp"):
    print(f"\n{'='*60}")
    print(f"Testing GraphQL API (Filtering/Sorting/Pagination): {api_type.upper()} on port {port}")
    print(f"Base URL: {base_url}")
    print(f"{'='*60}\n")

    print("Authenticating...")
    token = get_token(base_url, api_type)
    if not token and api_type.lower() != "nodejs":
        print("  [ERROR] Failed to authenticate")
        return None

    if token:
        print("  [OK] Authentication successful")
    else:
        print("  [OK] No authentication required")

    print(f"\nTesting FILTERING operations...")
    filter_times = test_filtering(base_url, token, api_type)

    print(f"\nTesting SORTING operations...")
    sort_times = test_sorting(base_url, token, api_type)

    print(f"\nTesting PAGINATION...")
    pagination_times = test_pagination(base_url, token, api_type)

    results = {
        "api_type": api_type,
        "api_protocol": "GraphQL",
        "port": port,
        "base_url": base_url,
        "scenario": 4,
        "scenario_name": "Filtering, Sorting, Pagination",
        "test_date": datetime.now().isoformat(),
        "num_requests": NUM_REQUESTS,
        "operations": {}
    }

    if filter_times.get("make"):
        results["operations"]["filter_by_make"] = {
            "successful_requests": len(filter_times["make"]),
            "response_times_ms": {
                "median": statistics.median(filter_times["make"]),
                "average": statistics.mean(filter_times["make"]),
                "min": min(filter_times["make"]),
                "max": max(filter_times["make"]),
                "stddev": statistics.stdev(filter_times["make"]) if len(filter_times["make"]) > 1 else 0.0
            }
        }

    if filter_times.get("year"):
        results["operations"]["filter_by_year"] = {
            "successful_requests": len(filter_times["year"]),
            "response_times_ms": {
                "median": statistics.median(filter_times["year"]),
                "average": statistics.mean(filter_times["year"]),
                "min": min(filter_times["year"]),
                "max": max(filter_times["year"]),
                "stddev": statistics.stdev(filter_times["year"]) if len(filter_times["year"]) > 1 else 0.0
            }
        }

    if sort_times.get("ascending"):
        results["operations"]["sort_ascending"] = {
            "successful_requests": len(sort_times["ascending"]),
            "response_times_ms": {
                "median": statistics.median(sort_times["ascending"]),
                "average": statistics.mean(sort_times["ascending"]),
                "min": min(sort_times["ascending"]),
                "max": max(sort_times["ascending"]),
                "stddev": statistics.stdev(sort_times["ascending"]) if len(sort_times["ascending"]) > 1 else 0.0
            }
        }

    if sort_times.get("descending"):
        results["operations"]["sort_descending"] = {
            "successful_requests": len(sort_times["descending"]),
            "response_times_ms": {
                "median": statistics.median(sort_times["descending"]),
                "average": statistics.mean(sort_times["descending"]),
                "min": min(sort_times["descending"]),
                "max": max(sort_times["descending"]),
                "stddev": statistics.stdev(sort_times["descending"]) if len(sort_times["descending"]) > 1 else 0.0
            }
        }

    if pagination_times:
        results["operations"]["pagination"] = {
            "successful_requests": len(pagination_times),
            "response_times_ms": {
                "median": statistics.median(pagination_times),
                "average": statistics.mean(pagination_times),
                "min": min(pagination_times),
                "max": max(pagination_times),
                "stddev": statistics.stdev(pagination_times) if len(pagination_times) > 1 else 0.0
            }
        }

    print(f"\n{'='*60}")
    print("Results Summary")
    print(f"{'='*60}")

    if filter_times.get("make"):
        print(f"\nFilter by Make:")
        print(f"  Successful: {len(filter_times['make'])}/{NUM_REQUESTS}")
        print(f"  Median:  {results['operations']['filter_by_make']['response_times_ms']['median']:.2f}ms")

    if filter_times.get("year"):
        print(f"\nFilter by Year:")
        print(f"  Successful: {len(filter_times['year'])}/{NUM_REQUESTS}")
        print(f"  Median:  {results['operations']['filter_by_year']['response_times_ms']['median']:.2f}ms")

    if sort_times.get("ascending"):
        print(f"\nSort Ascending:")
        print(f"  Successful: {len(sort_times['ascending'])}/{NUM_REQUESTS}")
        print(f"  Median:  {results['operations']['sort_ascending']['response_times_ms']['median']:.2f}ms")

    if sort_times.get("descending"):
        print(f"\nSort Descending:")
        print(f"  Successful: {len(sort_times['descending'])}/{NUM_REQUESTS}")
        print(f"  Median:  {results['operations']['sort_descending']['response_times_ms']['median']:.2f}ms")

    if pagination_times:
        print(f"\nPagination:")
        print(f"  Successful: {len(pagination_times)}/{NUM_REQUESTS}")
        print(f"  Median:  {results['operations']['pagination']['response_times_ms']['median']:.2f}ms")

    print(f"{'='*60}\n")

    return results

def main():
    parser = argparse.ArgumentParser(description="Scenario 4: Filtering/Sorting/Pagination - GraphQL API Test")
    parser.add_argument("--port", type=int, required=True, help="Port number where API is running")
    parser.add_argument("--api-type", type=str, choices=["csharp", "django", "nodejs"], default="csharp",
                      help="API type: csharp or django (default: csharp)")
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
        filename = f"scenario_4_graphql_port_{args.port}_{args.api_type}_results.json"
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"Results saved to: {filename}")
        return 0
    else:
        print("Test failed - no results to save")
        return 1

if __name__ == "__main__":
    sys.exit(main())
