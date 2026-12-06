# Paper scripts: vocabulary coverage (Figure 4)

These two scripts produced the coverage heatmap in the paper.

- `01_coverage.py` encodes every assigned character of eleven script blocks, and every
  fully-qualified emoji sequence, on its own with each tokenizer. It writes `data/chars.tsv`
  (one row per tokenizer and character) and `data/summary.json`.
- `plot_coverage.py` reads `data/` and draws `fig_heatmap`, `fig_han` and `fig_cases`.

## Inputs

`01_coverage.py` expects a `raw/` folder next to it. It is not in the repository.

- `raw/tok/<name>.json`: the Hugging Face `tokenizer.json` of each tokenizer, named `r50k`,
  `cl100k`, `o200k`, `llama3`, `qwen3`, `deepseek_v3`, `tekken`, `gemma3`, `mistral`. Some of
  these models are gated, so the files have to be fetched with your own access.
- `raw/emoji-test.txt`: the Unicode emoji test file.

`data/han_level1_3500.txt` (the 3,500 common Han characters) and `data/zhwiki_char_freq.tsv`
(character frequencies in Chinese Wikipedia) are included.

## Run

```
pip install tokenizers matplotlib numpy
python 01_coverage.py
python plot_coverage.py
```

## What the committed summary.json was computed with

`data/summary.json` is the file behind the figure in the paper. It records
`unicodedata_version` 13.0.0, so the blocks have 20,989 Han characters and 255 Arabic
characters. A newer Python gives 20,992 and 256. The emoji row counts 3,963 fully-qualified
emoji sequences, not code points in the emoji blocks. Latin is U+00C0 to U+024F (400
characters). Characters are passed through the full tokenizer, so a normalizer such as Qwen3's
NFC is applied.

`data/chars.tsv` is about 13 MB and is not committed. Running `01_coverage.py` creates it, and
`plot_coverage.py` needs it for `fig_han` and `fig_cases`.
