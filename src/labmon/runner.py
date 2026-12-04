"""Runs the checks listed in the config, saves results, prints a summary."""
import argparse
from typing import List

from labmon import checks
from labmon.checks import CheckResult
from labmon.config import load_config
from labmon.db import init_db, save_results

# Defaults used if a threshold is missing from the config
DEFAULT_THRESHOLDS = {
    "disk_percent_max": 90,
    "cpu_percent_max": 85,
    "memory_percent_max": 90,
}


def run_host(host_cfg: dict, thresholds: dict) -> List[CheckResult]:
    """Run every check listed for one host."""
    t = {**DEFAULT_THRESHOLDS, **thresholds}
    name = host_cfg["name"]
    address = host_cfg.get("address", "127.0.0.1")
    results = []
    for check in host_cfg.get("checks", []):
        if check == "ping":
            results.append(checks.check_ping(name, address))
        elif check == "disk":
            results.append(checks.check_disk(name, t["disk_percent_max"]))
        elif check == "cpu":
            results.append(checks.check_cpu(name, t["cpu_percent_max"]))
        elif check == "memory":
            results.append(checks.check_memory(name, t["memory_percent_max"]))
        elif check == "port":
            results.append(checks.check_port(name, address, host_cfg["port"]))
        else:
            raise ValueError(f"Unknown check '{check}' for host '{name}'")
    return results


def run_all(config: dict) -> List[CheckResult]:
    results = []
    for host_cfg in config["hosts"]:
        results.extend(run_host(host_cfg, config["thresholds"]))
    return results


def print_summary(results: List[CheckResult]) -> None:
    print(f"{'HOST':<22}{'CHECK':<12}{'STATUS':<8}VALUE")
    print("-" * 56)
    for r in results:
        status = "OK" if r.ok else "FAIL"
        print(f"{r.host:<22}{r.check:<12}{status:<8}{r.value}")
    failures = sum(1 for r in results if not r.ok)
    print(f"\n{len(results)} checks run, {failures} failed")


def main() -> None:
    parser = argparse.ArgumentParser(description="Lab Health Monitor")
    parser.add_argument("--config", default="config/config.yaml")
    parser.add_argument("--db", default="labmon.db")
    args = parser.parse_args()

    config = load_config(args.config)
    results = run_all(config)
    conn = init_db(args.db)
    save_results(conn, results)
    print_summary(results)


if __name__ == "__main__":
    main()
