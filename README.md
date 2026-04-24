# LE1 — Empirical Distribution of Intervener Complexity in Natural Language Dependencies

[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/YOUR_USERNAME/LE1-Intervener-Complexity/blob/main/notebooks/LE1_Intervener_Complexity.ipynb)

> **Course:** CGS410 — Language in the Mind and Machines  
> **Authors:** Diwakar Prajapati
> **Project ID:** LE1

---

## Research Question

> *What kind of nodes intervene in a dependency between a syntactic head and its dependent?*

When two words are linked by a dependency (e.g. a verb and its subject), other words often sit linearly between them. This project empirically characterises those **intervening nodes** — their part of speech, their arity (number of own dependents), their modification target, and the length of the phrase they head — across **10 typologically diverse languages**.

---

## Hypothesis

> Intervening nodes are **short** (phrase length ≈ 1), **low-arity** (few or no dependents), and **mostly nouns and adverbs**.

---

## Key Results (5,064,556 dependency edges across 10 languages)

| Hypothesis | Metric | Result | Verdict |
|---|---|---|---|
| H1: Mostly NOUN & ADV | NOUN+ADV share | 25.1% | ❌ Not Supported |
| H2: Low arity | Mean arity / % arity=0 | 0.434 / 74.5% | ✅ Supported |
| H3: Short phrases | Mean phrase len / % len=1 | 1.804 / 74.5% | ✅ Supported |

**Top intervener POS tags (cross-linguistic):** NOUN (20.5%) · ADP (19.9%) · ADJ (11.2%) · DET (11.2%) · PROPN (7.3%)

---

## Repository Structure

```
LE1-Intervener-Complexity/
│
├── notebooks/
│   └── LE1_Intervener_Complexity.ipynb   # Main Colab notebook (full pipeline)
│
├── src/
│   └── intervener_analyser.py             # Core IntervenorAnalyser class (standalone)
│
├── results/
│   ├── plots/
│   │   ├── fig1_pos_heatmap.png           # POS heatmap across languages
│   │   ├── fig2_pos_bars.png              # Per-language POS bar charts
│   │   ├── fig3_arity_bars.png            # Arity distribution per language
│   │   ├── fig4_mod_target.png            # Modification target stacked bars
│   │   ├── fig5_phrase_length.png         # Phrase length distribution
│   │   ├── fig6_radar.png                 # Cross-linguistic radar chart
│   │   ├── fig7_pos_vs_arity.png          # POS vs arity violin plot
│   │   └── fig8_dist_vs_interveners.png   # Dependency distance vs interveners
│   │
│   └── LE1_summary_table.csv              # Per-language aggregate metrics
│
├── data/
│   └── .gitkeep                           # Data not tracked (see Data section below)
│
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Figures

### Figure 1 — Intervener POS Heatmap
![POS Heatmap](results/plots/fig1_pos_heatmap.png)

### Figure 2 — Per-Language POS Bar Charts
![POS Bars](results/plots/fig2_pos_bars.png)

### Figure 3 — Arity Distribution
![Arity](results/plots/fig3_arity_bars.png)

### Figure 4 — Modification Target
![Mod Target](results/plots/fig4_mod_target.png)

### Figure 5 — Phrase Length Distribution
![Phrase Length](results/plots/fig5_phrase_length.png)

### Figure 6 — Cross-Linguistic Radar Chart
![Radar](results/plots/fig6_radar.png)

### Figure 7 — POS vs Arity (Violin)
![Violin](results/plots/fig7_pos_vs_arity.png)

### Figure 8 — Dependency Distance vs Mean Interveners
![Distance](results/plots/fig8_dist_vs_interveners.png)

---

## Languages Analysed

| Language | Family | Corpus | Sentences | Edges |
|---|---|---|---|---|
| Arabic | Semitic | UD PADT | 4,857 | 115,930 |
| Chinese | Sino-Tibetan | UD GSD | 3,916 | 76,295 |
| English | Germanic | UD EWT | 11,491 | 160,242 |
| French | Romance | UD GSD | 14,049 | 277,209 |
| German | Germanic | UD GSD | 13,729 | 211,419 |
| Hindi | Indo-Aryan | UD HDTB | 13,226 | 244,651 |
| Japanese | Japonic | UD GSD | 6,796 | 129,574 |
| Russian | Slavic | UD SynTagRus | 68,635 | 899,479 |
| Spanish | Romance | UD GSD | 13,509 | 285,020 |
| Turkish | Turkic | UD IMST | 3,382 | 27,579 |

---

## Data

Treebank data is **not stored** in this repository (files are large and licensed separately).

Download the UD treebanks from [https://universaldependencies.org/#download](https://universaldependencies.org/#download) and place the `*-ud-train.conllu` files in a folder of your choice. Update `DATA_DIR` in the notebook to point to that folder.

Expected filenames:
```
en_ewt-ud-train.conllu
hi_hdtb-ud-train.conllu
de_gsd-ud-train.conllu
fr_gsd-ud-train.conllu
ru_syntagrus-ud-train.conllu
es_gsd-ud-train.conllu
zh_gsd-ud-train.conllu
ja_gsd-ud-train.conllu
ar_padt-ud-train.conllu
tr_imst-ud-train.conllu
```

The full raw output (`LE1_intervener_results.csv`, ~5M rows, ~400 MB) is not tracked. Run the notebook to regenerate it.

---

## How to Run

### Option 1 — Google Colab (Recommended)

1. Click the **Open in Colab** badge at the top of this README.
2. In Colab: `Runtime → Run all`.
3. When prompted, mount your Google Drive and point `DATA_DIR` to the folder containing your `.conllu` files.

### Option 2 — Local

```bash
git clone https://github.com/YOUR_USERNAME/LE1-Intervener-Complexity.git
cd LE1-Intervener-Complexity
pip install -r requirements.txt
jupyter notebook notebooks/LE1_Intervener_Complexity.ipynb
```

### Option 3 — Use the standalone module

```python
from src.intervener_analyser import IntervenorAnalyser
import networkx as nx

