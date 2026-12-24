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
output_file = os.path.join(output_dir, f"data{YEAR}_addmain.csv")

files = glob.glob(os.path.join(folder_path, "*"))
print(f"พบไฟล์ JSON ทั้งหมด {len(files)} ไฟล์")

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

    authors = root.get("authors", {}).get("author", [])
    if isinstance(authors, dict):
        authors = [authors]

    affiliations = root.get("affiliation", [])
    if isinstance(affiliations, dict):
        affiliations = [affiliations]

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

    language = ""
    if isinstance(root.get("language"), dict):
        language = root["language"].get("@xml:lang", "")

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


    if not authors:
        continue

    for author in authors:
        author_name = author.get("ce:indexed-name", "")
        author_id = author.get("@auid", "")

        affils = author.get("affiliation", [])
        if isinstance(affils, dict):
            affils = [affils]

        if not affils:
            rows.append([
                paper_id, author_name, author_id,
                "", "", "", "",
                keywords, idx_terms, subjects, main_fields, language
            ])
            continue

        for affil in affils:
            affil_id = affil.get("@id", "")
            aff_detail = next((a for a in affiliations if a.get("@id") == affil_id), {})
            aff_name = aff_detail.get("affilname", "")
            aff_city = aff_detail.get("affiliation-city", "")
            aff_country = aff_detail.get("affiliation-country", "")

            rows.append([
                paper_id, author_name, author_id,
                affil_id, aff_name, aff_city, aff_country,
                keywords, idx_terms, subjects, main_fields, language
            ])


df = pd.DataFrame(rows, columns=[
    "paper_id", "author_name", "author_id",
    "affil_id", "affil_name", "affil_city", "affil_country",
    "keywords", "idxterms", "subject_areas", "main_fields", "language"
])

before = len(df)
df.drop_duplicates(inplace=True)
after = len(df)


df.to_csv(output_file, encoding="utf-8-sig", index=False)


