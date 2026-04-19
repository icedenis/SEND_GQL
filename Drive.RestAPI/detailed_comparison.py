#!/usr/bin/env python3

import requests
import time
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
print("DETAILED COMPARISON: Django REST vs Node.js GraphQL")
print("="*60)

token = get_django_token()
print(f"\nToken obtained: {bool(token)}\n")

print("1. Django REST - GET /api/vehicles/")
print("-" * 60)
start = time.time()
r1 = requests.get(
    'http://127.0.0.1:8000/api/vehicles/',
    headers={'Authorization': f'Bearer {token}'},
    timeout=10
)
django_time = (time.time() - start) * 1000
print(f"Status: {r1.status_code}")
print(f"Time: {django_time:.2f}ms")
if r1.status_code == 200:
    django_data = r1.json()
    if isinstance(django_data, list):
        vehicles_list = django_data
        print(f"Vehicles count: {len(vehicles_list)}")
        if vehicles_list:
            print(f"First vehicle keys: {list(vehicles_list[0].keys())}")
            print(f"First vehicle: {json.dumps(vehicles_list[0], indent=2)[:200]}...")
    elif isinstance(django_data, dict):
        if 'results' in django_data:
            vehicles_list = django_data['results']
            print(f"Vehicles count: {len(vehicles_list)} (paginated)")
        else:
            vehicles_list = [django_data]
            print(f"Single vehicle response")
        if vehicles_list:
            print(f"First vehicle keys: {list(vehicles_list[0].keys())}")
    print(f"Response size: {len(r1.text)} bytes")

print("\n2. Node.js GraphQL - Query paginatedVehicleList")
print("-" * 60)
query = "{ paginatedVehicleList { results { id make model year } } }"
start = time.time()
r2 = requests.post(
    'http://localhost:3000/graphql',
    json={'query': query},
    headers={'Content-Type': 'application/json'},
    timeout=10
)
nodejs_time = (time.time() - start) * 1000
print(f"Status: {r2.status_code}")
print(f"Time: {nodejs_time:.2f}ms")
if r2.status_code == 200:
    nodejs_data = r2.json()
    print(f"Has errors: {'errors' in nodejs_data}")
    if 'data' in nodejs_data:
        vehicles = nodejs_data['data'].get('paginatedVehicleList', {}).get('results', [])
        print(f"Vehicles count: {len(vehicles)}")
        print(f"Response size: {len(r2.text)} bytes")
        if vehicles:
            print(f"First vehicle: {json.dumps(vehicles[0], indent=2)}")

print("\n3. What endpoint is Node.js calling?")
print("-" * 60)
print("Node.js GraphQL proxies to: http://localhost:8000 (Django REST)")
print("Django REST direct call: http://127.0.0.1:8000")
print("\nDifference: localhost vs 127.0.0.1")
print("This could cause DNS lookup differences!")

print("\n4. Testing with SAME hostname (127.0.0.1)")
print("-" * 60)
print("Django REST: http://127.0.0.1:8000/api/vehicles/")
start = time.time()
r3 = requests.get(
    'http://127.0.0.1:8000/api/vehicles/',
    headers={'Authorization': f'Bearer {token}'},
    timeout=10
)
django_127_time = (time.time() - start) * 1000
print(f"Time: {django_127_time:.2f}ms")

print("\nNode.js calls: http://localhost:8000 (configured in index.js)")
print("But Node.js might resolve localhost differently!")

print("\n" + "="*60)
print("SUMMARY")
print("="*60)
print(f"Django REST (127.0.0.1):     {django_time:.2f}ms")
print(f"Node.js GraphQL (proxy):     {nodejs_time:.2f}ms")
print(f"Difference:                   {nodejs_time - django_time:+.2f}ms")
print(f"\nNode.js proxy overhead: {nodejs_time - django_time:.2f}ms")
if nodejs_time < django_time:
    print("\n[WARNING] Node.js appears FASTER - this is unexpected!")
    print("Possible causes:")
    print("  1. Connection pooling in Node.js HTTP client")
    print("  2. localhost vs 127.0.0.1 DNS resolution difference")
    print("  3. Node.js might be caching or optimizing requests")
    print("  4. Measurement includes different overhead (Python requests vs Node.js)")
else:
    print("\n[OK] Node.js is slower (as expected) - proxy overhead visible")
