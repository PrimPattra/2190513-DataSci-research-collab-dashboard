import pandas as pd
import numpy as np
import glob
import os

folder_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "fields")

search_pattern = os.path.join(folder_path, "cooccurrence_by_year", "*field_cooccurrence_edges.csv")
all_files = glob.glob(search_pattern)

if not all_files:
    print("file not found")
else:
    print(f"find {len(all_files)} file...")
    
    df_list = []
    for filename in all_files:
        try:
            temp_df = pd.read_csv(filename)
            if {'field_a', 'field_b', 'weight'}.issubset(temp_df.columns):
                df_list.append(temp_df)
                print(f"  - read: {os.path.basename(filename)} ({len(temp_df)} row)")
            else:
                print(f"  skip: {os.path.basename(filename)} (incomplete column)")
        except Exception as e:
            print(f"Error reading {filename}: {e}")

    if df_list:
        combined_df = pd.concat(df_list, ignore_index=True)
        print(f"\ntotal rows (before merging): {len(combined_df)}")

        cols = ['field_a', 'field_b']
        combined_df[cols] = np.sort(combined_df[cols].values, axis=1)

        final_df = combined_df.groupby(['field_a', 'field_b'], as_index=False)['weight'].sum()

        final_df = final_df.sort_values(by='weight', ascending=False)

        print(f"final total row (Unique Edges): {len(final_df)}")

        output_filename = "merged_field_edges_summed.csv"
        output_path = os.path.join(folder_path, output_filename)
        
        final_df.to_csv(output_path, index=False, encoding='utf-8-sig')
        
        print(f"\nsuccessfully save file at: {output_path}")
        print("-" * 30)
        print(final_df.head(10))
    else:
        print("cannot save file due to incorrect information")