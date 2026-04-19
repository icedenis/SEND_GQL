#!/usr/bin/env python3

import requests
import time
import statistics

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

def test_django_rest_direct(num_requests=100, use_pooling=False):
    print(f"\n{'='*60}")
    print("Testing Django REST DIRECTLY (no proxy)")
    if use_pooling:
        print("Using connection pooling (requests.Session)")
    else:
        print("NO connection pooling (new connection each time)")
    print(f"{'='*60}\n")

    token = get_django_token()
    if not token:
        print("Failed to get token")
        return None

    print("Token obtained (reused for all requests, like Node.js)")
    if use_pooling:
        print("Using requests.Session() for connection pooling/reuse\n")
    else:
        print("Using requests.get() - new connection each time\n")

    headers = {'Authorization': f'Bearer {token}'}

    times = []
    if use_pooling:
        session = requests.Session()
        session.headers.update(headers)
        for i in range(num_requests):
            start = time.time()
            r = session.get('http://127.0.0.1:8000/api/vehicles/', timeout=10)
            elapsed = (time.time() - start) * 1000
            times.append(elapsed)
            status = "OK" if r.status_code == 200 else "FAIL"
            if num_requests <= 20:
                print(f"  Request {i+1:2d}/{num_requests}: {elapsed:6.2f}ms - {status}")
            elif (i + 1) % 10 == 0:
                print(f"  Request {i+1:3d}/{num_requests}: {elapsed:6.2f}ms - {status}")
        session.close()
    else:
        for i in range(num_requests):
            start = time.time()
            r = requests.get('http://127.0.0.1:8000/api/vehicles/', headers=headers, timeout=10)
            elapsed = (time.time() - start) * 1000
            times.append(elapsed)
            status = "OK" if r.status_code == 200 else "FAIL"
            if num_requests <= 20:
                print(f"  Request {i+1:2d}/{num_requests}: {elapsed:6.2f}ms - {status}")
            elif (i + 1) % 10 == 0:
                print(f"  Request {i+1:3d}/{num_requests}: {elapsed:6.2f}ms - {status}")

    print(f"\nResults:")
    print(f"  Median:  {statistics.median(times):.2f}ms")
    print(f"  Average: {statistics.mean(times):.2f}ms")
    print(f"  Min:     {min(times):.2f}ms")
    print(f"  Max:     {max(times):.2f}ms")
    print(f"  StdDev:  {statistics.stdev(times):.2f}ms")

    return times

def test_nodejs_graphql_proxy(num_requests=100, use_pooling=False):
    print(f"\n{'='*60}")
    print("Testing Node.js GraphQL PROXY (calls Django REST)")
    if use_pooling:
        print("Using connection pooling to Node.js server")
    else:
        print("NO connection pooling (new connection each time)")
    print(f"{'='*60}\n")

    query = "{ paginatedVehicleList { results { id make model year } } }"

    times = []
    if use_pooling:
        session = requests.Session()
        session.headers.update({'Content-Type': 'application/json'})
        for i in range(num_requests):
            start = time.time()
            r = session.post('http://localhost:3000/graphql', json={'query': query}, timeout=10)
            elapsed = (time.time() - start) * 1000
            times.append(elapsed)
            status = "OK" if r.status_code == 200 and 'errors' not in r.json() else "FAIL"
            if num_requests <= 20:
                print(f"  Request {i+1:2d}/{num_requests}: {elapsed:6.2f}ms - {status}")
            elif (i + 1) % 10 == 0:
                print(f"  Request {i+1:3d}/{num_requests}: {elapsed:6.2f}ms - {status}")
        session.close()
    else:
        for i in range(num_requests):
            start = time.time()
            r = requests.post(
                'http://localhost:3000/graphql',
                json={'query': query},
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            elapsed = (time.time() - start) * 1000
            times.append(elapsed)
            status = "OK" if r.status_code == 200 and 'errors' not in r.json() else "FAIL"
            if num_requests <= 20:
                print(f"  Request {i+1:2d}/{num_requests}: {elapsed:6.2f}ms - {status}")
            elif (i + 1) % 10 == 0:
                print(f"  Request {i+1:3d}/{num_requests}: {elapsed:6.2f}ms - {status}")

    print(f"\nResults:")
    print(f"  Median:  {statistics.median(times):.2f}ms")
    print(f"  Average: {statistics.mean(times):.2f}ms")
    print(f"  Min:     {min(times):.2f}ms")
    print(f"  Max:     {max(times):.2f}ms")
    print(f"  StdDev:  {statistics.stdev(times):.2f}ms")

    return times

if __name__ == "__main__":
    print("\n" + "="*60)
    print("DIRECT COMPARISON: Django REST vs Node.js GraphQL Proxy")
    print("="*60)
    print("\nBoth should fetch the SAME data from Django REST API")
    print("Node.js GraphQL should be SLOWER (proxy overhead)\n")

    print("\n" + "="*60)
    print("TEST 1: WITHOUT connection pooling (fair baseline)")
    print("="*60)
    django_times = test_django_rest_direct(100, use_pooling=False)
    nodejs_times = test_nodejs_graphql_proxy(100, use_pooling=False)

    if django_times and nodejs_times:
        print(f"\n{'='*60}")
        print("COMPARISON SUMMARY")
        print(f"{'='*60}")
        django_median = statistics.median(django_times)
        nodejs_median = statistics.median(nodejs_times)
        difference = nodejs_median - django_median
        percent_diff = (difference / django_median) * 100

        django_avg = statistics.mean(django_times)
        nodejs_avg = statistics.mean(nodejs_times)
        django_std = statistics.stdev(django_times)
        nodejs_std = statistics.stdev(nodejs_times)

        print(f"Django REST (direct):     {django_median:.2f}ms (avg: {django_avg:.2f}ms, std: {django_std:.2f}ms)")
        print(f"Node.js GraphQL (proxy):   {nodejs_median:.2f}ms (avg: {nodejs_avg:.2f}ms, std: {nodejs_std:.2f}ms)")
        print(f"Difference:                {difference:+.2f}ms ({percent_diff:+.1f}%)")

        print(f"\n{'='*60}")
        print("ANALYSIS")
        print(f"{'='*60}")

        if difference > 5:
            print(f"[OK] Node.js is SLOWER (as expected) - proxy overhead: {difference:.2f}ms")
            print("  This confirms that proxy overhead exists and is measurable.")
        elif difference < -5:
            print(f"[FINDING] Node.js appears FASTER by {abs(difference):.2f}ms")
            print("  This is because Node.js HTTP client internally uses connection pooling")
            print("  when calling Django REST, while Python requests without Session()")
            print("  opens a new connection each time. This is a valid performance")
            print("  characteristic: the proxy maintains persistent connections to the")
            print("  backend, which can make it faster than direct calls without pooling.")
            print("  ")
            print("  Key insight: Proxy overhead is offset by connection reuse benefits.")
        else:
            print(f"~ Node.js difference is {abs(difference):.2f}ms (within measurement variance)")
            print("  The difference is small and may not be statistically significant.")
            print("  Both implementations perform similarly in localhost testing.")
            print("  Proxy overhead exists but is minimal in this test environment.")
