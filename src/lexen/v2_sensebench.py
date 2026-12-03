"""Export the canonical lexEN v2 scoring items for SenseBench."""

import argparse
import json
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from lexen.io import read_pinned, sha256_file, write_jsonl_objects
from lexen.paths import DEFAULT_REPO_ROOT
from lexen.release import sensebench_record
from lexen.v2_items import V2_COUNT, V2_ITEMS, V2_SHA256

EXPORT = Path("exports/sensebench/lexen-v2/items.jsonl")
# Independently derived from the v1 SenseBench export and the 48-ID exclusion list.
EXPORT_SHA256 = "3b0671672722716c1cab7a8a75ce3f987e858c6de3b17aea086869eccad1e658"


def build_export(repo: Path, *, verify: bool) -> None:
    source = read_pinned(repo / V2_ITEMS, V2_SHA256)
    destination = repo / EXPORT
    if not verify:
        destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=None if verify else destination.parent) as temp:
        staging = Path(temp) / destination.name
        write_jsonl_objects(
            path=staging,
            rows=(sensebench_record(item=json.loads(line)) for line in BytesIO(source)),
        )
        expected = f"sha256:{EXPORT_SHA256}"
        if sha256_file(path=staging) != expected:
            raise ValueError("Converted v2 records differ from the verified SenseBench export")
        if verify:
            if sha256_file(path=destination) != expected:
                raise ValueError(f"{destination} differs from the regenerated export")
        else:
            staging.replace(destination)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="check the existing export")
    args = parser.parse_args()
    try:
        build_export(DEFAULT_REPO_ROOT, verify=args.verify)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
    action = "Verified" if args.verify else "Built"
    print(f"{action} {EXPORT} ({V2_COUNT:,} items, SHA-256 {EXPORT_SHA256})")
