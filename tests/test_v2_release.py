import csv
import json
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from lexen.io import read_json_object, read_jsonl_objects
from lexen.paths import DEFAULT_REPO_ROOT, MARU_SOURCE_DIR, MARU_XML_FILENAME, V2_RELEASE_ID
from lexen.release import read_gold_key
from lexen.v2_items import EXCLUSIONS, V2_COUNT, V2_ITEMS
from lexen.v2_release import GOLD, MANIFEST, XML, build_v2_release
from lexen.v2_sensebench import EXPORT
from lexen.verify import verify_release


def test_raganato_preserves_every_context_token_and_scores_canonical_keys() -> None:
    repo = DEFAULT_REPO_ROOT
    v1 = ET.parse(repo / "exports/raganato/lexen-v1/lexen-v1.data.xml").getroot()
    v2 = ET.parse(repo / XML).getroot()
    with (repo / EXCLUSIONS).open(encoding="utf-8", newline="") as handle:
        excluded = {row["item_id"] for row in csv.DictReader(handle, delimiter="\t")}
    demoted = set()
    for token in v1.iter("instance"):
        if token.attrib["id"] in excluded:
            demoted.add(token.attrib.pop("id"))
            token.tag = "wf"
    assert demoted == excluded
    assert ET.tostring(v1) == ET.tostring(v2)

    items = read_jsonl_objects(path=repo / V2_ITEMS)
    gold = read_gold_key(path=repo / GOLD)
    canonical_ids = [item["item_id"] for item in items]
    assert [token.attrib["id"] for token in v2.iter("instance")] == list(gold) == canonical_ids
    assert len(set(canonical_ids)) == V2_COUNT
    assert all(
        gold[item["item_id"]] == item["labels"]["lexen_gold"]["sense_keys"] for item in items
    )


def test_regenerate_and_verify_manifest(tmp_path: Path) -> None:
    for path in (V2_ITEMS, EXCLUSIONS, EXPORT, MARU_SOURCE_DIR / MARU_XML_FILENAME):
        destination = tmp_path / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(DEFAULT_REPO_ROOT / path, destination)
    build_v2_release(tmp_path)
    for path in (XML, GOLD, MANIFEST):
        assert (tmp_path / path).read_bytes() == (DEFAULT_REPO_ROOT / path).read_bytes()
    assert verify_release(repo_root=tmp_path, release_id=V2_RELEASE_ID)["status"] == "ok"

    manifest = read_json_object(path=tmp_path / MANIFEST)
    manifest["output_artifacts"].pop()
    (tmp_path / MANIFEST).write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="metadata"):
        verify_release(repo_root=tmp_path, release_id=V2_RELEASE_ID)

    build_v2_release(tmp_path)
    (tmp_path / GOLD).write_bytes(b"")
    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        verify_release(repo_root=tmp_path, release_id=V2_RELEASE_ID)
