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

def test_create_mutation(base_url, token, api_type="csharp"):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    endpoint = f"{base_url}/graphql" if api_type.lower() != "django" else f"{base_url}/graphql/"
    response_times = []
    created_ids = []

    for i in range(NUM_REQUESTS):
        try:
            if api_type.lower() == "django":
                mutation = f"""
                mutation {{
                    createVehicle(
                        make: "TestMake{i}"
                        model: "TestModel{i}"
                        year: {2020 + (i % 5)}
                        licensePlate: "TEST-{i:04d}-{int(time.time() * 1000)}"
                    ) {{
                        vehicle {{
                            id
                            make
                            model
                            year
                        }}
                    }}
                }}
                """
            elif api_type.lower() == "nodejs":
                mutation = f"""
                mutation {{
                    apiVehiclesCreate(vehicleInput: {{
                        id: 0
                        make: "TestMake{i}"
                        model: "TestModel{i}"
                        year: {2020 + (i % 5)}
                        registrationNumber: "TEST-{i:04d}-{int(time.time() * 1000)}"
                        userDetails: {{
                            id: 1
                            email: "{TEST_EMAIL}"
                            firstName: "Test"
                            lastName: "User"
                            name: "Test User"
                            createdAt: "2024-01-01T00:00:00Z"
                            isEmailVerified: "true"
                            isTermsAccepted: "true"
                            profile: {{
                                photoUrl: ""
                                registrationCompleted: true
                            }}
                        }}
                    }}) {{
                        id
                        make
                        model
                        year
                    }}
                }}
                """
            else:
                mutation = f"""
                mutation {{
                    createVehicle(input: {{
                        make: "TestMake{i}"
                        model: "TestModel{i}"
                        year: {2020 + (i % 5)}
                        registrationNumber: "TEST-{i:04d}-{int(time.time())}"
                    }}) {{
                        id
                        make
                        model
                        year
                    }}
                }}
                """

            start_time = time.time()
            response = requests.post(endpoint, json={"query": mutation}, headers=headers, timeout=10, verify=False)
            elapsed = (time.time() - start_time) * 1000

            if response.status_code == 200:
                data = response.json()
                if "errors" not in data:
                    response_times.append(elapsed)
                    if api_type.lower() == "django":
                        created_id = data.get("data", {}).get("createVehicle", {}).get("vehicle", {}).get("id")
                    elif api_type.lower() == "nodejs":
                        created_id = data.get("data", {}).get("apiVehiclesCreate", {}).get("id")
                    else:
                        created_id = data.get("data", {}).get("createVehicle", {}).get("id")
                    if created_id:
                        created_ids.append(created_id)
                else:
                    print(f"    Create {i+1}: GraphQL errors - {data.get('errors', [])}")
        except Exception as e:
            print(f"    Create {i+1}: ERROR - {e}")

    for created_id in created_ids:
        try:
            if api_type.lower() == "django":
                delete_mutation = f"""
                mutation {{
                    deleteVehicle(id: {created_id}) {{
                        success
                    }}
                }}
                """
            else:
                delete_mutation = f"""
                mutation {{
                    deleteVehicle(id: {created_id}) {{
                        success
                    }}
                }}
                """
            requests.post(endpoint, json={"query": delete_mutation}, headers=headers, timeout=5, verify=False)
        except:
            pass

    return response_times

