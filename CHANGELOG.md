# Changelog

All notable dataset and tooling changes are recorded here.

## lexen-v2 (release candidate)

* Exclude 48 of the 4,861 v1 scoring items whose target lemma or part of speech changed between
  Raganato ALL and Maru ALLamended. This makes frozen predictions comparable across the three gold
  layers on 4,813 items. The [exclusion list](data/lexen-v2/lexen-v2-exclusions.tsv) records each ID
  and both versions of its target.
* Preserve the bytes and order of every retained canonical row, including all 211 lexEN label
  corrections. The original review covered 363 items and removed 56 during adjudication.
* Add the [v2 release manifest and export guide](data/lexen-v2/README.md) and the
  [journal Table 5 reproduction](data/lexen-v2/table-5/README.md).

## lexen-v1 - 2026-06-13

Initial lexEN release.

* Built from Maru et al. 2022 ALL_NEW / ALLamended with original Raganato labels retained as a
  separate lineage layer.
* Reviewed 363 model-panel-suspicious items with three professional lexicographers under a shared
  reviewer brief.
* Released 4,861 retained scoring items and a removed-items audit sidecar for 56 reviewed items
  excluded from scoring.
* Changed 211 retained labels from Maru2022 according to the three-reviewer policy.
* Added canonical JSONL, Raganato-compatible, and SenseBench-compatible exports.
* Added Glite coarse-sense mappings for labels, reviewer selections, and candidate senses using the
  public Maru2022/lexEN mapping subset.
* Added the RF/PW/PH agreement report in HTML, PDF, Markdown, metrics JSON, and per-item JSONL.
* Added release verification scripts, source-manifest generation, and policy tests.

## Forthcoming

* Zenodo DOI metadata after the release archive is minted.
* Additional errata entries if users report verified label or packaging issues.
