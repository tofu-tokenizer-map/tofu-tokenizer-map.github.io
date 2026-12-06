"""Experiment 1: vocabulary coverage, 12 scripts x 8 tokenizers (corpus-free).

Every assigned character of each script block (and every fully-qualified emoji sequence) is
encoded on its own. We record how many tokens it takes and the byte length of each piece, e.g.
"3" (one whole token), "2+1", "1+2", "1+1+1". SentencePiece tokenizers (Gemma, Mistral) prepend
"▁"; that space is removed before counting, and byte-fallback pieces <0xNN> count as 1 byte.

Reads raw/ (see README.md) and data/han_level1_3500.txt. Writes data/
  chars.tsv     tokenizer, script, char, codepoints, n_bytes, n_tokens, pattern, first_piece_hex
  summary.json  whole-token rate / mean tokens per char / pattern shares per tokenizer x script,
                plus subsets (Han 3,500, Hangul KS X 1001 2,350, emoji types) and vocab checks

Usage:  python 01_coverage.py   (needs the `tokenizers` package)
"""
import collections, json, os, re, unicodedata

from tokenizers import Tokenizer

HERE = os.path.dirname(os.path.abspath(__file__))
RAW, OUT = os.path.join(HERE, "raw"), os.path.join(HERE, "data")

TOKENIZERS = ["r50k", "cl100k", "o200k", "llama3", "qwen3", "deepseek_v3", "tekken", "gemma3", "mistral"]
SCRIPTS = [  # name, ranges (inclusive)
    ("Latin ext.", [(0x00C0, 0x024F)]),
    ("Greek", [(0x0370, 0x03FF)]),
    ("Cyrillic", [(0x0400, 0x04FF)]),
    ("Hebrew", [(0x0590, 0x05FF)]),
    ("Arabic", [(0x0600, 0x06FF)]),
    ("Devanagari", [(0x0900, 0x097F)]),
    ("Bengali", [(0x0980, 0x09FF)]),
    ("Thai", [(0x0E00, 0x0E7F)]),
    ("Kana", [(0x3040, 0x30FF)]),
    ("Han", [(0x4E00, 0x9FFF)]),
    ("Hangul", [(0xAC00, 0xD7A3)]),
]
SKIP_CATS = {"Cn", "Cc", "Cs", "Co"}

# GPT-2 byte <-> unicode table
def _b2u():
    bs = list(range(33, 127)) + list(range(161, 173)) + list(range(174, 256))
    cs, n = bs[:], 0
    for b in range(256):
        if b not in bs:
            bs.append(b); cs.append(256 + n); n += 1
    return dict(zip(bs, map(chr, cs)))
U2B = {u: b for b, u in _b2u().items()}
BYTE_FALLBACK = re.compile(r"^<0x([0-9A-Fa-f]{2})>$")


def script_chars():
    for name, ranges in SCRIPTS:
        chars = [chr(cp) for lo, hi in ranges for cp in range(lo, hi + 1)
                 if unicodedata.category(chr(cp)) not in SKIP_CATS]
        yield name, chars


def emoji_seqs():
    out = []
    for line in open(os.path.join(RAW, "emoji-test.txt"), encoding="utf-8"):
        if "; fully-qualified" not in line:
            continue
        cps = [int(x, 16) for x in line.split(";")[0].split()]
        s = "".join(map(chr, cps))
        if 0x200D in cps:
            t = "ZWJ sequence"
        elif 0x20E3 in cps:
            t = "keycap"
        elif all(0x1F1E6 <= c <= 0x1F1FF for c in cps) or 0xE007F in cps:
            t = "flag"
        elif any(0x1F3FB <= c <= 0x1F3FF for c in cps):
            t = "skin tone"
        else:
            t = "single"          # one code point, possibly + FE0F
        out.append((s, t))
    return out


class Tok:
    def __init__(self, name):
        path = os.path.join(RAW, "tok", f"{name}.json")
        self.tok = Tokenizer.from_file(path)
        cfg = json.load(open(path, encoding="utf-8"))
        self.bytelevel = "ByteLevel" in json.dumps(cfg.get("pre_tokenizer")) or "ByteLevel" in json.dumps(cfg.get("decoder"))
        self.vocab = self.tok.get_vocab()
        self.vocab_bytes = {self.piece_bytes(t) for t in self.vocab}

    def piece_bytes(self, t):
        if self.bytelevel:
            try:
                return bytes(U2B[c] for c in t)
            except KeyError:          # added/special tokens
                return t.encode("utf-8")
        m = BYTE_FALLBACK.match(t)
        if m:
            return bytes([int(m.group(1), 16)])
        return t.replace("▁", " ").encode("utf-8")

    def pieces(self, strings):
        out = []
        for s, e in zip(strings, self.tok.encode_batch(strings, add_special_tokens=False)):
            ps = [self.piece_bytes(t) for t in e.tokens]
            if not self.bytelevel and ps and ps[0].startswith(b" ") and not s.startswith(" "):
                ps[0] = ps[0][1:]
            ps = [p for p in ps if p]
            out.append(ps)
        return out