def test_update_mutation(base_url, token, api_type="csharp"):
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
            }
        }
        """

    get_response = requests.post(endpoint, json={"query": query}, headers=headers, timeout=10, verify=False)
    if get_response.status_code != 200:
        print("  [ERROR] Could not fetch vehicles for update test")
        return []

    data = get_response.json()
    if "errors" in data:
        print("  [ERROR] GraphQL errors fetching vehicles")
        return []

    if api_type.lower() == "nodejs":
        paginated = data.get("data", {}).get("paginatedVehicleList", {})
        vehicles = paginated.get("results", []) if paginated else []
    else:
        vehicles = data.get("data", {}).get("vehicles") or data.get("data", {}).get("allVehicles", [])
    if not vehicles:
        print("  [ERROR] No vehicles found for update test")
        return []

    vehicle_id = vehicles[0].get("id")
    if not vehicle_id:
        print("  [ERROR] No vehicle ID found")
        return []

    response_times = []

    for i in range(NUM_REQUESTS):
        try:
            if api_type.lower() == "django":
                mutation = f"""
                mutation {{
                    updateVehicle(id: {vehicle_id}, input: {{
                        make: "UpdatedMake{i}"
                        model: "UpdatedModel{i}"
                        year: {2021 + (i % 5)}
                    }}) {{
                        vehicle {{
                            id
                            make
                            model
                            year
                        }}
                    }}
                }}
                """
            elif api_type.lower() == "nodejs":
                mutation = f"""
                mutation {{
                    apiVehiclesPartialUpdate(
                        id: {vehicle_id}
                        patchedVehicleInput: {{
                            make: "UpdatedMake{i}"
                            model: "UpdatedModel{i}"
                            year: {2021 + (i % 5)}
                        }}
                    ) {{
                        id
                        make
                        model
                        year
                    }}
                }}
                """
            else:
                mutation = f"""
                mutation {{
                    updateVehicle(input: {{
                        id: {vehicle_id}
                        make: "UpdatedMake{i}"
                        model: "UpdatedModel{i}"
                        year: {2021 + (i % 5)}
                    }}) {{
                        id
                        make
                        model
                        year
                    }}
                }}
                """

            start_time = time.time()
            response = requests.post(endpoint, json={"query": mutation}, headers=headers, timeout=10, verify=False)
            elapsed = (time.time() - start_time) * 1000

            if response.status_code == 200:
                data = response.json()
                if "errors" not in data:
                    response_times.append(elapsed)
                else:
                    print(f"    Update {i+1}: GraphQL errors - {data.get('errors', [])}")
        except Exception as e:
            print(f"    Update {i+1}: ERROR - {e}")

    return response_times

def test_delete_mutation(base_url, token, api_type="csharp"):
    if api_type.lower() == "nodejs":
        print("  [INFO] DELETE mutations not supported by Node.js GraphQL proxy (openapi-to-graphql limitation)")
        return []

    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    endpoint = f"{base_url}/graphql" if api_type.lower() != "django" else f"{base_url}/graphql/"
    response_times = []

    for i in range(NUM_REQUESTS):
        try:
            if api_type.lower() == "django":
                create_mutation = f"""
                mutation {{
                    createVehicle(
                        make: "DeleteMake{i}"
                        model: "DeleteModel{i}"
                        year: 2020
                        licensePlate: "DEL-{i:04d}-{int(time.time() * 1000)}"
                    ) {{
                        vehicle {{
                            id
                        }}
                    }}
                }}
                """
            elif api_type.lower() == "nodejs":
                continue
            else:
                create_mutation = f"""
                mutation {{
                    createVehicle(input: {{
                        make: "DeleteMake{i}"
                        model: "DeleteModel{i}"
                        year: 2020
                        registrationNumber: "DEL-{i:04d}-{int(time.time())}"
                    }}) {{
                        id
                    }}
                }}
                """

            create_response = requests.post(endpoint, json={"query": create_mutation}, headers=headers, timeout=10, verify=False)
            if create_response.status_code != 200:
                print(f"    Delete {i+1}: Could not create vehicle")
                continue

            create_data = create_response.json()
            if "errors" in create_data:
                print(f"    Delete {i+1}: Could not create vehicle - {create_data.get('errors', [])}")
                continue

            if api_type.lower() == "django":
                created_id = create_data.get("data", {}).get("createVehicle", {}).get("vehicle", {}).get("id")
            else:
                created_id = create_data.get("data", {}).get("createVehicle", {}).get("id")

            if not created_id:
                print(f"    Delete {i+1}: Could not get created vehicle ID")
                continue

            if api_type.lower() == "django":
                delete_mutation = f"""
                mutation {{
                    deleteVehicle(id: {created_id}) {{
                        success
                    }}
                }}
                """
            else:
                delete_mutation = f"""
                mutation {{
                    deleteVehicle(id: {created_id})
                }}
                """

            start_time = time.time()
            response = requests.post(endpoint, json={"query": delete_mutation}, headers=headers, timeout=10, verify=False)
            elapsed = (time.time() - start_time) * 1000

            if response.status_code == 200:
                data = response.json()
                if "errors" not in data:
                    response_times.append(elapsed)
                else:
                    print(f"    Delete {i+1}: GraphQL errors - {data.get('errors', [])}")
        except Exception as e:
            print(f"    Delete {i+1}: ERROR - {e}")

    return response_times

def test_graphql_api(base_url, port, api_type="csharp"):
    print(f"\n{'='*60}")
    print(f"Testing GraphQL API (Mutations): {api_type.upper()} on port {port}")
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

    print(f"\nTesting CREATE mutation ({NUM_REQUESTS} requests)...")
    create_times = test_create_mutation(base_url, token, api_type)

    print(f"\nTesting UPDATE mutation ({NUM_REQUESTS} requests)...")
    update_times = test_update_mutation(base_url, token, api_type)

    print(f"\nTesting DELETE mutation ({NUM_REQUESTS} requests)...")
    delete_times = test_delete_mutation(base_url, token, api_type)

    results = {
        "api_type": api_type,
        "api_protocol": "GraphQL",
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
        print(f"\nCREATE Mutation:")
        print(f"  Successful: {len(create_times)}/{NUM_REQUESTS}")
        print(f"  Median:  {results['operations']['create']['response_times_ms']['median']:.2f}ms")
        print(f"  Average: {results['operations']['create']['response_times_ms']['average']:.2f}ms")

    if update_times:
        print(f"\nUPDATE Mutation:")
        print(f"  Successful: {len(update_times)}/{NUM_REQUESTS}")
        print(f"  Median:  {results['operations']['update']['response_times_ms']['median']:.2f}ms")
        print(f"  Average: {results['operations']['update']['response_times_ms']['average']:.2f}ms")

    if delete_times:
        print(f"\nDELETE Mutation:")
        print(f"  Successful: {len(delete_times)}/{NUM_REQUESTS}")
        print(f"  Median:  {results['operations']['delete']['response_times_ms']['median']:.2f}ms")
        print(f"  Average: {results['operations']['delete']['response_times_ms']['average']:.2f}ms")

    print(f"{'='*60}\n")

    return results

def main():
    parser = argparse.ArgumentParser(description="Scenario 3: Mutations - GraphQL API Test")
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
        filename = f"scenario_3_graphql_port_{args.port}_{args.api_type}_results.json"
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"Results saved to: {filename}")
        return 0
    else:
        print("Test failed - no results to save")
        return 1

if __name__ == "__main__":
    sys.exit(main())
