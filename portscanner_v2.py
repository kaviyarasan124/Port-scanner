#!/usr/bin/env python3
"""
Port Scanner v2 - multi-threaded, banner grabbing, HTML + JSON report.
Use ONLY on your own machine/lab or systems you have written permission to test.

Examples:
  python portscanner_v2.py 127.0.0.1
  python portscanner_v2.py 192.168.1.10 -p 1-1024 -t 200
  python portscanner_v2.py 127.0.0.1 -p 21,22,80,443,3306 -o report
"""
import argparse
import json
import socket
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from html import escape


def parse_ports(spec):
    ports = set()
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            start, end = part.split("-")
            ports.update(range(int(start), int(end) + 1))
        elif part:
            ports.add(int(part))
    return sorted(p for p in ports if 1 <= p <= 65535)


def service_name(port):
    try:
        return socket.getservbyport(port, "tcp")
    except OSError:
        return "unknown"


def grab_banner(sock, port):
    try:
        if port in (80, 8080, 8000, 8888):
            sock.sendall(b"HEAD / HTTP/1.0\r\n\r\n")
        sock.settimeout(1.5)
        data = sock.recv(256)
        return data.decode(errors="ignore").strip().replace("\r", " ").replace("\n", " | ")
    except (socket.timeout, OSError):
        return ""


def scan_port(host, port, timeout):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            if s.connect_ex((host, port)) == 0:
                return {
                    "port": port,
                    "state": "open",
                    "service": service_name(port),
                    "banner": grab_banner(s, port),
                }
    except OSError:
        pass
    return None


def run_scan(host, ports, threads, timeout):
    results = []
    with ThreadPoolExecutor(max_workers=threads) as pool:
        futures = [pool.submit(scan_port, host, p, timeout) for p in ports]
        for f in as_completed(futures):
            r = f.result()
            if r:
                print(f"[+] {r['port']:<6} {r['service']:<14} {r['banner'][:60]}")
                results.append(r)
    return sorted(results, key=lambda r: r["port"])


def write_reports(base, host, ip, ports, results, duration):
    meta = {
        "target": host,
        "ip": ip,
        "scanned_ports": f"{ports[0]}-{ports[-1]} ({len(ports)} ports)",
        "scan_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "duration_sec": round(duration, 2),
        "open_count": len(results),
    }
    with open(f"{base}.json", "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "open_ports": results}, f, indent=2)

    rows = "".join(
        f"<tr><td>{r['port']}</td><td>{escape(r['service'])}</td>"
        f"<td>{escape(r['banner']) or '-'}</td></tr>"
        for r in results
    )
    html = f"""<!doctype html><html><head><meta charset="utf-8">
<title>Scan Report - {escape(host)}</title>
<style>
body{{font-family:Arial,sans-serif;margin:30px;background:#f5f6fa}}
h1{{color:#2c3e50}} table{{border-collapse:collapse;width:100%;background:#fff}}
th,td{{border:1px solid #ddd;padding:8px;text-align:left}}
th{{background:#2c3e50;color:#fff}} tr:nth-child(even){{background:#f2f2f2}}
.meta span{{display:inline-block;margin-right:20px}}
</style></head><body>
<h1>Port Scan Report</h1>
<p class="meta"><span><b>Target:</b> {escape(host)} ({ip})</span>
<span><b>Ports:</b> {meta['scanned_ports']}</span>
<span><b>Time:</b> {meta['scan_time']}</span>
<span><b>Duration:</b> {meta['duration_sec']}s</span>
<span><b>Open:</b> {meta['open_count']}</span></p>
<table><tr><th>Port</th><th>Service</th><th>Banner</th></tr>{rows}</table>
</body></html>"""
    with open(f"{base}.html", "w", encoding="utf-8") as f:
        f.write(html)


def main():
    ap = argparse.ArgumentParser(description="Port Scanner v2")
    ap.add_argument("target", help="IP or hostname (only systems you own/are authorized to test)")
    ap.add_argument("-p", "--ports", default="1-1024", help="e.g. 1-1024 or 22,80,443")
    ap.add_argument("-t", "--threads", type=int, default=100)
    ap.add_argument("--timeout", type=float, default=0.8)
    ap.add_argument("-o", "--output", default="scan_report", help="report file name (no extension)")
    args = ap.parse_args()

    try:
        ip = socket.gethostbyname(args.target)
    except socket.gaierror:
        print("Cannot resolve target.")
        return

    ports = parse_ports(args.ports)
    print(f"Scanning {args.target} ({ip}) - {len(ports)} ports, {args.threads} threads\n")
    start = time.time()
    results = run_scan(ip, ports, args.threads, args.timeout)
    duration = time.time() - start

    write_reports(args.output, args.target, ip, ports, results, duration)
    print(f"\nDone in {duration:.2f}s - {len(results)} open port(s)")
    print(f"Reports saved: {args.output}.html, {args.output}.json")


if __name__ == "__main__":
    main()
