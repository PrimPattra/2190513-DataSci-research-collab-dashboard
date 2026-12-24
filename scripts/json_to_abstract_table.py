import json
import csv
import os
import glob
import pandas as pd  

PROJECT_ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
YEAR = "2018"

folder_path = os.path.join(PROJECT_ROOT, "data", "raw", YEAR)  # folder containing Scopus JSON files
output_dir = os.path.join(PROJECT_ROOT, "data", "tables")
os.makedirs(output_dir, exist_ok=True)
output_file = os.path.join(output_dir, f"data{YEAR}_textForModel.csv")

files = glob.glob(os.path.join(folder_path, "*"))
print(f"Find total {len(files)} JSON files")

for f in files:
    print(" -", os.path.basename(f))

rows = []

for file_path in files:
    paper_id = os.path.splitext(os.path.basename(file_path))[0]

    with open(file_path, 'r', encoding='utf-8') as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            print(f"skip {file_path}")
            continue

    root = data.get("abstracts-retrieval-response", {})
    if not isinstance(root, dict):
        print(f"skip {file_path} ")
        continue
    
    core = root.get("coredata", {}) or {}
    abstract = core.get("dc:description", "") or ""
    title = core.get("dc:title", "") or ""

    authkeywords = root.get("authkeywords", {}) or {}
    authkeywords = authkeywords.get("author-keyword", [])
    if isinstance(authkeywords, dict):
        authkeywords = [authkeywords]

    idxterms = root.get("idxterms", {}) or {}
    idxterms = idxterms.get("mainterm", [])
    if isinstance(idxterms, dict):
        idxterms = [idxterms]

    subject_areas = root.get("subject-areas", {}) or {}  
    subject_areas = subject_areas.get("subject-area", [])
    if isinstance(subject_areas, dict):
        subject_areas = [subject_areas]


    keywords = "; ".join([a.get("$", "") for a in authkeywords if isinstance(a, dict)])
    idx_terms = "; ".join([a.get("$", "") for a in idxterms if isinstance(a, dict)])
    subjects = "; ".join([s.get("$", "") for s in subject_areas if isinstance(s, dict)])
   
    main_field_list = []
    for s in subject_areas:
        if isinstance(s, dict):
            abbrev = s.get("@abbrev", "")
            if abbrev and abbrev not in main_field_list:
                main_field_list.append(abbrev)

    main_fields = "; ".join(main_field_list)

    rows.append([
        paper_id, title, abstract, keywords, idx_terms, subjects, main_fields
    ])


df = pd.DataFrame(rows, columns=[
    "paper_id", "title", "abstract", "keywords", "idxterms", "subject_areas", "main_fields"
])

before = len(df)
df.drop_duplicates(inplace=True)
after = len(df)


df.to_csv(output_file, encoding="utf-8-sig", index=False)

print(f"create file {output_file} completed")
print(f" delete duplicated file {before - after} rows (left {after} last row)")


