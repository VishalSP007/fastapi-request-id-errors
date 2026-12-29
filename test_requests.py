import json
import httpx

BASE_URL = "http://127.0.0.1:8000"

requests_to_run = [
    ("GET", "/orders/1", {}),
    ("GET", "/orders/99", {"X-Request-ID": "client-trace-42"}),
    ("GET", "/crash", {}),
]

with httpx.Client(base_url=BASE_URL) as client:
    for method, path, headers in requests_to_run:
        res = client.request(method, path, headers=headers)
        print(f"=== {method} {path} -> {res.status_code} ===")
        print(f"X-Request-ID: {res.headers.get('x-request-id')}")
        print(json.dumps(res.json(), indent=2))
        print()
