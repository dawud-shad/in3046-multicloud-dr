"""Turn a failover-probe log into failover measurements.

Reads the file written by: k6 run --log-format json ... scripts/load/failover-probe.js 2> results.jsonl
and reports:
  - recovery time (RTO): fault time (or first failure) -> first success after the outage
  - failed requests and the failure window
  - throughput drop: successful requests/s during the outage vs before it
  - latency before the outage and recovery latency after it

It also writes a per-second CSV next to the input file.

Usage:
    python3 scripts/load/analyse_probe.py results.jsonl
    python3 scripts/load/analyse_probe.py results.jsonl --fault-at 2026-12-30T14:02:20Z
"""
import argparse
import csv
import json
import statistics
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path


def parse_time(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def load_requests(path):
    """Read one request per console line written by failover-probe.js."""
    requests = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line.startswith("{"):
                continue
            try:
                outer = json.loads(line)
            except json.JSONDecodeError:
                continue
            if outer.get("source") != "console":
                continue  # skip k6's own warnings
            try:
                req = json.loads(outer["msg"])
            except (KeyError, json.JSONDecodeError):
                continue
            req["time"] = parse_time(req["t"])
            req["ok"] = req.get("status") == 200
            requests.append(req)
    requests.sort(key=lambda r: r["time"])
    return requests


def percentile(values, pct):
    if not values:
        return None
    ordered = sorted(values)
    index = max(0, round(pct / 100 * len(ordered)) - 1)
    return ordered[index]


def describe_latency(values):
    if not values:
        return "no successful requests"
    return (f"median {statistics.median(values):.0f} ms, "
            f"p95 {percentile(values, 95):.0f} ms ({len(values)} requests)")


def per_second(requests):
    buckets = defaultdict(lambda: {"ok": 0, "failed": 0, "providers": defaultdict(int)})
    for r in requests:
        second = r["time"].replace(microsecond=0)
        b = buckets[second]
        if r["ok"]:
            b["ok"] += 1
            b["providers"][r.get("provider") or "unknown"] += 1
        else:
            b["failed"] += 1
    return dict(sorted(buckets.items()))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("results", help="JSON lines file from failover-probe.js")
    parser.add_argument("--fault-at", help="when the fault was injected (ISO time, UTC); "
                        "defaults to the first failed request")
    parser.add_argument("--recovery-window", type=int, default=30,
                        help="seconds after recovery used for recovery latency (default 30)")
    args = parser.parse_args()

    requests = load_requests(args.results)
    if not requests:
        raise SystemExit("No probe requests found in the file.")

    first_ok = next((r for r in requests if r["ok"]), None)
    if first_ok is None:
        raise SystemExit("No successful requests at all: is BASE_URL right?")
    baseline_provider = first_ok.get("provider")

    failures = [r for r in requests if not r["ok"] and r["time"] > first_ok["time"]]
    print(f"Requests logged:     {len(requests)} "
          f"({requests[0]['time']:%H:%M:%S} to {requests[-1]['time']:%H:%M:%S} UTC)")
    print(f"Serving at start:    {baseline_provider}")

    if not failures:
        print("No failures after the first success: no outage was recorded.")
        return

    first_failure = failures[0]["time"]
    fault_at = parse_time(args.fault_at) if args.fault_at else first_failure
    recovered = next((r for r in requests if r["ok"] and r["time"] > first_failure), None)

    print(f"Fault at:            {fault_at:%H:%M:%S.%f}"[:-3] +
          ("" if args.fault_at else "  (first failed request; pass --fault-at for the exact time)"))
    print(f"First failure:       {first_failure:%H:%M:%S.%f}"[:-3])
    print(f"Failed requests:     {len(failures)} "
          f"(last at {failures[-1]['time']:%H:%M:%S.%f}"[:-3] + ")")

    if recovered is None:
        print("Service never recovered before the test ended.")
        return

    rto = (recovered["time"] - fault_at).total_seconds()
    print(f"Recovered at:        {recovered['time']:%H:%M:%S.%f}"[:-3] +
          f"  served by {recovered.get('provider')}")
    print(f"Recovery time (RTO): {rto:.2f} s")
    if recovered.get("provider") != baseline_provider:
        print(f"Failover:            {baseline_provider} -> {recovered.get('provider')}")

    # Throughput: successful requests per second before vs during the outage.
    before = [r for r in requests if r["time"] < fault_at]
    during = [r for r in requests if fault_at <= r["time"] < recovered["time"]]
    if before:
        span_before = max((before[-1]["time"] - before[0]["time"]).total_seconds(), 1)
        ok_rate_before = sum(r["ok"] for r in before) / span_before
        span_during = max((recovered["time"] - fault_at).total_seconds(), 1e-9)
        ok_rate_during = sum(r["ok"] for r in during) / span_during
        drop = (1 - ok_rate_during / ok_rate_before) * 100 if ok_rate_before else 0
        print(f"Throughput before:   {ok_rate_before:.1f} successful requests/s")
        print(f"Throughput during:   {ok_rate_during:.1f} successful requests/s")
        print(f"Throughput drop:     {drop:.1f}% during the outage")

    # Latency before the outage and in the window after recovery.
    window_end = recovered["time"] + timedelta(seconds=args.recovery_window)
    lat_before = [r["ms"] for r in before if r["ok"]]
    lat_after = [r["ms"] for r in requests
                 if r["ok"] and recovered["time"] <= r["time"] < window_end]
    print(f"Latency before:      {describe_latency(lat_before)}")
    print(f"Recovery latency:    {describe_latency(lat_after)} "
          f"(first {args.recovery_window} s after recovery)")

    # Per-second CSV for charts.
    out_path = Path(args.results).with_suffix(".per-second.csv")
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["second_utc", "ok", "failed", "providers"])
        for second, b in per_second(requests).items():
            providers = ";".join(f"{p}={n}" for p, n in sorted(b["providers"].items()))
            writer.writerow([second.isoformat(), b["ok"], b["failed"], providers])
    print(f"Per-second data:     {out_path}")


if __name__ == "__main__":
    main()
