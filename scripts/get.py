"""Tiny curl replacement: python3 scripts/get.py /healthz  (prints body, exits 1 on failure)."""
import sys
import urllib.request

try:
    print(urllib.request.urlopen("http://127.0.0.1:8080" + sys.argv[1], timeout=2).read().decode())
except Exception as e:
    print(f"request failed: {e}", file=sys.stderr)
    sys.exit(1)
