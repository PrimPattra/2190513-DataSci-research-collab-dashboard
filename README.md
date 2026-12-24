# DataSci-2190513: Research Collaboration Explorer (2018–2023)

Final project for Data Science 2190513. The project takes Scopus paper records from 2018–2023 (about 19,700 papers, with Chulalongkorn University as the main affiliation) and turns them into two tools:

1. **An interactive dashboard** (`app/dashboard.py`, Streamlit) that shows which universities collaborate, how research fields overlap, and which fields are most common, for any single year or all years together.
2. **A semantic paper search app** (`app/search_gui.ipynb`, FreeSimpleGUI) that finds papers by meaning rather than exact words, using SPECTER embeddings plus a keyword boost.

![Search results for "machine learning for cancer detection"](docs/images/search_gui_results.png)

---

## Quick start

```bash
# 1. Install packages (Python 3.10+, tested on 3.12)
python -m pip install streamlit pandas altair plotly networkx pyvis seaborn \
                      FreeSimpleGUI numpy torch transformers scikit-learn ipykernel

# 2. Run the dashboard (from the project root)
streamlit run app/dashboard.py

# 3. Run the search app
#    Open app/search_gui.ipynb in VS Code or Jupyter and run all cells.
```

For the dashboard's **2018-2023** (all years) view, you also need one large file that is not in the repo. See [Large data files](#large-data-files).

---

## Repository layout

```
.
├── app/
│   ├── dashboard.py                    # Streamlit dashboard
│   └── search_gui.ipynb                # Desktop semantic search app
├── scripts/
│   ├── json_to_author_table.py         # Scopus JSON → one row per (paper, author, affiliation)
│   ├── json_to_abstract_table.py       # Scopus JSON → one row per paper with title + abstract
│   └── merge_field_edges.py            # Sums per-year field co-occurrence edges into one file
├── notebooks/
│   └── build_affiliation_edges.ipynb   # Cleans affiliation names, builds university edges + network
├── data/
│   ├── raw/{year}/                     # Scopus JSON files (not in repo, input to scripts/)
│   ├── tables/                         # Tables written by scripts/ (not in repo)
│   ├── affiliation/
│   │   ├── by_year/{year}_colab_affiliation.csv     # university–university edges per year
│   │   ├── merged_summed_affiliation.csv            # all years summed (download, see below)
│   │   └── total_colab_affiliation_2018_2023.csv    # source data (download, see below)
│   ├── fields/
│   │   ├── frequency_by_year/field_data{year}_addmain.csv           # field frequency per year
│   │   ├── cooccurrence_by_year/{year}field_cooccurrence_edges.csv  # field–field edges per year
│   │   ├── merged_field_edges_summed.csv   # field–field edges, all years summed
│   │   ├── split_field_frequency.csv       # field frequency, all years (each field separately)
│   │   └── total_field_frequency.csv       # frequency of field *combinations*, all years
│   └── search/
│       ├── cleaned_papers.csv                       # paper metadata for search
│       └── cleaned_paper_embeddings_add_score.npy   # SPECTER embeddings, (19675, 768) float32
└── docs/
    └── images/                         # Screenshots used in this README
```

All paths in the code are relative to the project, so the project folder can live anywhere. The dashboard writes `network.html`, `field_network.html` and `lib/` to the folder you run it from. These files are git-ignored.

---

## Setup

### Python packages

Requires Python 3.10 or newer. The versions below were tested on Python 3.12.1.

| For | Packages |
| --- | --- |
| Dashboard | `streamlit` (1.69), `pandas`, `altair` (6.4), `plotly` (7.3), `networkx`, `pyvis` (0.3.2), `seaborn` |
| Search app | `FreeSimpleGUI` (5.3), `torch` (2.16), `transformers` (5.27), `scikit-learn`, `numpy`, `pandas` |
| Running the notebook | `ipykernel` (VS Code) or `jupyter` |

`tkinter` is also needed for the search app. It comes with the standard Python installer for Windows.

In VS Code, pick the same Python interpreter you installed the packages into, both as the workspace interpreter and as the notebook kernel.

### SPECTER model

The first time the search app runs, it downloads `allenai/specter` (~440 MB) from Hugging Face into `~/.cache/huggingface/`. After that it loads from the cache. If a CUDA GPU is available, the app uses it. Otherwise it runs on the CPU, which is fine for single queries.

The app loads the model from revision `refs/pr/13`, which has the weights in `safetensors` format. PyTorch 2.6 and later refuse to load the older `pytorch_model.bin` on the main branch. The weights are the same, so search results match the precomputed embeddings.

### Large data files

Two files are over GitHub's 100 MB limit and are not in the repo. Download them and put them in `data/affiliation/`:

| File | Size | Used by |
| --- | --- | --- |
| `merged_summed_affiliation.csv` | 117 MB | Dashboard, **2018-2023** (all years) view |
| `total_colab_affiliation_2018_2023.csv` | 104 MB | Source data only (not needed to run) |

Download: _add link here_

Without `merged_summed_affiliation.csv`, the dashboard still works when you pick a single year.

---

## Dashboard

```bash
streamlit run app/dashboard.py
```

Streamlit opens the page in your browser (default `http://localhost:8501`). Use the sidebar to pick a year (`2018` … `2023`) or `2018-2023` for all years combined. The page shows:

