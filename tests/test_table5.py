import csv
import hashlib
from pathlib import Path

import pytest

from lexen.paths import DEFAULT_REPO_ROOT
from lexen.table5 import REPORT, load_gold, read_predictions, score
from lexen.v2_items import V2_ITEMS


def test_gains_from_counts_and_missing_answers() -> None:
    # Of three items, one changes from incorrect to correct. 66.7 - 33.3 would give 33.4.
    alternatives = frozenset({"akey", "another"})
    other = frozenset({"other"})
    gold = {
        "changed": (other, alternatives, alternatives),
        "unchanged": (alternatives, alternatives, alternatives),
        "missing": (alternatives, alternatives, alternatives),
    }
    answers = {"changed": "A.-Key", "unchanged": "another", "outside": "other"}
    assert score("model", gold, answers) == (
        "model",
        3,
        1,
        1,
        2,
        2,
        "33.3",
        "66.7",
        "66.7",
        "+33.3",
        "+0.0",
        "+33.3",
    )


def test_archive_validation(tmp_path: Path) -> None:
    path = tmp_path / "predictions.jsonl"
    line = b'{"item_id":"test","predicted_sense_key":null}\n'
    path.write_bytes(line)
    digest = hashlib.sha256(line).hexdigest()
    assert read_predictions(path, digest) == {"test": None}
    path.write_bytes(line * 2)
    with pytest.raises(ValueError, match="SHA-256"):
        read_predictions(path, digest)
    with pytest.raises(ValueError, match="duplicate item"):
        read_predictions(path, hashlib.sha256(line * 2).hexdigest())


def test_repository_baselines_match_published_rows() -> None:
    report = DEFAULT_REPO_ROOT / REPORT
    with (report / "inputs.tsv").open(encoding="utf-8", newline="") as handle:
        sandwich = next(
            row for row in csv.DictReader(handle, delimiter="\t") if row["system"] == "SANDWiCH"
        )
    gold, mfs = load_gold(DEFAULT_REPO_ROOT / V2_ITEMS)
    predictions = read_predictions(DEFAULT_REPO_ROOT / sandwich["path"], sandwich["sha256"])
    with (report / "scores.tsv").open(encoding="utf-8", newline="") as handle:
        published = {row[0]: row for row in csv.reader(handle, delimiter="\t")}
    for name, answers in (("MFS", mfs), ("SANDWiCH", predictions)):
        assert list(map(str, score(name, gold, answers))) == published[name]
