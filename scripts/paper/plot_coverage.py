"""Figures for Experiment 1 (vocabulary coverage). Reads data/summary.json and data/chars.tsv.

  fig_heatmap.{pdf,png}   whole-token rate, 12 scripts (+ common subsets) x 8 tokenizers
  fig_han.{pdf,png}       3,500 common Han characters: whole-token rate by frequency rank + decomposition
  fig_cases.{pdf,png}     emoji tokens by type, Hangul (all vs KS X 1001), Devanagari decomposition
"""
import csv, json, os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "data")
S = json.load(open(os.path.join(D, "summary.json"), encoding="utf-8"))
R = S["results"]
TOKS = ["r50k", "cl100k", "o200k", "llama3", "qwen3", "deepseek_v3", "gemma3", "mistral"]
# Tekken (Mistral Small 3) is in data/ but left out of the paper for now; add "tekken" after
# "deepseek_v3" to include it.
NAMES = {"r50k": "GPT-2", "cl100k": "GPT-4", "o200k": "GPT-4o", "llama3": "Llama 3", "qwen3": "Qwen3",
         "deepseek_v3": "DeepSeek-V3", "gemma3": "Gemma 3", "mistral": "Mistral v0.3",
         "tekken": "Tekken (Mistral)"}
CAT = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
# 9 tokenizers but 8 hues: the two Mistral tokenizers share red; Tekken is told apart by a dashed
# line / hatched bars (composite encoding instead of a 9th hue).
COLOR = dict(zip(["r50k", "cl100k", "o200k", "llama3", "qwen3", "deepseek_v3", "gemma3", "mistral"], CAT))
COLOR["tekken"] = COLOR["mistral"]           # colour follows the entity, not the column position
DASH = {t: ("--" if t == "tekken" else "-") for t in TOKS}
HATCH = {t: ("////" if t == "tekken" else None) for t in TOKS}
INK, INK2, MUTED, GRID, BASE = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7"
plt.rcParams.update({"font.family": "Helvetica", "font.size": 8, "axes.edgecolor": BASE, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.dpi": 200, "savefig.bbox": "tight"})


def save(fig, name):
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(HERE, f"{name}.{ext}"))
    plt.close(fig)


# ------------------------------------------------------------ heatmap
# ACL style: full text width (figure*, 6.3 in), Times, no title (the caption carries it), fonts embedded.
rows = [("Latin ext.", "Latin ext."), ("Greek", "Greek"), ("Cyrillic", "Cyrillic"), ("Hebrew", "Hebrew"),
        ("Arabic", "Arabic"), ("Devanagari", "Devanagari"), ("Bengali", "Bengali"), ("Thai", "Thai"),
        ("Kana", "Kana"), ("Han", "Han (all)"), ("Han 3500", "Han (3,500 common)"),
        ("Hangul", "Hangul (all)"), ("Hangul KS X 1001", "Hangul (KS X 1001)"), ("Emoji", "Emoji sequences")]
TOKNAME = {"r50k": "r50k_base\n(GPT-2)", "cl100k": "cl100k_base\n(GPT-4)", "o200k": "o200k_base\n(GPT-4o)",
           "llama3": "Llama 3.1", "qwen3": "Qwen3", "deepseek_v3": "DeepSeek-V3", "gemma3": "Gemma 3",
           "mistral": "Mistral v0.3", "tekken": "Tekken\n(Mistral)"}
M = np.array([[R[t][k]["whole_rate"] * 100 for t in TOKS] for k, _ in rows])
N = [R[TOKS[0]][k]["n"] for k, _ in rows]
acl = {"font.family": "Times New Roman", "mathtext.fontset": "stix", "font.size": 8, "pdf.fonttype": 42,
       "ps.fonttype": 42, "savefig.pad_inches": 0.02}
with plt.rc_context(acl):
    fig, ax = plt.subplots(figsize=(6.3, 2.75))
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list(
        "blue", ["#fcfcfb", "#cde2fb", "#86b6ef", "#3987e5", "#256abf", "#104281", "#0d366b"])
    ax.imshow(M, cmap=cmap, vmin=0, vmax=100, aspect="auto")
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            v = M[i, j]
            ax.text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=7, color="#ffffff" if v > 55 else INK)
        ax.text(len(TOKS) - 0.5 + 0.12, i, f"{N[i]:,}", ha="left", va="center", fontsize=7, color=INK2)
    ax.text(len(TOKS) - 0.5 + 0.12, -0.85, "$n$", ha="left", va="center", fontsize=7.5, color=INK2)
    for y in (8.5, 10.5, 12.5):               # separate the large-block groups
        ax.axhline(y, color="#ffffff", lw=2.2)
    ax.xaxis.tick_top()
    ax.set_xticks(range(len(TOKS)), [TOKNAME[t] for t in TOKS], fontsize=7.5, color=INK)
    ax.set_yticks(range(len(rows)), [l for _, l in rows], fontsize=7.5, color=INK)
    ax.tick_params(length=0, pad=2)
    for sp in ax.spines.values():
        sp.set_visible(False)
    save(fig, "fig_heatmap")

