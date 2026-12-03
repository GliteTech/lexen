import csv
import json
from pathlib import Path

import pytest

from lexen.paths import DEFAULT_REPO_ROOT
from lexen.v2_items import EXCLUSIONS, V1_ITEMS, V2_ITEMS, build_items


def test_v2_is_the_exact_ordered_subset(tmp_path: Path) -> None:
    for source in (V1_ITEMS, EXCLUSIONS):
        (tmp_path / source).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / source).symlink_to(DEFAULT_REPO_ROOT / source)
    build_items(tmp_path, verify=False)
    build_items(DEFAULT_REPO_ROOT, verify=True)
    generated = (tmp_path / V2_ITEMS).read_bytes()
    assert generated == (DEFAULT_REPO_ROOT / V2_ITEMS).read_bytes()

    with (tmp_path / EXCLUSIONS).open(encoding="utf-8") as handle:
        excluded = {row["item_id"] for row in csv.DictReader(handle, delimiter="\t")}
    with (tmp_path / V1_ITEMS).open("rb") as handle:
        expected = [line for line in handle if json.loads(line)["item_id"] not in excluded]
    assert generated.splitlines(keepends=True) == expected
    rows = [json.loads(line) for line in expected]
    assert len(rows) == len({row["item_id"] for row in rows}) == 4813
    assert (
        sum(
            set(row["labels"]["lexen_gold"]["sense_keys"])
            != set(row["labels"]["maru2022"]["sense_keys"])
            for row in rows
        )
        == 211
    )

    (tmp_path / V2_ITEMS).write_bytes(b"stale")
    with pytest.raises(ValueError, match="SHA-256"):
        build_items(tmp_path, verify=True)
    (tmp_path / EXCLUSIONS).unlink()
    (tmp_path / EXCLUSIONS).write_bytes(b"truncated")
    with pytest.raises(ValueError, match="SHA-256"):
        build_items(tmp_path, verify=False)
    assert (tmp_path / V2_ITEMS).read_bytes() == b"stale"
