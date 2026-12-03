import csv
import subprocess
import sys

from lexen.paths import DEFAULT_REPO_ROOT


def test_exclusions_reproduce_from_upstream_xml() -> None:
    subprocess.run(
        [sys.executable, "scripts/build_v2_exclusions.py", "--verify"],
        cwd=DEFAULT_REPO_ROOT,
        check=True,
    )
    path = DEFAULT_REPO_ROOT / "data/lexen-v2/lexen-v2-exclusions.tsv"
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    ids = [row["item_id"] for row in rows]
    assert ids == sorted(set(ids))
    assert len(ids) == 48
    assert sum(row["original_lemma"] != row["corrected_lemma"] for row in rows) == 34
    assert sum(row["original_pos"] != row["corrected_pos"] for row in rows) == 38
