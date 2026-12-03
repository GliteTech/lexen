"""Build the journal scoring set by copying retained lexEN v1 rows verbatim."""

import argparse
import csv
import hashlib
import json
from io import BytesIO, StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from lexen.io import read_pinned
from lexen.paths import DEFAULT_REPO_ROOT

V1_ITEMS = Path("data/lexen-v1/items.jsonl")
EXCLUSIONS = Path("data/lexen-v2/lexen-v2-exclusions.tsv")
V2_ITEMS = Path("data/lexen-v2/items.jsonl")

# Pinned bytes of the v1 release, the upstream XML comparison, and the verified trial.
V1_SHA256 = "2b0db0220b94588b9ddd070fe882c6df4f69915078d06c4f74a3bcf2241eb627"
EXCLUSIONS_SHA256 = "5983b496db2f015656fb1edb82da5c604f107af34ec8240966e59e9a76022a39"
V2_SHA256 = "870e539da0e6f6e2c6b8f91c2a64fbd7d38bae511aa12c00092e781ad73f0a99"
V2_COUNT = 4813


def build_items(repo: Path, *, verify: bool) -> None:
    exclusion_text = read_pinned(repo / EXCLUSIONS, EXCLUSIONS_SHA256).decode("utf-8")
    excluded = {row["item_id"] for row in csv.DictReader(StringIO(exclusion_text), delimiter="\t")}
    source = read_pinned(repo / V1_ITEMS, V1_SHA256)
    result = BytesIO()
    for line in BytesIO(source):
        if json.loads(line)["item_id"] not in excluded:
            result.write(line)

    data = result.getvalue()
    if hashlib.sha256(data).hexdigest() != V2_SHA256:
        raise ValueError("Regenerated items differ from the verified v2 trial")

    destination = repo / V2_ITEMS
    if verify:
        read_pinned(destination, V2_SHA256)
        return

    # Replace only a fully validated file, including on interrupted or concurrent builds.
    with TemporaryDirectory(dir=destination.parent) as temp:
        staging = Path(temp) / destination.name
        staging.write_bytes(data)
        staging.replace(destination)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--verify", action="store_true", help="rebuild in memory and check the on-disk file"
    )
    args = parser.parse_args()
    try:
        build_items(DEFAULT_REPO_ROOT, verify=args.verify)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
    action = "Verified" if args.verify else "Built"
    print(f"{action} {V2_ITEMS} ({V2_COUNT:,} items, SHA-256 {V2_SHA256})")