# Build your dependency tree as a NetworkX DiGraph
# (node 0 = abstract root, nodes 1..n = word positions)
tree = nx.DiGraph()
# ... add nodes and edges ...

analyser = IntervenorAnalyser(tree)
record = analyser.edge_record((1, 5))   # analyse edge from node 1 to node 5
print(record)
```

---

## Features Computed

For every dependency edge `(head → dependent)` in every sentence:

| Feature | Description |
|---|---|
| `intervener_pos` | UPOS tag of each intervening node |
| `intervener_arity` | Number of dependents of each intervener |
| `modification_target` | Whether intervener modifies HEAD, DEPENDENT, or EXTERNAL node |
| `phrase_length` | Linear span of the subtree rooted at each intervener |
| `dep_distance` | Total number of words between head and dependent |
| `is_projective` | Whether the dependency arc is projective (1/0) |
| `direction` | LR (left-to-right) or RL (right-to-left) |

---

## Output Files

| File | Description |
|---|---|
| `results/LE1_summary_table.csv` | Per-language aggregate metrics |
| `results/plots/fig*.png` | All 8 publication-quality figures |
| `LE1_intervener_results.csv` | Raw per-intervener data (generated locally, not tracked) |

---

## Requirements

See `requirements.txt`. Main dependencies:

```
conllu>=4.4
networkx>=2.8
pandas>=1.5
matplotlib>=3.6
seaborn>=0.12
scipy>=1.9
```

---

## Reference

This project is inspired by:

- Gibson, E. (2000). The dependency locality theory. *Image, language, brain*, MIT Press.
- Liu, H., Xu, C., & Liang, J. (2017). Dependency distance: A new perspective on syntactic patterns. *Physics of Life Reviews*, 21, 171–193.
- Gildea, D., & Jaeger, T. F. (2015). Human languages order information efficiently. *PNAS*, 112(44).
- Reference code: [Intervener-type-minimization](https://github.com/yadavhimanshu059/Intervener-type-minimization)
- Reference paper: [A Reappraisal of Dependency Length Minimization](https://direct.mit.edu/opmi/article/doi/10.1162/opmi_a_00060/112598/)

---

## License

MIT License — see [LICENSE](LICENSE) file.
