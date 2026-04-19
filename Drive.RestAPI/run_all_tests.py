#!/usr/bin/env python3

import subprocess
import json
import argparse
import sys
import os
from datetime import datetime
from pathlib import Path

API_CONFIGS = {
    "csharp_rest": {"port": 7225, "api_type": "csharp", "protocol": "rest"},
    "csharp_graphql": {"port": 7189, "api_type": "csharp", "protocol": "graphql"},
    "django_rest": {"port": 8000, "api_type": "django", "protocol": "rest"},
    "django_graphql": {"port": 8001, "api_type": "django", "protocol": "graphql"},
    "nodejs_graphql": {"port": 3000, "api_type": "nodejs", "protocol": "graphql"}
}

def create_results_directory():
    results_dir = Path("results")
    results_dir.mkdir(exist_ok=True)

    for scenario in ["scenario_1", "scenario_2", "scenario_3", "scenario_4", "scenario_5",
                     "bandwidth", "caching", "connection_pooling"]:
        (results_dir / scenario).mkdir(exist_ok=True)

    return results_dir

def get_api_port(api_name, config=None):
    if config and api_name in config:
        return config[api_name]["port"]

    if api_name in API_CONFIGS:
        default_port = API_CONFIGS[api_name]["port"]
        response = input(f"Enter port for {api_name} (default: {default_port}): ").strip()
        return int(response) if response else default_port
    else:
        return int(input(f"Enter port for {api_name}: ").strip())

def run_setup_data():
    print("\n" + "="*60)
    print("PHASE 0: Setting up test data")
    print("="*60)

    apis_to_setup = ["csharp_rest", "csharp_graphql", "django_rest", "django_graphql"]

    for api_name in apis_to_setup:
        config = API_CONFIGS[api_name]
        print(f"\nSetting up data for {api_name}...")
        try:
            if api_name == "csharp_rest":
                subprocess.run([sys.executable, "setup_test_data.py"], check=False)
                break
        except Exception as e:
            print(f"  [WARNING] Setup failed for {api_name}: {e}")

def run_scenario_1(api_configs):
    print("\n" + "="*60)
    print("SCENARIO 1: Simple Queries")
    print("="*60)

    for api_name, config in api_configs.items():
        if config["protocol"] == "rest":
            script = "scenario_1_rest.py"
        else:
            script = "scenario_1_graphql.py"

        print(f"\nTesting {api_name}...")
        try:
            subprocess.run([
                sys.executable, script,
                "--port", str(config["port"]),
                "--api-type", config["api_type"]
            ], check=False)
        except Exception as e:
            print(f"  [ERROR] Failed to run {script}: {e}")

def run_scenario_2(api_configs):
    print("\n" + "="*60)
    print("SCENARIO 2: Complex Queries")
    print("="*60)

    for api_name, config in api_configs.items():
        if config["api_type"] in ["csharp", "django"]:
            if config["protocol"] == "rest":
                script = "scenario_2_rest.py"
            else:
                script = "scenario_2_graphql.py"

            print(f"\nTesting {api_name}...")
            try:
                subprocess.run([
                    sys.executable, script,
                    "--port", str(config["port"]),
                    "--api-type", config["api_type"]
                ], check=False)
            except Exception as e:
                print(f"  [ERROR] Failed to run {script}: {e}")

def run_scenario_3(api_configs):
    print("\n" + "="*60)
    print("SCENARIO 3: Mutations")
    print("="*60)

    for api_name, config in api_configs.items():
        if config["api_type"] in ["csharp", "django"]:
            if config["protocol"] == "rest":
                script = "scenario_3_rest.py"
            else:
                script = "scenario_3_graphql.py"

            print(f"\nTesting {api_name}...")
            try:
                subprocess.run([
                    sys.executable, script,
                    "--port", str(config["port"]),
                    "--api-type", config["api_type"]
                ], check=False)
            except Exception as e:
                print(f"  [ERROR] Failed to run {script}: {e}")

def run_scenario_4(api_configs):
    print("\n" + "="*60)
    print("SCENARIO 4: Filtering, Sorting, Pagination")
    print("="*60)

    for api_name, config in api_configs.items():
        if config["api_type"] in ["csharp", "django"]:
            if config["protocol"] == "rest":
                script = "scenario_4_rest.py"
            else:
                script = "scenario_4_graphql.py"

            print(f"\nTesting {api_name}...")
            try:
                subprocess.run([
                    sys.executable, script,
                    "--port", str(config["port"]),
                    "--api-type", config["api_type"]
                ], check=False)
            except Exception as e:
                print(f"  [ERROR] Failed to run {script}: {e}")

def run_scenario_5(api_configs):
    print("\n" + "="*60)
    print("SCENARIO 5: Load Testing")
    print("="*60)

    for api_name, config in api_configs.items():
        print(f"\nTesting {api_name}...")
        try:
            subprocess.run([
                sys.executable, "scenario_5_load_test.py",
                "--port", str(config["port"]),
                "--api-type", config["api_type"]
            ], check=False)
        except Exception as e:
            print(f"  [ERROR] Failed to run scenario_5_load_test.py: {e}")

