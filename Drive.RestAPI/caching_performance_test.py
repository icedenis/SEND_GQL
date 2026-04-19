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

NUM_REQUESTS = 1000

def detect_cache_hit(response, elapsed_ms):
    x_cache = response.headers.get("X-Cache", "").lower()
    if "hit" in x_cache:
        return True
    if "miss" in x_cache:
        return False

    age_header = response.headers.get("Age")
    if age_header is not None and int(age_header) > 0:
        return True

    etag = response.headers.get("ETag")
    if etag and elapsed_ms < 10:
        return True

    cache_control = response.headers.get("Cache-Control", "").lower()
    if "no-cache" in cache_control or "no-store" in cache_control:
        return False

    if elapsed_ms < 10:
        return True
    elif elapsed_ms > 30:
        return False

    return None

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

def test_caching_rest(base_url, token, api_type):
    headers = {"Authorization": f"Bearer {token}"}

    if api_type.lower() == "django":
        endpoint = f"{base_url}/api/vehicles/"
    else:
        endpoint = f"{base_url}/api/vehicles"

    response_times = []
    cache_hits = 0
    cache_misses = 0

    session = requests.Session()
    session.headers.update(headers)

    print(f"  Sending {NUM_REQUESTS} identical requests...")

    for i in range(NUM_REQUESTS):
        try:
            start_time = time.time()
            response = session.get(endpoint, timeout=10, verify=False)
            elapsed = (time.time() - start_time) * 1000

            if response.status_code == 200:
                response_times.append(elapsed)

                is_cache_hit = detect_cache_hit(response, elapsed)
                if is_cache_hit is True:
                    cache_hits += 1
                elif is_cache_hit is False:
                    cache_misses += 1
        except Exception as e:
            if i < 5:
                print(f"    Request {i+1}: ERROR - {e}")

    session.close()

    return {
        "response_times": response_times,
        "cache_hits": cache_hits,
        "cache_misses": cache_misses
    }

def test_caching_graphql(base_url, token, api_type):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    endpoint = f"{base_url}/graphql" if api_type.lower() != "django" else f"{base_url}/graphql/"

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

    response_times = []
    cache_hits = 0
    cache_misses = 0

    session = requests.Session()
    session.headers.update(headers)

    print(f"  Sending {NUM_REQUESTS} identical requests...")

    for i in range(NUM_REQUESTS):
        try:
            start_time = time.time()
            response = session.post(endpoint, json={"query": query}, timeout=10, verify=False)
            elapsed = (time.time() - start_time) * 1000

            if response.status_code == 200:
                data = response.json()
                if "errors" not in data:
                    response_times.append(elapsed)

                    is_cache_hit = detect_cache_hit(response, elapsed)
                    if is_cache_hit is True:
                        cache_hits += 1
                    elif is_cache_hit is False:
                        cache_misses += 1
        except Exception as e:
            if i < 5:
                print(f"    Request {i+1}: ERROR - {e}")

    session.close()

    return {
        "response_times": response_times,
        "cache_hits": cache_hits,
        "cache_misses": cache_misses
    }

def test_caching(base_url, port, api_type, protocol):
    print(f"\n{'='*60}")
    print(f"Caching Performance Test: {api_type.upper()} {protocol} on port {port}")
    print(f"Base URL: {base_url}")
    print(f"{'='*60}\n")

    is_graphql = protocol.lower() == "graphql"

    print("Authenticating...")
    token = get_token(base_url, api_type, is_graphql)
    if not token and api_type.lower() not in ["nodejs"]:
        print("  [ERROR] Failed to authenticate")
        return None

    if token:
        print("  [OK] Authentication successful")
    else:
        print("  [OK] No authentication required")

    if is_graphql:
        cache_data = test_caching_graphql(base_url, token, api_type)
    else:
        cache_data = test_caching_rest(base_url, token, api_type)

    if not cache_data["response_times"]:
        print("  [ERROR] No successful requests")
        return None

    total_requests = len(cache_data["response_times"])
    cache_hit_rate = cache_data["cache_hits"] / total_requests if total_requests > 0 else 0

    median_latency = statistics.median(cache_data["response_times"]) if cache_data["response_times"] else None
    avg_latency = statistics.mean(cache_data["response_times"]) if cache_data["response_times"] else None

    results = {
        "api_type": api_type,
        "api_protocol": protocol,
        "port": port,
        "base_url": base_url,
        "test_date": datetime.now().isoformat(),
        "num_requests": NUM_REQUESTS,
        "cache_hit_rate": cache_hit_rate,
        "cache_hits": cache_data["cache_hits"],
        "cache_misses": cache_data["cache_misses"],
        "median_latency_ms": median_latency,
        "average_latency_ms": avg_latency
    }

    print(f"\n{'='*60}")
    print("Results Summary")
    print(f"{'='*60}")
    print(f"Total Requests: {total_requests}")
    print(f"Cache Hit Rate: {cache_hit_rate*100:.1f}%")
    print(f"Cache Hits: {cache_data['cache_hits']}")
    print(f"Cache Misses: {cache_data['cache_misses']}")
    if median_latency:
        print(f"Median Latency: {median_latency:.2f}ms")
    if avg_latency:
        print(f"Average Latency: {avg_latency:.2f}ms")
    print(f"Note: Cache detection based on HTTP headers (X-Cache, Age, ETag, Cache-Control)")
    print(f"{'='*60}\n")

    return results

def main():
    parser = argparse.ArgumentParser(description="Caching Performance Test Script")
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

    results = test_caching(base_url, args.port, args.api_type, args.protocol)

    if results:
        filename = f"caching_{args.protocol}_port_{args.port}_{args.api_type}_results.json"
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"Results saved to: {filename}")
        return 0
    else:
        print("Test failed - no results to save")
        return 1

if __name__ == "__main__":
    sys.exit(main())