# single-column version (3.03 in): shorter labels, smaller cells
COLNAME = {"r50k": "r50k", "cl100k": "cl100k", "o200k": "o200k", "llama3": "Llama 3.1", "qwen3": "Qwen3",
           "deepseek_v3": "DeepSeek-V3", "gemma3": "Gemma 3", "mistral": "Mistral v0.3",
           "tekken": "Tekken"}
short = ["Latin ext.", "Greek", "Cyrillic", "Hebrew", "Arabic", "Devanagari", "Bengali", "Thai", "Kana",
         "Han (all)", "Han (common)", "Hangul (all)", "Hangul (common)", "Emoji"]
with plt.rc_context(acl):
    fig, ax = plt.subplots(figsize=(2.72, 2.75))  # 9 columns
    ax.imshow(M, cmap=cmap, vmin=0, vmax=100, aspect="auto")
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            v = M[i, j]
            ax.text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=4.9, color="#ffffff" if v > 55 else INK)
        ax.text(len(TOKS) - 0.5 + 0.1, i, f"{N[i]:,}", ha="left", va="center", fontsize=5.5, color=INK2)
    ax.text(len(TOKS) - 0.5 + 0.1, -0.75, "$n$", ha="left", va="bottom", fontsize=6, color=INK2)
    for y in (8.5, 10.5, 12.5):
        ax.axhline(y, color="#ffffff", lw=1.6)
    ax.xaxis.tick_top()
    ax.set_xticks(range(len(TOKS)), [COLNAME[t] for t in TOKS], fontsize=6.3, color=INK,
                  rotation=45, ha="left", rotation_mode="anchor")
    ax.set_yticks(range(len(rows)), short, fontsize=6.3, color=INK)
    ax.tick_params(length=0, pad=1.5)
    for sp in ax.spines.values():
        sp.set_visible(False)
    save(fig, "fig_heatmap_col")

# ------------------------------------------------------------ Han zoom
freq = {}
for i, line in enumerate(open(os.path.join(D, "zhwiki_char_freq.tsv"), encoding="utf-8")):
    freq[line.split("\t")[0]] = i
pat = {t: {} for t in TOKS}
for r in csv.DictReader(open(os.path.join(D, "chars.tsv"), encoding="utf-8"), delimiter="\t"):
    if r["script"] == "Han" and r["tokenizer"] in pat:
        pat[r["tokenizer"]][r["char"]] = r["pattern"]
han_list = [l.strip() for l in open(os.path.join(D, "han_level1_3500.txt"), encoding="utf-8") if l.strip()]
order = sorted(han_list, key=lambda c: freq.get(c, 10 ** 9))
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 2.8), gridspec_kw={"width_ratios": [1.5, 1]})
k = np.arange(1, len(order) + 1)
ends = []
for t in TOKS:
    col = COLOR[t]
    whole = np.array([pat[t][c] == "3" for c in order], float)
    y = np.cumsum(whole) / k * 100
    a1.plot(k, y, color=col, lw=1.6, ls=DASH[t])
    ends.append((y[-1], NAMES[t], col))
ends.sort()
last = -99
for y, n, col in ends:                     # direct labels, nudged apart
    yy = max(y, last + 5.8); last = yy
    a1.text(3560, yy, f"{n} {y:.0f}%", color=INK2, fontsize=6.5, va="center")
    a1.plot([3500, 3550], [y, yy], color=col, lw=0.8)
