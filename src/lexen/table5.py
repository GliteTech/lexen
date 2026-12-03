"""Reproduce journal Table 5 from pinned item-level predictions and lexEN v2."""

import argparse
import csv
import json
import sys
from collections.abc import Iterator, Mapping
from decimal import Decimal
from io import BytesIO, StringIO
from pathlib import Path

from lexen.io import read_pinned
from lexen.paths import DEFAULT_REPO_ROOT
from lexen.v2_items import V2_COUNT, V2_ITEMS, V2_SHA256

REPORT = V2_ITEMS.parent / "table-5"
LAYERS = ("raganato_original", "maru2022", "lexen_gold")
HEADER = (
    "system",
    "n",
    "missing",
    "raganato_correct",
    "maru_correct",
    "lexen_correct",
    "raganato_pct",
    "maru_pct",
    "lexen_pct",
    "r_to_m_pp",
    "m_to_l_pp",
    "r_to_l_pp",
)
type GoldLayers = tuple[frozenset[str], ...]


def normalize(key: str) -> str:
    """Use the paper's fine-grained key matching rule."""
    return key.lower().replace(".", "").replace("-", "")


def load_gold(path: Path) -> tuple[dict[str, GoldLayers], dict[str, str]]:
    gold: dict[str, GoldLayers] = {}
    first_sense = {}
    for line in BytesIO(read_pinned(path, V2_SHA256)):
        item = json.loads(line)
        item_id = item["item_id"]
        gold[item_id] = tuple(
            frozenset(normalize(key) for key in item["labels"][layer]["sense_keys"])
            for layer in LAYERS
        )
        first_sense[item_id] = item["candidate_sense_keys"][0]
    if len(gold) != V2_COUNT:
        raise ValueError(f"Expected {V2_COUNT} distinct scoring IDs, found {len(gold)}")
    return gold, first_sense


def read_predictions(path: Path, sha256: str) -> dict[str, str | None]:
    predictions: dict[str, str | None] = {}
    for number, line in enumerate(BytesIO(read_pinned(path, sha256)), start=1):
        try:
            if path.suffix == ".jsonl":
                row = json.loads(line)
                item_id, prediction = row["item_id"], row["predicted_sense_key"]
            else:
                item_id, prediction = line.decode("utf-8").split()
            if item_id in predictions:
                raise ValueError(f"duplicate item {item_id}")
            predictions[item_id] = prediction
        except (ValueError, KeyError) as error:
            raise ValueError(f"{path}:{number}: {error}") from error
    return predictions


def score(
    system: str, gold: Mapping[str, GoldLayers], predictions: Mapping[str, str | None]
) -> tuple[str | int, ...]:
    """Score one frozen answer per ID; absent and null answers stay in the denominator."""
    counts = [0, 0, 0]
    missing = 0
    for item_id, layers in gold.items():
        answer = predictions.get(item_id)
        if answer is None:
            missing += 1
            continue
        key = normalize(answer)
        for i, accepted in enumerate(layers):
            counts[i] += key in accepted

    n = len(gold)
    raganato, maru, lexen = counts
    deltas = (maru - raganato, lexen - maru, lexen - raganato)
    percentages = [format(Decimal(100 * count) / n, ".1f") for count in counts]
    gains = [format(Decimal(100 * delta) / n, "+.1f") for delta in deltas]
    return (system, n, missing, *counts, *percentages, *gains)


def scored_rows(repo: Path, sensebench: Path) -> Iterator[tuple[str | int, ...]]:
    gold, first_sense = load_gold(repo / V2_ITEMS)
    roots = {"lexen": repo, "sensebench": sensebench}
    with (repo / REPORT / "inputs.tsv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            path = roots[row["repository"]] / row["path"]
            predictions = read_predictions(path, row["sha256"])
            yield score(row["system"], gold, predictions)
    yield score("MFS", gold, first_sense)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sensebench", required=True, type=Path, help="path to a SenseBench checkout"
    )
    parser.add_argument(
        "--verify", action="store_true", help="compare with the checked-in scores.tsv"
    )
    args = parser.parse_args()
    output = StringIO()
    writer = csv.writer(output, delimiter="\t", lineterminator="\n")
    writer.writerow(HEADER)
    try:
        writer.writerows(scored_rows(DEFAULT_REPO_ROOT, args.sensebench))
        data = output.getvalue().encode("utf-8")
        if args.verify:
            if data != (DEFAULT_REPO_ROOT / REPORT / "scores.tsv").read_bytes():
                raise ValueError("Recomputed Table 5 differs from the checked-in scores.tsv")
            print("Verified Table 5")
        else:
            sys.stdout.buffer.write(data)
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
