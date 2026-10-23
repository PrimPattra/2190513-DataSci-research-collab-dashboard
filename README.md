# DataSci-2190513

Research collaboration explorer and dashboard (2018–2023), final project for Data Science 2190513.

- **`dashboard_streamlit.py`**: Streamlit dashboard with university collaboration charts, a university co-authorship network, a research field co-occurrence network, and top research fields. Filter by year (2018–2023) or all years.
- **`GUI.ipynb`**: desktop semantic paper search (FreeSimpleGUI + `allenai/specter` embeddings) with keyword boosting and subject filter.

## Setup

Requires Python 3.10+.

```bash
pip install streamlit pandas altair plotly networkx pyvis seaborn
# for GUI.ipynb
pip install FreeSimpleGUI numpy torch transformers scikit-learn
```

## Data files not in this repo

These files are over GitHub's 100 MB limit, so download them and put them in the project root:

| File | Size | Used by |
| --- | --- | --- |
| `merged_summed_affiliation.csv` | 117 MB | Dashboard, "all years" view |
| `total_colab_affiliation_2018_2023.csv` | 104 MB | Source data (not needed to run) |

Download: _add link here_

Without `merged_summed_affiliation.csv`, the dashboard still works for single years.

## Run

```bash
streamlit run dashboard_streamlit.py
```

For the search GUI, open `GUI.ipynb` and run all cells.
