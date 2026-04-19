#!/usr/bin/env python3

import requests
import time
import statistics
import json

TEST_EMAIL = "test777@gmail.com"
TEST_PASSWORD = "Test123456"

def get_django_token():
    r = requests.post(
        'http://127.0.0.1:8000/api/auth/login/',
        json={'email': TEST_EMAIL, 'password': TEST_PASSWORD, 'device_id': 'test'},
        timeout=10
    )
    if r.status_code == 200:
        return r.json().get('access_token')
    return None

print("="*60)
print("FAIR COMPARISON: Same Data, Same Fields")
print("="*60)

token = get_django_token()
print(f"\nToken obtained: {bool(token)}\n")

print("1. Django REST - GET /api/vehicles/ (ALL fields)")
print("-" * 60)
django_times = []
for i in range(20):
    start = time.time()
    r = requests.get(
        'http://127.0.0.1:8000/api/vehicles/',
        headers={'Authorization': f'Bearer {token}'},
        timeout=10
    )
    elapsed = (time.time() - start) * 1000
    django_times.append(elapsed)
    if i < 5:
        print(f"  Request {i+1}: {elapsed:.2f}ms")

if django_times:
    r_sample = requests.get(
        'http://127.0.0.1:8000/api/vehicles/',
        headers={'Authorization': f'Bearer {token}'},
        timeout=10
    )
    django_data = r_sample.json()
    vehicles = django_data.get('results', []) if isinstance(django_data, dict) else django_data
    print(f"\nResults:")
    print(f"  Median:  {statistics.median(django_times):.2f}ms")
    print(f"  Average: {statistics.mean(django_times):.2f}ms")
    print(f"  Vehicles: {len(vehicles)}")
    print(f"  Response size: {len(r_sample.text)} bytes")
    print(f"  Fields per vehicle: {len(vehicles[0].keys()) if vehicles else 0}")

print("\n2. Node.js GraphQL - Query with ALL fields (fair comparison)")
print("-" * 60)
query_all_fields = """
{
    paginatedVehicleList {
        results {
            id
            make
            model
            year
            registration_number
            vin
            image_url
            user
            created_at
            updated_at
        }
    }
}
"""
nodejs_times = []
for i in range(20):
    start = time.time()
    r = requests.post(
        'http://localhost:3000/graphql',
        json={'query': query_all_fields},
        headers={'Content-Type': 'application/json'},
        timeout=10
    )
    elapsed = (time.time() - start) * 1000
    nodejs_times.append(elapsed)
    if i < 5:
        status = "OK" if r.status_code == 200 and 'errors' not in r.json() else "FAIL"
        print(f"  Request {i+1}: {elapsed:.2f}ms - {status}")

if nodejs_times:
    r_sample = requests.post(
        'http://localhost:3000/graphql',
        json={'query': query_all_fields},
        headers={'Content-Type': 'application/json'},
        timeout=10
    )
    nodejs_data = r_sample.json()
    vehicles = nodejs_data.get('data', {}).get('paginatedVehicleList', {}).get('results', [])
    print(f"\nResults:")
    print(f"  Median:  {statistics.median(nodejs_times):.2f}ms")
    print(f"  Average: {statistics.mean(nodejs_times):.2f}ms")
    print(f"  Vehicles: {len(vehicles)}")
    print(f"  Response size: {len(r_sample.text)} bytes")
    print(f"  Fields per vehicle: {len(vehicles[0].keys()) if vehicles else 0}")

print("\n3. Node.js GraphQL - Query with MINIMAL fields (GraphQL advantage)")
print("-" * 60)
query_minimal = "{ paginatedVehicleList { results { id make model year } } }"
nodejs_minimal_times = []
for i in range(20):
    start = time.time()
    r = requests.post(
        'http://localhost:3000/graphql',
        json={'query': query_minimal},
        headers={'Content-Type': 'application/json'},
        timeout=10
    )
    elapsed = (time.time() - start) * 1000
    nodejs_minimal_times.append(elapsed)
    if i < 5:
        print(f"  Request {i+1}: {elapsed:.2f}ms")

if nodejs_minimal_times:
    r_sample = requests.post(
        'http://localhost:3000/graphql',
        json={'query': query_minimal},
        headers={'Content-Type': 'application/json'},
        timeout=10
    )
    print(f"\nResults:")
    print(f"  Median:  {statistics.median(nodejs_minimal_times):.2f}ms")
    print(f"  Average: {statistics.mean(nodejs_minimal_times):.2f}ms")
    print(f"  Response size: {len(r_sample.text)} bytes")
    print(f"  Note: This is GraphQL's selective field advantage!")

print("\n" + "="*60)
print("COMPARISON SUMMARY")
print("="*60)
if django_times and nodejs_times:
    django_median = statistics.median(django_times)
    nodejs_median = statistics.median(nodejs_times)
    difference = nodejs_median - django_median
    percent_diff = (difference / django_median) * 100

    print(f"Django REST (all fields):        {django_median:.2f}ms")
    print(f"Node.js GraphQL (all fields):    {nodejs_median:.2f}ms")
    print(f"Proxy overhead:                  {difference:+.2f}ms ({percent_diff:+.1f}%)")

    if nodejs_minimal_times:
        nodejs_minimal_median = statistics.median(nodejs_minimal_times)
        print(f"\nNode.js GraphQL (minimal fields): {nodejs_minimal_median:.2f}ms")
        print(f"GraphQL advantage (selective):    {django_median - nodejs_minimal_median:.2f}ms")

    if difference > 0:
        print(f"\n[OK] Node.js is SLOWER (as expected) - proxy overhead: {difference:.2f}ms")
    else:
        print(f"\n[WARNING] Node.js appears FASTER (unexpected!)")
        print("  This suggests connection pooling or other optimizations")
        print("  In production with network latency, proxy overhead would be visible")