def run_connection_pooling_analysis(api_configs):
    print("\n" + "="*60)
    print("CONNECTION POOLING ANALYSIS")
    print("="*60)

    django_rest = api_configs.get("django_rest")
    nodejs_graphql = api_configs.get("nodejs_graphql")

    if django_rest and nodejs_graphql:
        print("\nComparing Django REST vs Node.js GraphQL...")
        try:
            subprocess.run([sys.executable, "compare_django_vs_nodejs.py"], check=False)
        except Exception as e:
            print(f"  [ERROR] Failed to run compare_django_vs_nodejs.py: {e}")

def run_bandwidth_measurement(api_configs):
    print("\n" + "="*60)
    print("BANDWIDTH MEASUREMENT")
    print("="*60)

    for api_name, config in api_configs.items():
        if config["api_type"] in ["csharp", "django"]:
            print(f"\nMeasuring bandwidth for {api_name}...")
            try:
                subprocess.run([
                    sys.executable, "bandwidth_measurement.py",
                    "--port", str(config["port"]),
                    "--api-type", config["api_type"],
                    "--protocol", config["protocol"]
                ], check=False)
            except Exception as e:
                print(f"  [ERROR] Failed to run bandwidth_measurement.py: {e}")

def run_caching_performance(api_configs):
    print("\n" + "="*60)
    print("CACHING PERFORMANCE TEST")
    print("="*60)

    for api_name, config in api_configs.items():
        if config["api_type"] in ["csharp", "django"]:
            print(f"\nTesting caching for {api_name}...")
            try:
                subprocess.run([
                    sys.executable, "caching_performance_test.py",
                    "--port", str(config["port"]),
                    "--api-type", config["api_type"],
                    "--protocol", config["protocol"]
                ], check=False)
            except Exception as e:
                print(f"  [ERROR] Failed to run caching_performance_test.py: {e}")

def generate_summary_report(results_dir):
    print("\n" + "="*60)
    print("GENERATING SUMMARY REPORT")
    print("="*60)

    summary = {
        "test_run_date": datetime.now().isoformat(),
        "scenarios_completed": [],
        "results_files": []
    }

    for json_file in results_dir.rglob("*.json"):
        summary["results_files"].append(str(json_file))

    summary_file = results_dir / "test_summary.json"
    with open(summary_file, 'w') as f:
        json.dump(summary, f, indent=2)

    print(f"\nSummary report saved to: {summary_file}")
    print(f"Total result files: {len(summary['results_files'])}")

def main():
    parser = argparse.ArgumentParser(description="Master Test Runner - Execute all test scenarios")
    parser.add_argument("--config", type=str, help="Path to JSON config file with API ports")
    parser.add_argument("--scenarios", type=str, help="Comma-separated list of scenarios to run (1,2,3,4,5,pooling,bandwidth,caching)")
    parser.add_argument("--api", type=str, choices=["csharp", "django", "nodejs"], help="Run tests for specific API only")

    args = parser.parse_args()

    api_configs = API_CONFIGS.copy()
    if args.config:
        with open(args.config, 'r') as f:
            user_config = json.load(f)
            for api_name, config in user_config.items():
                if api_name in api_configs:
                    api_configs[api_name].update(config)
    else:
        print("="*60)
        print("MASTER TEST RUNNER - Interactive Mode")
        print("="*60)
        print("\nEnter API ports (press Enter for defaults):")

        for api_name in api_configs:
            default_port = api_configs[api_name]["port"]
            response = input(f"{api_name} (default: {default_port}): ").strip()
            if response:
                api_configs[api_name]["port"] = int(response)

    if args.api:
        api_configs = {k: v for k, v in api_configs.items() if v["api_type"] == args.api}

    scenarios_to_run = []
    if args.scenarios:
        scenarios_to_run = [s.strip() for s in args.scenarios.split(",")]
    else:
        scenarios_to_run = ["1", "2", "3", "4", "5", "pooling", "bandwidth", "caching"]

    results_dir = create_results_directory()

    print("\n" + "="*60)
    print("STARTING TEST EXECUTION")
    print("="*60)
    print(f"Test run started at: {datetime.now().isoformat()}")
    print(f"Scenarios to run: {', '.join(scenarios_to_run)}")
    print(f"APIs to test: {', '.join(api_configs.keys())}")

    if "setup" in scenarios_to_run or not args.scenarios:
        run_setup_data()

    if "1" in scenarios_to_run:
        run_scenario_1(api_configs)

    if "2" in scenarios_to_run:
        run_scenario_2(api_configs)

    if "3" in scenarios_to_run:
        run_scenario_3(api_configs)

    if "4" in scenarios_to_run:
        run_scenario_4(api_configs)

    if "5" in scenarios_to_run:
        run_scenario_5(api_configs)

    if "pooling" in scenarios_to_run:
        run_connection_pooling_analysis(api_configs)

    if "bandwidth" in scenarios_to_run:
        run_bandwidth_measurement(api_configs)

    if "caching" in scenarios_to_run:
        run_caching_performance(api_configs)

    generate_summary_report(results_dir)

    print("\n" + "="*60)
    print("TEST EXECUTION COMPLETE")
    print("="*60)
    print(f"Test run completed at: {datetime.now().isoformat()}")
    print(f"Results saved in: {results_dir}")

    return 0

if __name__ == "__main__":
    sys.exit(main())
