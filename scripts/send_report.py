"""POST the generated JSON report to the local report receiver."""
import argparse
from pathlib import Path
from urllib.request import Request, urlopen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", default="reports/test-report.json")
    parser.add_argument("--url", default="http://host.docker.internal:5001/report")
    args = parser.parse_args()

    request = Request(
        args.url,
        data=Path(args.report).read_bytes(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urlopen(request, timeout=15) as response:
        print(f"Sent to {args.url}: HTTP {response.status} {response.read().decode().strip()}")


if __name__ == "__main__":
    main()
