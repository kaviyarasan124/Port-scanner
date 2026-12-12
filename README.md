# Port Scanner

A multi-threaded TCP port scanner built with Python. It detects open ports, identifies services, grabs banners, and generates HTML and JSON reports.

> **Disclaimer:** For educational use only. Scan only systems you own or have written permission to test.

## Features

- Multi-threaded scanning (configurable thread count)
- Service name detection (e.g. 80 -> http)
- Banner grabbing for service/version clues
- HTML and JSON report generation
- Command-line options (ports, threads, timeout, output name)

## Requirements

- Python 3.8+
- No external libraries (standard library only)

## Usage

```
python portscanner_v2.py <target> [-p PORTS] [-t THREADS] [--timeout SECONDS] [-o OUTPUT]
```

Examples:

```
python portscanner_v2.py 127.0.0.1
python portscanner_v2.py 127.0.0.1 -p 1-1024 -t 300 --timeout 0.3 -o report
python portscanner_v2.py 127.0.0.1 -p 22,80,443,3306
```

| Option | Description | Default |
|---|---|---|
| `target` | IP or hostname | required |
| `-p, --ports` | Range or list (e.g. `1-1024`, `22,80`) | `1-1024` |
| `-t, --threads` | Number of threads | `100` |
| `--timeout` | Socket timeout in seconds | `0.8` |
| `-o, --output` | Report file name (no extension) | `scan_report` |

## Version Comparison

Tested on localhost, ports 1-1024, same 5 open ports in every run.

| Version | Method | Time |
|---|---|---|
| v2 | 100 threads, timeout 0.8 | 4.88 s |
| v2 (tuned) | 300 threads, timeout 0.3 | 1.91 s |

## Sample Output

```
[+] 80     http           HTTP/1.1 403 Forbidden ...
[+] 135    epmap
[+] 445    microsoft-ds

Done in 1.91s - 5 open port(s)
Reports saved: scan_report.html, scan_report.json
```


## Project Structure

```
Port-scanner/
├── PORTSCANNER_V1.py   # basic sequential scanner
├── portscanner_v2.py   # threaded scanner with reports
├── .gitignore
└── README.md
```

## Roadmap

- [ ] Risky port highlighting (21, 23, 445, 3389)
- [ ] Subnet scan (CIDR) to find live hosts
- [ ] Custom service dictionary for unknown ports
- [ ] GUI or web dashboard

## License

MIT