def main():
    os.makedirs(OUT, exist_ok=True)
    sets = list(script_chars())
    emoji = emoji_seqs()
    han3500 = [l.strip() for l in open(os.path.join(OUT, "han_level1_3500.txt"), encoding="utf-8") if l.strip()]
    assert len(han3500) == 3500
    ksx = set()
    for c in dict(sets)["Hangul"]:
        try:
            if len(c.encode("euc_kr")) == 2:
                ksx.add(c)
        except UnicodeEncodeError:
            pass
    items = [(name, c, None) for name, cs in sets for c in cs] + [("Emoji", s, t) for s, t in emoji]
    strings = [c for _, c, _ in items]
    summary = {"n_chars": {name: len(cs) for name, cs in sets} | {"Emoji": len(emoji)},
               "unicodedata_version": unicodedata.unidata_version, "han3500": len(han3500), "hangul_ksx1001": len(ksx)}
    rows = open(os.path.join(OUT, "chars.tsv"), "w", encoding="utf-8")
    rows.write("tokenizer\tscript\tchar\tcodepoints\tn_bytes\tn_tokens\tpattern\tfirst_piece_hex\temoji_type\n")
    res = {}
    for tn in TOKENIZERS:
        T = Tok(tn)
        P = T.pieces(strings)
        mism = 0
        per = collections.defaultdict(list)
        for (script, c, et), ps in zip(items, P):
            b = c.encode("utf-8")
            if b"".join(ps) != b:
                mism += 1
            pat = "+".join(str(len(p)) for p in ps)
            per[script].append((c, len(ps), pat, et))
            rows.write(f"{tn}\t{script}\t{c}\t{' '.join('%04X' % ord(x) for x in c)}\t{len(b)}\t{len(ps)}\t{pat}\t"
                       f"{ps[0].hex() if ps else ''}\t{et or ''}\n")

        def stats(lst):
            n = len(lst)
            pats = collections.Counter(p for _, _, p, _ in lst)
            return {"n": n, "whole_rate": sum(k == 1 for _, k, _, _ in lst) / n,
                    "mean_tokens": sum(k for _, k, _, _ in lst) / n,
                    "patterns": {p: v / n for p, v in pats.most_common(8)}}
        r = {s: stats(l) for s, l in per.items()}
        r["Han 3500"] = stats([x for x in per["Han"] if x[0] in set(han3500)])
        r["Hangul KS X 1001"] = stats([x for x in per["Hangul"] if x[0] in ksx])
        for et in ["single", "skin tone", "flag", "keycap", "ZWJ sequence"]:
            r[f"Emoji: {et}"] = stats([x for x in per["Emoji"] if x[3] == et])
        # vocab-level checks (corpus-free): block characters present as exactly one vocab entry
        r["vocab_whole_han"] = sum(c.encode() in T.vocab_bytes for c in dict(sets)["Han"])
        r["vocab_whole_hangul"] = sum(c.encode() in T.vocab_bytes for c in dict(sets)["Hangul"])
        r["vocab_size"] = len(T.vocab)
        r["bytelevel"] = T.bytelevel
        r["roundtrip_mismatches"] = mism
        # Devanagari: how often is the first piece the bare lead byte E0, shared with Bengali, Thai, ...
        dev = [x for x in zip(items, P) if x[0][0] == "Devanagari"]
        r["devanagari_first_piece_bare_E0"] = sum(ps[0] == b"\xe0" for _, ps in dev) / len(dev)
        r["vocab_has_bare_E0"] = b"\xe0" in T.vocab_bytes
        res[tn] = r
        print(tn, "vocab", len(T.vocab), "bytelevel", T.bytelevel, "mismatch", mism,
              "Han whole", f"{r['Han']['whole_rate']*len(per['Han']):.0f}", "vocab_whole_han", r["vocab_whole_han"],
              "Han3500", f"{r['Han 3500']['whole_rate']:.3f}", flush=True)
    summary["results"] = res
    json.dump(summary, open(os.path.join(OUT, "summary.json"), "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
