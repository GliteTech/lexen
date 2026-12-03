"""Build the v2 Raganato files and record the five scoring artifacts in the release manifest."""

from __future__ import annotations

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from lexen.io import artifact_record, read_json_object, read_jsonl_objects, write_json_object
from lexen.models import JsonObject
from lexen.paths import (
    DATASET_ID,
    DEFAULT_REPO_ROOT,
    EXPECTED_TOTAL_ITEMS,
    MARU_SOURCE_DIR,
    MARU_XML_FILENAME,
    V2_RELEASE_ID,
)
from lexen.release import build_output_paths, write_gold_key, write_xml_with_canary
from lexen.selection import load_xml_instance_metadata
from lexen.v2_items import (
    EXCLUSIONS,
    EXCLUSIONS_SHA256,
    V1_ITEMS,
    V1_SHA256,
    V2_COUNT,
    V2_ITEMS,
    V2_SHA256,
)
from lexen.v2_sensebench import EXPORT, EXPORT_SHA256

_paths = build_output_paths(output_root=Path(), release_id=V2_RELEASE_ID)
XML = _paths.raganato_xml
GOLD = _paths.raganato_gold
MANIFEST = _paths.dataset_metadata

# The XML and gold digests were derived independently by demoting the 48 targets
# in the v1 XML and dropping their lines from the v1 key.
ARTIFACT_HASHES = {
    V2_ITEMS: V2_SHA256,
    EXCLUSIONS: EXCLUSIONS_SHA256,
    EXPORT: EXPORT_SHA256,
    XML: "ed030814337285280e786ab1a2573e7f7f350425d88febfff31fe2e4eb94a8e5",
    GOLD: "0c1e0871e6f2bb68ef0051476ec975ee02773232b83dd5692b66b64516691da1",
}


def release_manifest(repo: Path, *, raganato_root: Path) -> JsonObject:
    artifacts = []
    for path, digest in ARTIFACT_HASHES.items():
        root = raganato_root if path in (XML, GOLD) else repo
        record = artifact_record(path=root / path, relative_to=root)
        if record.sha256 != f"sha256:{digest}":
            raise ValueError(f"{path}: SHA-256 mismatch (expected {digest}, got {record.sha256})")
        artifacts.append(record.to_json_object())
    return {
        "dataset_id": DATASET_ID,
        "release_id": V2_RELEASE_ID,
        "derivation": {
            "parent_release_id": "lexen-v1",
            "parent_items": V1_ITEMS.as_posix(),
            "parent_items_sha256": f"sha256:{V1_SHA256}",
            "exclusions": EXCLUSIONS.as_posix(),
            "rule": (
                "Exclude a retained v1 target when the lemma or part of speech differs between "
                "Raganato ALL and Maru ALLamended for the same instance ID. Preserve the gold "
                "labels, row contents, and order of the remaining v1 items."
            ),
        },
        "counts": {
            "parent_items": EXPECTED_TOTAL_ITEMS,
            "excluded_from_parent": EXPECTED_TOTAL_ITEMS - V2_COUNT,
            "total_items": V2_COUNT,
        },
        "license_file": "LICENSE",
        "output_artifacts": artifacts,
    }


def build_v2_release(repo: Path) -> None:
    """Stage and validate the complete export before installing it, with the manifest last."""
    items = read_jsonl_objects(path=repo / V2_ITEMS)
    retained = {item["item_id"] for item in items}
    source = repo / MARU_SOURCE_DIR / MARU_XML_FILENAME
    original = load_xml_instance_metadata(path=source)
    if len(items) != V2_COUNT or len(retained) != V2_COUNT or not retained.issubset(original):
        raise ValueError(f"Expected {V2_COUNT} unique canonical targets in the Maru XML")

    with TemporaryDirectory(dir=repo) as temp:
        staging = Path(temp)
        write_xml_with_canary(
            source_path=source,
            output_path=staging / XML,
            removed_item_ids=original.keys() - retained,
        )
        write_gold_key(path=staging / GOLD, items=items)
        manifest = release_manifest(repo, raganato_root=staging)
        write_json_object(path=staging / MANIFEST, data=manifest)
        for relative in (XML, GOLD, MANIFEST):
            destination = repo / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            (staging / relative).replace(destination)


def verify_v2_release(repo: Path) -> JsonObject:
    # Recompute from the required paths, so deleting an entry from the manifest cannot skip a check.
    expected = release_manifest(repo, raganato_root=repo)
    actual = read_json_object(path=repo / MANIFEST)
    if actual != expected:
        raise ValueError(f"{MANIFEST} differs from the verified v2 release metadata")
    return {"release_id": V2_RELEASE_ID, "counts": expected["counts"], "status": "ok"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=DEFAULT_REPO_ROOT)
    args = parser.parse_args()
    try:
        build_v2_release(args.repo_root)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
    print(f"Built {XML}, {GOLD}, and {MANIFEST} ({V2_COUNT:,} scoring items)")
