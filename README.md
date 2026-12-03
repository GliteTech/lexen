# lexEN

[![Data license: CC BY-NC 4.0](https://img.shields.io/badge/data-CC%20BY--NC%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-nc/4.0/)
[![Code license: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE-CODE)

lexEN is a lexicographer-reviewed English Word Sense Disambiguation (WSD) benchmark derived from
[Maru et al. 2022 ALL_NEW / ALLamended](sources/maru2022/original/). It is designed for evaluating
systems that assign WordNet 3.0 sense keys to ambiguous English words in context.

## Choose a dataset version

| Dataset | Scoring items | Use |
| --- | ---: | --- |
| [lexen-v1](https://github.com/GliteTech/lexen/releases/tag/lexen-v1) | 4,861 | Published release used in the [preprint](https://arxiv.org/abs/2609.17554). |
| [lexen-v2](https://github.com/GliteTech/lexen/releases/tag/lexen-v2) | 4,813 | Journal benchmark. Use for comparing archived predictions under Raganato, Maru2022, and lexEN labels. |

Maru et al. changed the target lemma or part of speech on 48 v1 items. A system run on the original
Raganato inputs and a system run on Maru's inputs could therefore choose from different WordNet
senses. V2 excludes those targets and keeps every other v1 record byte for byte, including all 211
lexEN label corrections. See the [48-item exclusion list](data/lexen-v2/lexen-v2-exclusions.tsv).

## What This Dataset Is For

Use lexEN to evaluate English all-words WSD systems against a benchmark whose highest-risk labels
were manually checked by professional lexicographers.

The primary scoring label is `labels.lexen_gold`. Each [retained v2 item](data/lexen-v2/items.jsonl)
also keeps:

* `labels.raganato_original`: the original Raganato ALL label for the same instance ID.
* `labels.maru2022`: the Maru2022 ALLamended source label.
* `labels.lexen_gold`: the lexEN label after applying the three-reviewer policy.
* `review`: review provenance for audited items.
* `glite`: coarse Glite concept mappings for labels, reviewer selections, and candidate senses,
  using the public Maru2022/lexEN coarsening subset.

## Release Counts

| Scoring set | v1 | v2 |
| --- | ---: | ---: |
| Retained benchmark items | 4,861 | 4,813 |
| Unreviewed items with Maru2022 labels | 4,554 | 4,507 |
| Reviewed items retained for scoring | 307 | 306 |
| Retained labels changed from Maru2022 | 211 | 211 |

Three lexicographers reviewed 363 of the 4,917 Maru2022 source items. Adjudication removed 56
because reviewers could not answer or reach consensus. The 48 later exclusions came from the v1
scoring set, including one reviewed item whose reviewers agreed with the Maru2022 gold.

## How lexEN Was Built

lexEN starts from Maru et al. 2022 ALL_NEW / ALLamended:

* Paper:
  [Nibbling at the Hard Core of Word Sense Disambiguation](https://aclanthology.org/2022.acl-long.324/)
  ([local PDF](sources/maru2022/papers/maru-etal-2022-nibbling-hard-core-wsd.pdf),
  [BibTeX](sources/maru2022/papers/maru-etal-2022-nibbling-hard-core-wsd.bib))
* Source repository:
  [SapienzaNLP/wsd-hard-benchmark](https://github.com/SapienzaNLP/wsd-hard-benchmark)
* Source files in this repository:
  [`sources/maru2022/original/files/`](sources/maru2022/original/files/)

The original Raganato ALL XML and gold-key files are also preserved under
[`sources/raganato/original/files/`](sources/raganato/original/files/) so every lexEN item can carry
both the original Raganato label and the Maru2022 label.

The construction process is:

1. Take Maru2022 ALLamended as the base benchmark.
2. Run a [WSD prediction panel](sources/model-panel/) over all 4,917 Maru2022 items.
3. Flag 363 suspicious items where the model panel strongly disagrees with the Maru2022 label using
   the [selection procedure](docs/selection.md).
4. Review those 363 items at [marureview.com](https://marureview.com/).
5. Give the same [reviewer brief](https://marureview.com/brief)
   ([repository copy](sources/reviews/protocols/marureview-brief-2026-05-26.md)) to three
   professional lexicographers: [Robert Farren](sources/reviews/rf-2026-05-26/),
   [Patrick White](sources/reviews/pw-2026-05-29/), and
   [Penny Hands](sources/reviews/ph-2026-06-13/).
6. Apply the [three-reviewer policy](docs/review-protocol.md):
   * keep the Maru2022 label for unreviewed items;
   * replace the label when at least two reviewers choose the same non-empty sense set;
   * remove the reviewed item when at least two reviewers mark it unanswerable;
   * remove the reviewed item when no fine-grained sense set receives two-reviewer support.
7. Build the v1 [canonical JSONL artifact](data/lexen-v1/items.jsonl),
   [Raganato-compatible export](exports/raganato/lexen-v1/),
   [SenseBench export](exports/sensebench/lexen-v1/), and
   [removed-items audit sidecar](exports/raganato/lexen-v1/lexen-v1.removed.json).
8. For the journal benchmark, exclude the 48 v1 items with changed inputs and generate the
   [v2 scoring artifacts](data/lexen-v2/README.md).

## Suspicious-Item Selection

Selection: a model panel of three families - SANDWiCH; GPT-5.5; and a CatBoost ensemble of WSD
models (ConSeC, ESCHER, BEM, MFS, gpt-5-mini) - flagged 363 items for review via an S1-S6 waterfall
(S1 55, S2 138, S3 41, S4 75, S5 48, S6 6; not flagged 4,554).

The S1-S6 waterfall classes are recomputed from committed source predictions in
[`sources/model-panel/`](sources/model-panel/). The GPT prediction files keep prompts and normalized
outputs for reproducibility, but omit transport telemetry such as provider request IDs, token
counts, costs, and latency. Operationally, bucket membership is computed from the eight GPT-5.5
variants; SANDWiCH and CatBoost participate in the modal vote, and S1 requires both to agree with
the GPT-5.5 consensus.

Selection source:

* Generated selection package:
  [`sources/selection/lexicographer_review.jsonl.gz`](sources/selection/lexicographer_review.jsonl.gz)
* Selection documentation: [`docs/selection.md`](docs/selection.md)
* Verification script: [`scripts/build_selection_source.py`](scripts/build_selection_source.py)

Selection counts:

| Suspicion Set | Items |
| --- | ---: |
| S1 | 55 |
| S2 | 138 |
| S3 | 41 |
| S4 | 75 |
| S5 | 48 |
| S6 | 6 |
| Total reviewed | 363 |

## Lexicographer Review

The review website is [https://marureview.com/](https://marureview.com/).

The exact reviewer-facing brief is preserved in:

* [`docs/labeling-process.md`](docs/labeling-process.md)
* [`sources/reviews/protocols/marureview-brief-2026-05-26.md`](sources/reviews/protocols/marureview-brief-2026-05-26.md)

Raw review exports are stored in:

* [`sources/reviews/rf-2026-05-26/`](sources/reviews/rf-2026-05-26/)
* [`sources/reviews/pw-2026-05-29/`](sources/reviews/pw-2026-05-29/)
* [`sources/reviews/ph-2026-06-13/`](sources/reviews/ph-2026-06-13/)

The [three-reviewer agreement report](reports/rf-pw-ph-2026-06-13/) is available in:

* HTML:
  [`reports/rf-pw-ph-2026-06-13/lexicographer_agreement_2026_06_13.html`](reports/rf-pw-ph-2026-06-13/lexicographer_agreement_2026_06_13.html)
* PDF:
  [`reports/rf-pw-ph-2026-06-13/lexicographer_agreement_2026_06_13.pdf`](reports/rf-pw-ph-2026-06-13/lexicographer_agreement_2026_06_13.pdf)
* Markdown:
  [`reports/rf-pw-ph-2026-06-13/lexicographer_agreement_2026_06_13.md`](reports/rf-pw-ph-2026-06-13/lexicographer_agreement_2026_06_13.md)
* Metrics JSON:
  [`reports/rf-pw-ph-2026-06-13/metrics.json`](reports/rf-pw-ph-2026-06-13/metrics.json)
* Per-item agreement JSONL:
  [`reports/rf-pw-ph-2026-06-13/per_item_agreement.jsonl`](reports/rf-pw-ph-2026-06-13/per_item_agreement.jsonl)

## Dataset Artifacts

| v2 artifact | Use |
| --- | --- |
| [Canonical items](data/lexen-v2/items.jsonl) | Full records with all three label layers, context, review evidence, and candidate senses. GitHub asset name: `lexen-v2-canonical-items.jsonl`. |
| [SenseBench export](exports/sensebench/lexen-v2/items.jsonl) | Compact records for the SenseBench loader. GitHub asset name: `items.jsonl`. |
| [Raganato XML](exports/raganato/lexen-v2/lexen-v2.data.xml) and [gold key](exports/raganato/lexen-v2/lexen-v2.gold.key.txt) | Standard WSD scoring inputs. Excluded targets remain in the XML as context words. |
| [Exclusions](data/lexen-v2/lexen-v2-exclusions.tsv) | Original and corrected lemma and part of speech for each excluded ID. |
| [Release manifest](data/lexen-v2/dataset.json) | Parent release, exclusion rule, counts, sizes, and SHA-256 hashes. |

The [v1 reviews](data/lexen-v1/reviews.jsonl) cover all 363 items reviewed. The
[v1 removal sidecar](exports/raganato/lexen-v1/lexen-v1.removed.json) records the 56 adjudication
removals. The [schema guide](docs/schema.md) describes both item formats.

## Loading The Dataset

The **v1** release is mirrored on the Hugging Face Hub at
[`GliteTech/lexen`](https://huggingface.co/datasets/GliteTech/lexen). Its default config is the
[SenseBench export](exports/sensebench/lexen-v1/items.jsonl): the same 4,861 items carrying the same
`lexen_gold` labels as the canonical artifact, reshaped for scoring, with source labels and review
flags flattened into a `metadata` struct and the candidate sense inventory left out. Pin a release
tag, because `main` moves:

```python
from datasets import load_dataset

items = load_dataset("GliteTech/lexen", split="test", revision="lexen-v1")
reviews = load_dataset("GliteTech/lexen", "reviews", split="test", revision="lexen-v1")
```

For v2, use the [canonical JSONL artifact](data/lexen-v2/items.jsonl) when you need the candidate
senses, the per-reviewer evidence or the Glite coarse mappings.

Read the canonical JSONL artifact:

```python
import json
from pathlib import Path

items_path = Path("data/lexen-v2/items.jsonl")

items = []
with items_path.open(encoding="utf-8") as handle:
    for line in handle:
        items.append(json.loads(line))

print(len(items))
print(items[0]["item_id"], items[0]["labels"]["lexen_gold"]["sense_keys"])
```

Create a simple scoring lookup:

```python
gold_by_id = {
    item["item_id"]: item["labels"]["lexen_gold"]["sense_keys"]
    for item in items
}
```

Use the [Raganato-compatible export](exports/raganato/lexen-v2/) with existing WSD evaluation tools:

```bash
python your_wsd_system.py \
  --input exports/raganato/lexen-v2/lexen-v2.data.xml \
  --output predictions.key.txt

python your_scorer.py \
  --gold exports/raganato/lexen-v2/lexen-v2.gold.key.txt \
  --predictions predictions.key.txt
```

## Example Item

This is an abbreviated retained item from [`data/lexen-v2/items.jsonl`](data/lexen-v2/items.jsonl).
The Maru2022 and original Raganato labels were `field%1:17:00::`; two reviewers selected
`field%1:15:00::`, so lexEN uses that sense as `lexen_gold`.

```json
{
  "schema_version": "lexen.item.v2",
  "item_id": "senseval2.d000.s003.t009",
  "source_dataset": "senseval2",
  "lemma": "field",
  "pos": "NOUN",
  "target": {
    "text": "fields",
    "token_index": 22
  },
  "context": {
    "preceding_sentences": [
      [
        "The", "art", "of", "change-ringing", "is", "peculiar", "to",
        "the", "English", ",", "and", ",", "like", "most", "English",
        "peculiarities", ",", "unintelligible", "to", "the", "rest",
        "of", "the", "world", "."
      ],
      ["Dorothy", "L.", "Sayers", ",", "``", "The", "Nine", "Tailors", "``"],
      ["ASLACTON", ",", "England", "--"]
    ],
    "target_sentence": [
      "Of", "all", "scenes", "that", "evoke", "rural", "England", ",",
      "this", "is", "one", "of", "the", "loveliest", ":", "An", "ancient",
      "stone", "church", "stands", "amid", "the", "fields", ",", "the",
      "sound", "of", "bells", "cascading", "from", "its", "tower", ",",
      "calling", "the", "faithful", "to", "evensong", "."
    ],
    "following_sentences": [
      [
        "The", "parishioners", "of", "St.", "Michael", "and", "All",
        "Angels", "stop", "to", "chat", "at", "the", "church", "door",
        ",", "as", "members", "here", "always", "have", "."
      ],
      [
        "In", "the", "tower", ",", "five", "men", "and", "women", "pull",
        "rhythmically", "on", "ropes", "attached", "to", "the", "same",
        "five", "bells", "that", "first", "sounded", "here", "in", "1614",
        "."
      ]
    ]
  },
  "labels": {
    "raganato_original": {
      "sense_keys": ["field%1:17:00::"]
    },
    "maru2022": {
      "sense_keys": ["field%1:17:00::"]
    },
    "lexen_gold": {
      "decision": "two_of_three_sense_agreement",
      "is_empty": false,
      "sense_keys": ["field%1:15:00::"]
    }
  },
  "review": {
    "status": "reviewed",
    "lexicographer_decision": "two_of_three_sense_agreement",
    "release_disposition": "retained",
    "suspicion_set": "S1"
  },
  "glite": {
    "labels": {
      "raganato_original": {
        "concept_ids": ["ct:ct7f56A4ZLBVYeef5CpmNfield"],
        "unmapped_sense_keys": []
      },
      "maru2022": {
        "concept_ids": ["ct:ct7f56A4ZLBVYeef5CpmNfield"],
        "unmapped_sense_keys": []
      },
      "lexen_gold": {
        "concept_ids": ["ct:ct7f56A4ZLBVYeef5CpmNfield"],
        "unmapped_sense_keys": []
      }
    }
  }
}
```

## Reproducibility

Verify the scoring files in a checkout with the command for the version you use:

```bash
uv run python scripts/verify_release.py --release lexen-v1
uv run python scripts/verify_release.py --release lexen-v2
```

The [v2 guide](data/lexen-v2/README.md) gives the build commands in order. The
[Table 5 reproduction](data/lexen-v2/table-5/README.md) verifies the three-label comparison from
archived per-item predictions. For the original review, report, and v1 build workflow, see
[CONTRIBUTING.md](CONTRIBUTING.md).

For v1 Hub maintenance, the [v1 publisher](scripts/publish_to_huggingface.py) and its
[original instructions](https://github.com/GliteTech/lexen/blob/5f167270f1d39cd73788073ae14d65c8d8ad8729/README.md#reproducibility)
are available at the pre-v2 revision. Use that revision when staging v1 so its datasheet and
citation accompany the matching data.

## Contamination Canary

Every lexEN release contains a high-entropy canary string for later training-data contamination
audits. In `lexen-v1`, it is stored in [`data/lexen-v1/dataset.json`](data/lexen-v1/dataset.json),
repeated in canonical item and review rows, carried in the SenseBench export metadata, and inserted
into the Raganato XML as an XML comment.

V2 inherits the v1 canary in its retained rows and exports. The canary is metadata. It should not be
included in WSD prompts or used as model input.

## Scope And Limitations

lexEN is an English WordNet 3.0 WSD benchmark. It is not a replacement for multilingual WSD,
entity-linking, dictionary-definition ranking, or general lexical-semantic evaluation.

Only the 363 [model-panel-suspicious](docs/selection.md) Maru2022 items were manually reviewed. The
4,554 unreviewed items kept the Maru2022 label in v1, and 4,507 of them contribute to v2 scores.

The [Glite layer](sources/glite-coarsening/) is a separate coarse-sense view. The fine-grained
WordNet scoring label remains `labels.lexen_gold.sense_keys`.

## Artifact Guide

For scoring files, hashes, and reconstruction instructions, see the
[v2 artifact guide](data/lexen-v2/README.md). For the preprint's 4,861-item data, use the
[v1 manifest](data/lexen-v1/dataset.json).

To understand how the benchmark was built, read [`docs/provenance.md`](docs/provenance.md),
[`docs/selection.md`](docs/selection.md), and [`docs/review-protocol.md`](docs/review-protocol.md).
The upstream Raganato and Maru2022 source files are preserved under
[`sources/raganato/original/`](sources/raganato/original/) and
[`sources/maru2022/original/`](sources/maru2022/original/). The committed model-panel predictions
and generated suspicious-item package are in [`sources/model-panel/`](sources/model-panel/) and
[`sources/selection/`](sources/selection/).

For audit evidence, use the reviewer brief in
[`sources/reviews/protocols/marureview-brief-2026-05-26.md`](sources/reviews/protocols/marureview-brief-2026-05-26.md),
the raw RF/PW/PH review exports in [`sources/reviews/`](sources/reviews/), the three-reviewer
agreement report in [`reports/rf-pw-ph-2026-06-13/`](reports/rf-pw-ph-2026-06-13/), and the
machine-readable source manifest in [`sources/manifest.json`](sources/manifest.json).

The rebuild and verification entry points are in [`scripts/`](scripts/); the Python package they use
is in [`src/lexen/`](src/lexen/), and release-policy tests are in [`tests/`](tests/).

## Citation

Report the dataset version and item count alongside each score. For the journal benchmark cite
*lexEN: A Lexicographer-Reviewed English WSD Evaluation Dataset*, version `lexen-v2`
([dataset citation](CITATION.cff)). For scores on the preprint benchmark cite the
[4,861-item v1 release](https://github.com/GliteTech/lexen/releases/tag/lexen-v1). Also credit the
upstream Maru et al. 2022 benchmark:

```bibtex
@inproceedings{maru-etal-2022-nibbling,
  title = {Nibbling at the Hard Core of Word Sense Disambiguation},
  author = {Maru, Marco and Conia, Simone and Bevilacqua, Michele and Navigli, Roberto},
  booktitle = {Proceedings of the 60th Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers)},
  year = {2022},
  pages = {4724--4737}
}
```

Repository citation metadata is provided in [`CITATION.cff`](CITATION.cff).

## License

Code Apache-2.0; lexEN data CC BY-NC 4.0 (inherited from Maru et al. 2022), research and
non-commercial evaluation only. Where a form accepts a single licence identifier for the dataset,
the answer is `cc-by-nc-4.0`.

lexEN separates software licensing from dataset-artifact licensing.

The Python package metadata in [`pyproject.toml`](pyproject.toml) declares Apache-2.0 because the
installable package contains only build, verification, report-generation, and test software. The
software license is [`LICENSE-CODE`](LICENSE-CODE).

The dataset citation metadata in [`CITATION.cff`](CITATION.cff) uses CC-BY-NC-4.0 because the
benchmark artifacts include upstream Maru2022 data and are released for research / non-commercial
evaluation under source-package terms recorded in [`sources/manifest.json`](sources/manifest.json),
[`LICENSE`](LICENSE), and [`NOTICE`](NOTICE).

[Maru2022 ALLamended](sources/maru2022/original/details.json) is recorded as CC-BY-NC-4.0 in the
[source manifest](sources/manifest.json). The [Maru et al. paper files](sources/maru2022/papers/)
are recorded as CC-BY-4.0. Source-package hashes and terms are part of the
[v1 release metadata](data/lexen-v1/dataset.json).

## Additional Documentation

* [`DATASHEET.md`](DATASHEET.md): dataset motivation, composition, collection, use, and maintenance.
* [`docs/provenance.md`](docs/provenance.md): end-to-end dataset lineage.
* [`docs/selection.md`](docs/selection.md): suspicious-item selection logic.
* [`docs/labeling-process.md`](docs/labeling-process.md): reviewer-facing labeling instructions.
* [`docs/review-protocol.md`](docs/review-protocol.md): three-reviewer label and removal policy.
* [`docs/reports.md`](docs/reports.md): agreement report contents.
* [`docs/schema.md`](docs/schema.md): canonical and export schemas.
* [`CHANGELOG.md`](CHANGELOG.md): release history.
* [`CONTRIBUTING.md`](CONTRIBUTING.md): issue and contribution process.
* [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md): community conduct expectations.
* [`SECURITY.md`](SECURITY.md): sensitive-reporting process.
