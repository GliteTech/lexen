# lexEN v2 scoring items

The [canonical scoring file](items.jsonl) contains 4,813 targets. To build and verify it from
the pinned v1 JSONL and exclusion list, run these commands from the repository root.

```bash
uv run python scripts/build_v2_items.py
uv run python scripts/build_v2_items.py --verify
```

Each retained record preserves its v1 bytes and position relative to the other retained records.
All 211 changes to Maru gold labels are present. The SHA-256 of the canonical JSONL is
`870e539da0e6f6e2c6b8f91c2a64fbd7d38bae511aa12c00092e781ad73f0a99`.

## Exclusion list

The [exclusion list](lexen-v2-exclusions.tsv) identifies the 48 v1 targets for which Maru et al.
changed the lemma or part of speech supplied by Raganato et al. These changes affect which WordNet
senses a system can choose. The list records inputs for preparing the journal benchmark.

From the repository root, regenerate the TSV or verify the existing file byte for byte:

```bash
uv run python scripts/build_v2_exclusions.py
uv run python scripts/build_v2_exclusions.py --verify
```

The script matches each of the 4,917 instances in [Maru ALLamended](../../sources/maru2022/original/files/ALLamended.data.xml)
to its ID in [Raganato ALL](../../sources/raganato/original/files/ALL.data.xml). It compares the
literal XML `lemma` and `pos` attributes and writes one row per difference in either attribute,
sorted by ID. Ten targets changed lemma only, 14 changed part of speech only, and 24 changed both.
The [source manifest](../../sources/manifest.json) records the input hashes.

The author workbook `The_48_items.xlsx` served as an independent check. All five TSV columns
matched the 48 rows in its `Items` sheet, columns B, F, G, I, and J, after sorting by item ID.
The workbook SHA-256 was `1ec13c1524302770736bb2d1f5dac69b8c1b1a3567d8cde8a322644fa802f68a`.
The XML files in this repository suffice to reproduce the result.

## SenseBench export

The [SenseBench JSONL](../../exports/sensebench/lexen-v2/items.jsonl) contains the same 4,813
items in canonical order. Each row is generated from the canonical v2 file with the same
converter used for v1. The retained rows are byte-identical to their v1 SenseBench records.

```bash
uv run python scripts/build_v2_sensebench.py
uv run python scripts/build_v2_sensebench.py --verify
```

The export SHA-256 is `3b0671672722716c1cab7a8a75ce3f987e858c6de3b17aea086869eccad1e658`.

## Journal Table 5

The [Table 5 reproduction instructions](table-5/README.md) identify the archived prediction
files and explain how to verify all 11 systems against the three gold layers.
