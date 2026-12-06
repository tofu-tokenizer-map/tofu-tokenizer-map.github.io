# T▯FU: Tokens or Fragments of UTF-8

See which characters a tokenizer really knows. TOFU shows, for every character in Unicode, whether a tokenizer keeps it as one token or breaks it into pieces of bytes.

**[Open the site](https://tofu-tokenizer-map.github.io/)** · **[Watch the demo video](https://tofu-tokenizer-map.github.io/video)** · Paper: under review at NAACL 2027 System Demonstrations

![The byte map of all of Unicode for GPT-4o](assets/bytemap.png)

## Why TOFU

**Background.** A tokenizer decides how a language model sees text. Most LLMs today use byte-level BPE: the text is turned into UTF-8 bytes, and byte sequences that show up often are merged into tokens. This means any text can be encoded.

**Problem.** It does not mean every character gets a token of its own. Outside ASCII a character is 2 to 4 bytes, and whether those bytes end up as one token depends on how often the tokenizer saw them in its training data. Characters it rarely saw are left as **fragments**: pieces of bytes that are not characters and mean nothing alone.

Take the sentence 今天天气很好😂 ("the weather is nice today"):

| Tokenizer | Tokens | What happens |
|---|---|---|
| GPT-2 (`r50k_base`) | 12 | only the two 天 are whole characters, the rest is fragments |
| GPT-4 (`cl100k_base`) | 10 | still splits 气, 很 and the emoji |
| GPT-4o (`o200k_base`) | 5 | no fragments, every token is made of complete characters |

Existing tools show how one piece of text gets split, or give statistics over a corpus. They do not answer a simpler question: **which characters does a vocabulary actually contain as whole tokens, and how are the others split?**

**Solution.** TOFU answers that straight from the vocabulary. It lays out every Unicode block by its UTF-8 bytes and marks each character as whole or split, so you can see at a glance which scripts a tokenizer was built for. It comes with 8 tokenizers and you can load your own.

**What we found with it.**

- Coverage follows language priorities more than vocabulary size. Llama 3.1 keeps 55.5% of Devanagari as whole tokens but only 6.2% of Bengali.
- For Chinese, GPT-4 has only 549 of the 20,992 characters in the main Han block as one token (2.6%). GPT-4o has 12.0%, Qwen3 40.5%, Gemma 3 45.0%.
- UTF-8 already gives non-Latin scripts more bytes. Some vocabularies add to that extra cost (GPT-4) and some absorb it (GPT-4o).
- The order of characters inside Unicode decides which Han characters share a byte prefix. Reordering the block gives small gains for small byte-level language models.

The name: "tofu" is what people call the empty box ▯ that a font shows when it is missing a character.

## What you can do

| Tab | What it shows |
|---|---|
| **Byte map** | Every character placed by its UTF-8 bytes. Blue means one whole token, grey means split. It opens on all of Unicode. Click a script to zoom in until one square is one character. Type a character or a code point in the search box to jump to it. |
| **Tokenize** | Type any text and see each token with its id and bytes. Fragments are highlighted. Below it you can browse the vocabulary by script and see how any token was built from merges. |
| **Coverage** | One table of script × tokenizer with the share of whole tokens. Pick a script to see its characters in order of frequency, coloured by how they split. Downloads as CSV. |
| **Compare** | The same text through up to four tokenizers, side by side. |

![The Han block in GPT-4, one square per character](assets/han.png)

## Tokenizers

| Shown as | Official name | Vocabulary |
|---|---|---|
| GPT-2/3 | `r50k_base` | 50k |
| GPT-4 | `cl100k_base` | 100k |
| GPT-4o | `o200k_base` | 200k |
| Llama 3.1 | `meta-llama/Llama-3.1-8B` | 128k |
| Qwen3 | `Qwen/Qwen3-8B` | 152k |
| DeepSeek-V3 | `deepseek-ai/DeepSeek-V3` | 129k |
| Gemma 3 | `google/gemma-3-4b-it` | 262k |
| Mistral v0.3 | `mistralai/Mistral-7B-v0.3` | 33k |

You can also load your own: click **Your tokenizer.json** and pick a Hugging Face `tokenizer.json` file. It is read in your browser and is not uploaded anywhere.

## Run it locally

Everything runs in the browser. There is no build step and no server code.

```bash
git clone https://github.com/tofu-tokenizer-map/tofu-tokenizer-map.github.io
cd tofu-tokenizer-map.github.io/docs
python3 -m http.server 8000
# open http://localhost:8000
```

It needs a local server because the page loads the vocabulary files with `fetch()`, which does not work from `file://`.

## How we know the numbers are right

The tokenizer in the page is our own JavaScript, so we check it against the real ones. Every check exits with an error if anything differs.

```bash
cd scripts
npm install                  # once
pip install tokenizers       # once
python3 build_hf_vocab.py    # once: downloads the five Hugging Face tokenizer.json files into scripts/hf_cache/
```

| Command | What it checks |
|---|---|
| `node check_encoder.mjs` | Our encoder gives the same tokens as tiktoken, for the 3 OpenAI tokenizers |
| `python3 check_hf.py` | Same, against the Hugging Face `tokenizers` library, for the other 5 |
| `python3 check_map.py` | The byte map and coverage numbers match an independent recount in Python |
| `node check_import.cjs` | Loading a `tokenizer.json` in the browser gives the same result as our build script |
| `node check_pack.cjs` | The background worker builds the same vocabulary as the main thread |

A character counts as "whole" when the tokenizer returns exactly one token for it on its own. This is the same rule the paper uses.

## Reproduce the paper's coverage figure

The scripts and data behind Figure 4 are in [`scripts/paper/`](scripts/paper/). Its README says which files you need to download first.

## What is in the repo

```
docs/            the website, served as it is by GitHub Pages
  index.html     the whole app: HTML, CSS and JavaScript in one file
  bpe.js         the tokenizer
  bytemap.js     the map and coverage counts
  *.json         one vocabulary file per tokenizer, plus the coverage data
scripts/         build scripts and the checks above
  paper/         scripts and data for the paper's Figure 4
assets/          screenshots for this README
HANDOFF.md       notes for whoever hosts or extends the site
```

Anything merged to `master` goes live at https://tofu-tokenizer-map.github.io/ within a minute or two.

## Where the vocabularies come from

| File | Tokenizer | Source | Licence |
|---|---|---|---|
| `r50k_base`, `cl100k_base`, `o200k_base` | OpenAI tiktoken | `gpt-tokenizer` npm package | MIT |
| `llama3.1` | Llama 3.1 | `meta-llama/Llama-3.1-8B` (byte-identical copy from `NousResearch/Meta-Llama-3.1-8B`) | Llama 3.1 Community License |
| `qwen3` | Qwen3 | `Qwen/Qwen3-8B` | Apache-2.0 |
| `deepseek-v3` | DeepSeek-V3 | `deepseek-ai/DeepSeek-V3` | DeepSeek model licence |
| `gemma3` | Gemma 3 | `google/gemma-3-4b-it` (byte-identical copy from `unsloth/gemma-3-4b-it`; all Gemma 3 sizes share this file) | Gemma Terms of Use |
| `mistral-v0.3` | Mistral v0.3 | `mistralai/Mistral-7B-v0.3` | Apache-2.0 |

Each vocabulary file has a `source` field with the repository it was built from and a sha256 prefix of the `tokenizer.json`. When the official repository is gated, `build_hf_vocab.py` downloads a public copy and refuses it unless its git object id equals the official file's.

## Cite

The paper is under review. Until it is out, please cite it like this:

```bibtex
@misc{liang2026tofu,
  title  = {TOFU: Tokens or Fragments of UTF-8? Inspecting Tokenizer Vocabularies at the Byte Level},
  author = {Liang, Junhong and Pan, Ethan and Huang, Yizhan and Sivapiromrat, Sanhanat and Koto, Fajri and Zhou, Ej},
  year   = {2026},
  note   = {Under review at NAACL 2027 System Demonstrations},
  url    = {https://tofu-tokenizer-map.github.io/}
}
```

## Licence

The code is MIT. The vocabulary files keep their own licences. Copies and the required notices are in [`docs/licenses/`](docs/licenses/) and are also served with the site:

- Llama 3.1: Llama 3.1 Community License ("Built with Llama" is shown in the page footer)
- Gemma 3: Gemma Terms of Use, including the use restrictions in Section 3.2
- DeepSeek-V3: DeepSeek License Agreement, including the use-based restrictions in Attachment A
- Qwen3, Mistral 7B v0.3: Apache-2.0
- r50k_base, cl100k_base, o200k_base: from [tiktoken](https://github.com/openai/tiktoken) (MIT), redistributed via the `gpt-tokenizer` npm package
- Logos in `docs/logos.js`: Meta, Qwen, DeepSeek, Google and Mistral AI marks from [Simple Icons](https://simpleicons.org) (CC0-1.0). The marks belong to their owners and only identify each tokenizer.

Check the Llama, Gemma and DeepSeek licence terms before you redistribute their files.

TOFU was called Byte Pair Lens before. Some internal names still use the old one.
