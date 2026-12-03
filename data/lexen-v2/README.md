# lexEN v2 exclusion list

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
