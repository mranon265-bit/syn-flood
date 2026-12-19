#!/usr/bin/env python3
"""
Send many HTTP requests to a target, each on its own fresh TCP connection,
and log the result of each one to a CSV file.

Usage:
    python3 hit_victim.py --host 192.168.122.152 --port 8000 --count 200
"""

import argparse
import csv
import http.client
import time


def send_one(host, port, timeout):
    """Open one new TCP connection, send one GET request, return a result row."""
    start = time.time()
    conn = http.client.HTTPConnection(host, port, timeout=timeout)
    try:
        conn.request("GET", "/")
        resp = conn.getresponse()
        status = resp.status
        resp.read()  # drain the body so the connection can close cleanly
        ok = True
        error = ""
    except Exception as e:
        status = ""
        ok = False
        error = str(e)
    finally:
        conn.close()  # always close, so the next request opens a NEW connection

    elapsed_ms = round((time.time() - start) * 1000, 2)
    return {
        "request_num": None,  # filled in by caller
        "status": status,
        "ok": ok,
        "elapsed_ms": elapsed_ms,
        "error": error,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", required=True, help="Target IP or hostname")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--count", type=int, default=100, help="Number of requests to send")
    parser.add_argument("--timeout", type=float, default=3.0, help="Per-request timeout in seconds")
    parser.add_argument("--out", default="results.csv", help="Output CSV file")
    args = parser.parse_args()

    fieldnames = ["request_num", "status", "ok", "elapsed_ms", "error"]
    success_count = 0

    with open(args.out, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for i in range(1, args.count + 1):
            row = send_one(args.host, args.port, args.timeout)
            row["request_num"] = i
            writer.writerow(row)
            if row["ok"]:
                success_count += 1
            print(f"[{i}/{args.count}] status={row['status']} ok={row['ok']} "
                  f"time={row['elapsed_ms']}ms {row['error']}")

    print(f"\nDone. {success_count}/{args.count} succeeded. Results saved to {args.out}")


if __name__ == "__main__":
    main()