a1.set_xlim(1, 3500); a1.set_ylim(-2, 104)
a1.set_xlabel("top-k common characters, ranked by zh Wikipedia frequency")
a1.set_ylabel("whole-token rate within top-k (%)")
a1.grid(axis="y", color=GRID, lw=0.6); a1.set_axisbelow(True)
a1.set_title("Common Han characters", fontsize=8.5, color=INK, loc="left")
PATS = ["3", "2+1", "1+2", "1+1+1"]
PCOL = ["#2a78d6", "#1baf7a", "#eda100", "#e34948"]
yl = np.arange(len(TOKS))
left = np.zeros(len(TOKS))
for p, col in zip(PATS, PCOL):
    v = np.array([sum(pat[t][c] == p for c in han_list) / 35 for t in TOKS])
    a2.barh(yl, v, left=left, color=col, edgecolor="#fcfcfb", lw=1, height=0.7, label={"3": "whole (3)"}.get(p, p))
    left += v
a2.set_yticks(yl, [NAMES[t] for t in TOKS]); a2.invert_yaxis()
a2.set_xlim(0, 100); a2.set_xlabel("% of the 3,500 characters")
a2.tick_params(axis="y", length=0)
a2.legend(ncol=4, fontsize=6.5, frameon=False, loc="lower left", bbox_to_anchor=(-0.05, 1.0), handlelength=1, columnspacing=0.8)
a2.set_title("Byte split of each character", fontsize=8.5, color=INK, loc="left", pad=16)
fig.tight_layout(w_pad=6)
save(fig, "fig_han")

# ------------------------------------------------------------ case studies
fig, (b1, b2, b3) = plt.subplots(1, 3, figsize=(7.4, 2.9))
types = ["single", "skin tone", "flag", "keycap", "ZWJ sequence"]
x = np.arange(len(types)); w = 0.8 / len(TOKS)
for j, t in enumerate(TOKS):
    b1.bar(x - 0.4 + w * (j + 0.5), [R[t][f"Emoji: {e}"]["mean_tokens"] for e in types], w * 0.9, color=COLOR[t],
           hatch=HATCH[t], edgecolor="#fcfcfb" if HATCH[t] else None, lw=0, label=NAMES[t])
b1.set_xticks(x, ["single", "skin\ntone", "flag", "keycap", "ZWJ"])
b1.set_ylabel("mean tokens per emoji"); b1.grid(axis="y", color=GRID, lw=0.6); b1.set_axisbelow(True)
b1.set_title("Emoji by type", fontsize=8.5, color=INK, loc="left")
yl = np.arange(len(TOKS))
b2.barh(yl - 0.18, [R[t]["Hangul KS X 1001"]["whole_rate"] * 100 for t in TOKS], 0.34, color="#2a78d6", label="2,350 common (KS X 1001)")
b2.barh(yl + 0.18, [R[t]["Hangul"]["whole_rate"] * 100 for t in TOKS], 0.34, color="#86b6ef", label="all 11,172 syllables")
b2.set_yticks(yl, [NAMES[t] for t in TOKS]); b2.invert_yaxis(); b2.tick_params(axis="y", length=0)
b2.set_xlim(0, 100); b2.set_xlabel("whole-token rate (%)")
b2.legend(fontsize=6.5, frameon=False, loc="upper right")
b2.set_title("Hangul syllables", fontsize=8.5, color=INK, loc="left")
dpats = ["3", "2+1", "1+1+1"]
left = np.zeros(len(TOKS))
for p, col in zip(dpats, ["#2a78d6", "#1baf7a", "#e34948"]):
    v = np.array([R[t]["Devanagari"]["patterns"].get(p, 0) * 100 for t in TOKS])
    b3.barh(yl, v, left=left, color=col, edgecolor="#fcfcfb", lw=1, height=0.7, label={"3": "whole (3)"}.get(p, p))
    left += v
rest = 100 - left
b3.barh(yl, rest, left=left, color="#c3c2b7", edgecolor="#fcfcfb", lw=1, height=0.7, label="other")
b3.set_yticks(yl, [""] * len(TOKS)); b3.invert_yaxis(); b3.tick_params(axis="y", length=0)
b3.set_xlim(0, 100); b3.set_xlabel("% of 128 Devanagari code points")
b3.legend(ncol=4, fontsize=6.5, frameon=False, loc="lower left", bbox_to_anchor=(-0.02, 1.0), handlelength=1, columnspacing=0.6)
b3.set_title("Devanagari byte split", fontsize=8.5, color=INK, loc="left", pad=16)
h, l = b1.get_legend_handles_labels()
fig.legend(h, l, ncol=9, fontsize=6.5, frameon=False, loc="lower center", bbox_to_anchor=(0.5, -0.06), handlelength=1)
fig.tight_layout(w_pad=1.5)
save(fig, "fig_cases")
print("ok")
