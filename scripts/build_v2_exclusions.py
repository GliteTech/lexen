"""List Maru targets whose lemma or part of speech differs from Raganato ALL."""

import argparse
import csv
from io import StringIO
from pathlib import Path

from lexen.paths import (
    DEFAULT_REPO_ROOT,
    MARU_SOURCE_DIR,
    MARU_XML_FILENAME,
    RAGANATO_SOURCE_DIR,
    RAGANATO_XML_FILENAME,
)
from lexen.selection import load_xml_instance_metadata

OUTPUT = Path("data/lexen-v2/lexen-v2-exclusions.tsv")


def build_tsv() -> bytes:
    original = load_xml_instance_metadata(
        path=DEFAULT_REPO_ROOT / RAGANATO_SOURCE_DIR / RAGANATO_XML_FILENAME
    )
    amended = load_xml_instance_metadata(
        path=DEFAULT_REPO_ROOT / MARU_SOURCE_DIR / MARU_XML_FILENAME
    )
    buffer = StringIO()
    writer = csv.writer(buffer, delimiter="\t", lineterminator="\n")
    writer.writerow(
        ("item_id", "original_lemma", "original_pos", "corrected_lemma", "corrected_pos")
    )
    for item_id, maru in sorted(amended.items()):
        if item_id not in original:
            raise ValueError(f"Maru instance {item_id} has no Raganato source")
        raganato = original[item_id]
        if raganato["lemma"] != maru["lemma"] or raganato["pos"] != maru["pos"]:
            writer.writerow(
                (item_id, raganato["lemma"], raganato["pos"], maru["lemma"], maru["pos"])
            )
    return buffer.getvalue().encode("utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--verify", action="store_true", help="compare the existing TSV byte for byte"
    )
    args = parser.parse_args()
    content = build_tsv()
    path = DEFAULT_REPO_ROOT / OUTPUT
    if args.verify:
        if not path.is_file() or path.read_bytes() != content:
            raise SystemExit(f"{OUTPUT} is missing or differs from the XML comparison")
        print(f"Verified {OUTPUT}")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
