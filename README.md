# Botanical Plot Tag Reconciler

Compare labeled plants in two synthetic inventories and flag duplicate tags, moves, and record mismatches.

![Terminal capture from the bundled sample run](docs/demo.webp)

## Run

Use Python 3.11 or newer. The tools use only the Python standard library.

```sh
python app.py sample.json
python app.py sample.json --json
```

Save a JSON object with previous and current arrays. Each row contains tag, plot, plant, and status. Tags match after trimming spaces and converting to uppercase. Plot, plant, and status preserve case and spelling after trimming.

A uniquely matched tag can appear in both the move list and the record-change list. Duplicate tags appear with one-based source row numbers so you can inspect the ambiguity. Added and missing tags are reported separately. The bundled sample includes all five exception types.

Run `python check.py` to verify the bundled sample and edge cases.
