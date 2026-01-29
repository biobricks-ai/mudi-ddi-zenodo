import pandas as pd
import json
import os
import glob

def process_data():
    base_dir = "download/MUDI"
    drug_info_path = os.path.join(base_dir, "drug_info.json")
    
    print("Loading drug info...")
    with open(drug_info_path, 'r') as f:
        drug_info = json.load(f)
    
    drug_data = []
    for drug_id, info in drug_info.items():
        drug_data.append({
            'drug_id': drug_id,
            'smiles': info.get('smiles'),
            'name': info.get('name')
        })
    df_drugs = pd.DataFrame(drug_data)
    print(f"Loaded {len(df_drugs)} drugs metadata.")
    
    dfs = []
    for split in ['train', 'test']:
        path = os.path.join(base_dir, "dataset", f"{split}.csv")
        if os.path.exists(path):
            print(f"Processing {path}...")
            df = pd.read_csv(path)
            df['split'] = split
            dfs.append(df)
        else:
            print(f"Warning: {path} not found.")

    if not dfs:
        raise FileNotFoundError("No train/test CSV files found.")
            
    full_df = pd.concat(dfs, ignore_index=True)
    print(f"Total interactions: {len(full_df)}")
    
    # Clean prefixes
    # Ensure columns exist
    if 'Drug1' not in full_df.columns or 'Drug2' not in full_df.columns:
        # Fallback if header is missing, though we saw it exists.
        # But let's check just in case
        print("Columns found:", full_df.columns)
    
    full_df['Drug1'] = full_df['Drug1'].astype(str).str.replace('Compound::', '', regex=False)
    full_df['Drug2'] = full_df['Drug2'].astype(str).str.replace('Compound::', '', regex=False)
    
    # Merge with drug info
    print("Merging drug info...")
    full_df = full_df.merge(df_drugs, left_on='Drug1', right_on='drug_id', how='left')
    full_df = full_df.rename(columns={'smiles': 'drug1_smiles', 'name': 'drug1_name'})
    full_df = full_df.drop(columns=['drug_id'])
    
    full_df = full_df.merge(df_drugs, left_on='Drug2', right_on='drug_id', how='left')
    full_df = full_df.rename(columns={'smiles': 'drug2_smiles', 'name': 'drug2_name'})
    full_df = full_df.drop(columns=['drug_id'])
    
    # Rename columns to snake_case
    full_df = full_df.rename(columns={
        'Drug1': 'drug1_id',
        'Drug2': 'drug2_id',
        'Interaction': 'interaction'
    })
    
    # Reorder
    cols = ['drug1_id', 'drug1_name', 'drug1_smiles', 'interaction', 'drug2_id', 'drug2_name', 'drug2_smiles', 'split']
    # Ensure all cols exist
    for c in cols:
        if c not in full_df.columns:
            full_df[c] = None
            
    full_df = full_df[cols]
    
    # Save
    os.makedirs('brick', exist_ok=True)
    output_path = 'brick/mudi_ddi.parquet'
    print(f"Saving to {output_path}...")
    full_df.to_parquet(output_path)
    print("Done.")

if __name__ == "__main__":
    process_data()
