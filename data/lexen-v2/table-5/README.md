# Reproduce journal Table 5

[Scores](scores.tsv) gives the number of correct predictions, accuracy under each gold layer,
and paired accuracy differences for all 11 systems. Every column uses the same 4,813 targets
in the [lexEN v2 scoring file](../items.jsonl).

## Run the scorer

From the lexEN repository root, supply the path to a local SenseBench checkout containing the
archived predictions. The [input manifest](inputs.tsv) lists the exact paths and SHA-256 hashes.
To prepare a separate checkout containing only the nine required SenseBench files:

```sh
git clone -c core.autocrlf=false --filter=blob:none --no-checkout https://github.com/GliteTech/sensebench.git ../sensebench-table5
awk -F '\t' '$2 == "sensebench" { print "/" $3 }' data/lexen-v2/table-5/inputs.tsv |
  git -C ../sensebench-table5 sparse-checkout set --no-cone --stdin
git -C ../sensebench-table5 checkout --detach 09b1b65fea3242eecf16e1c723801e5707ca2da5
```

Print the TSV or check the published values byte for byte:

```sh
uv run python scripts/score_table5.py --sensebench ../sensebench-table5
uv run python scripts/score_table5.py --sensebench ../sensebench-table5 --verify
```

## Scoring

Join each archived answer to the scoring file by item ID. Compare its fine-grained WordNet
sense key with every accepted key in each of the Raganato, Maru2022, and lexEN gold layers.
For this table, comparison lowercases keys and removes periods and hyphens. A match with any
accepted key earns one correct answer. Missing or null predictions count as incorrect under all
three layers. SANDWiCH has seven missing predictions in the scoring set.

The six language-model rows use the stored final prediction from the named p001 run, including
the recorded fallback for Claude-Fable-5. ConSeC, ESCHER, and BEM use the archived SenseBench
key files. SANDWiCH uses the key file distributed with lexEN. The most-frequent-sense (MFS)
baseline takes the first frequency-ordered WordNet sense in each v2 item's `candidate_sense_keys`.

Accuracy is 100 times the correct count divided by 4,813. Each gain in percentage points is
100 times the difference in the two correct counts divided by 4,813. Values are rounded once
to one decimal for display. R, M, and L in the column names denote Raganato, Maru2022, and lexEN.