| Panel | What it shows |
| --- | --- |
| **Co-university bar chart** | For the university you select, its top 50 partner institutions by collaboration weight, colored by country (Plotly). |
| **Global university network** | The top N strongest collaboration pairs (N = 50–300). Node size = total weighted degree, node color = country, edge width = weight (PyVis). |
| **Field co-occurrence network** | The 150 strongest field–field pairs. Node size = total weight. |
| **Top 10 fields pie chart** | The most frequent subject areas for the selected period (Altair). |
| **Field table** | Full field frequency table. |

You can zoom, pan and drag the networks. Hover over a node to see its name and country (or its total weight).

---

## Semantic search app

Open `app/search_gui.ipynb` in VS Code or Jupyter and run all cells. A red "Loading Model and Data..." message appears while the model loads (a few seconds to a minute). Then the **Research Assistant** window opens:

1. Pick a **subject area**, or leave it on *All Subjects*.
2. Type a **query** and press Enter or click **Search**.
3. The 20 best matches are listed as `[Paper ID] Title | Subject Area`.
4. Click a result to open its title, subject areas, abstract and keywords.

The notebook cell keeps running until you close the window.

| Search results | Paper details |
| --- | --- |
| ![Search results window](docs/images/search_gui_results.png) | ![Paper details window](docs/images/search_gui_details.png) |

### How the ranking works

1. The query is encoded with `allenai/specter`, using the `[CLS]` token of the last hidden layer.
2. If a subject area is selected, only papers tagged with it are considered.
3. Each paper gets the cosine similarity between the query and its precomputed embedding.
4. Keyword boost: **+0.2** if the exact query text appears in the title or keywords, otherwise **+0.1** if it appears in the abstract.
5. The top 20 papers by final score are shown.

Row *i* of `cleaned_papers.csv` belongs to row *i* of `cleaned_paper_embeddings_add_score.npy`, so the two files must stay in the same order. The notebook opens them via `../data/search/`, so it must run with `app/` as its working folder. Jupyter and VS Code do this by default.

---

## Data pipeline

You don't need this section to run the apps. All their inputs are already in `data/`. It explains where the data came from and how to rebuild it.

The raw input is a folder of Scopus *Abstract Retrieval* JSON files, one per paper (root key `abstracts-retrieval-response`). The file name is the paper ID, for example `201800001`.

```
data/raw/{year}/*.json  (Scopus JSON)
   │
   ├── scripts/json_to_author_table.py ──► data/tables/data{year}_addmain.csv
   │        (paper_id, author, affil_name, affil_country, keywords,
   │         subject_areas, main_fields, ...)
   │              │
   │              ├── notebooks/build_affiliation_edges.ipynb
   │              │      ──► data/affiliation/by_year/{year}_colab_affiliation.csv
   │              │      clean affiliation names, then count every pair of
   │              │      institutions that appear on the same paper
   │              │
   │              └── (field counting) ──► data/fields/frequency_by_year/
   │                                       data/fields/cooccurrence_by_year/
   │                                            │
   │                                            └── scripts/merge_field_edges.py
   │                                                 ──► data/fields/merged_field_edges_summed.csv
   │
   └── scripts/json_to_abstract_table.py ──► data/tables/data{year}_textForModel.csv
            (paper_id, title, abstract, keywords, subject_areas, ...)
                  │
                  └── (cleaning + SPECTER encoding) ──► data/search/cleaned_papers.csv
                                                        data/search/cleaned_paper_embeddings_add_score.npy
```

Notes:

- **Field codes** are Scopus subject-area abbreviations (`PHYS`, `ENGI`, `MEDI`, `COMP`, ...). Two fields "co-occur" when they are tagged on the same paper.
- **Collaboration weight** is the number of papers on which two institutions appear together. Pairs are sorted so that (A, B) and (B, A) are counted as one.
- **Affiliation cleaning** (`notebooks/build_affiliation_edges.ipynb`) splits long affiliation strings and keeps the part that looks like an institution (contains words like *university*, *institute*, *college*). This removes most department-level noise.
- The two JSON scripts process one year at a time. Set `YEAR` at the top of the script, put that year's JSON files in `data/raw/{YEAR}/`, then run for example `python scripts/json_to_author_table.py`.
- The notebook also works on one year at a time. Change the year in `data_path` / `edge_path` before you run it.
- The steps in parentheses (field counting, cleaning and SPECTER encoding) were done with code that is not in this repo. Their outputs are in `data/`.

---

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `Error loading data: Cannot use weights_only=True with a checkpoint that is not in the zipfile format` | The model was loaded from the main branch with PyTorch 2.6 or later. Make sure the notebook loads it with `revision='refs/pr/13'` (see [SPECTER model](#specter-model)). |
| `Error loading data: [Errno 2] No such file or directory: '../data/search/...'` | The notebook is not running from `app/`. Open it from the `app/` folder, or start Jupyter from the project root and open `app/search_gui.ipynb`. |
| `ModuleNotFoundError` in VS Code even after `pip install` | The notebook kernel is a different Python from the one you installed into. Select the right kernel (top-right of the notebook). |
| Dashboard **2018-2023** view fails with `FileNotFoundError` | `data/affiliation/merged_summed_affiliation.csv` is missing. Download it (see [Large data files](#large-data-files)) or pick a single year. |
| Warnings about `HF_TOKEN` or symlinks in the Hugging Face cache | Harmless. Hide the symlink warning by setting `HF_HUB_DISABLE_SYMLINKS_WARNING=1`. |

---

## Tech stack

Streamlit · Plotly · Altair · NetworkX · PyVis · Seaborn · pandas · NumPy · PyTorch · Hugging Face Transformers (SPECTER) · scikit-learn · FreeSimpleGUI
