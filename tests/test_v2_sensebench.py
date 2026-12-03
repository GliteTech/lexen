import csv
import json
from pathlib import Path
from shutil import copyfile

import pytest

from lexen.paths import DEFAULT_REPO_ROOT
from lexen.v2_items import EXCLUSIONS, V2_COUNT, V2_ITEMS
from lexen.v2_sensebench import EXPORT, build_export


def test_export_from_canonical_matches_filtered_v1(tmp_path: Path) -> None:
    source = tmp_path / V2_ITEMS
    source.parent.mkdir(parents=True)
    copyfile(DEFAULT_REPO_ROOT / V2_ITEMS, source)
    build_export(tmp_path, verify=False)
    generated = (tmp_path / EXPORT).read_bytes()
    assert generated == (DEFAULT_REPO_ROOT / EXPORT).read_bytes()

    with (DEFAULT_REPO_ROOT / EXCLUSIONS).open(encoding="utf-8", newline="") as handle:
        excluded = {row["item_id"] for row in csv.DictReader(handle, delimiter="\t")}
    with (DEFAULT_REPO_ROOT / "exports/sensebench/lexen-v1/items.jsonl").open("rb") as handle:
        expected = [line for line in handle if json.loads(line)["item_id"] not in excluded]
    assert len(expected) == V2_COUNT
    assert generated.splitlines(keepends=True) == expected

    (tmp_path / EXPORT).write_bytes(b"stale")
    with pytest.raises(ValueError, match="differs from the regenerated export"):
        build_export(tmp_path, verify=True)
    assert (tmp_path / EXPORT).read_bytes() == b"stale"
