#!/usr/bin/env python3
"""
Extract docked poses from result files based on the source scoring method.
For each molecule in final_list.csv:
  - Determine the correct result file based on the 'source' column
  - Extract the molecule at the index specified by 'mol_idx'
  - Save each molecule to an individual SDF file
  - Create a summary CSV with name, smiles, parent_name, and the sdf file path
"""

import os
import gzip
import pandas as pd
from rdkit import Chem

# Configuration
INPUT_CSV = "final_list.csv"
OUTPUT_DIR = "extracted_poses"
OUTPUT_CSV = "extracted_poses_summary.csv"

# Path mapping: old path prefix -> new path prefix
OLD_PATH_PREFIX = "/net/dali/home/mscbio/icd3/cache_competition_2/"
NEW_PATH_PREFIX = "/net/galaxy/home/koes/icd3/cache_competition_2/"


def fix_path(path):
    """Fix the path from old location to new location."""
    if path.startswith(OLD_PATH_PREFIX):
        return path.replace(OLD_PATH_PREFIX, NEW_PATH_PREFIX, 1)
    return path


def extract_file_info(result_file):
    """
    Extract binding site and receptor info from result file path.
    
    Example filename: parent_0_split_8_5rlz_receptor_autolig_0.sdf.gz
    - binding_site: 'autolig_0' or 'autolig_1'
    - receptor: '5rlz_receptor' or '7cxm_receptor'
    """
    import re
    
    basename = os.path.basename(result_file)
    
    # Extract binding site (autolig_0 or autolig_1)
    binding_site_match = re.search(r'(autolig_[01])', basename)
    binding_site = binding_site_match.group(1) if binding_site_match else None
    
    # Extract receptor (5rlz_receptor or 7cxm_receptor)
    receptor_match = re.search(r'(5rlz_receptor|7cxm_receptor)', basename)
    receptor = receptor_match.group(1) if receptor_match else None
    
    return binding_site, receptor


def main():
    # Create output directory
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Read input CSV
    df = pd.read_csv(INPUT_CSV)
    print(f"Loaded {len(df)} molecules from {INPUT_CSV}")
    
    # Prepare output records
    output_records = []
    
    for idx, row in df.iterrows():
        name = row['name']
        smiles = row['smiles']
        parent_name = row['parent_name']
        source = row['source']
        mol_idx = int(row['mol_idx'])
        
        # Determine which result file to use based on source
        if source == "CNN_VS":
            result_file = fix_path(row['CNN_VS_result_file'])
        elif source == "minimizedAffinity":
            result_file = fix_path(row['minimizedAffinity_result_file'])
        else:
            print(f"Warning: Unknown source '{source}' for molecule {name}, skipping")
            continue
        
        # Open result file and extract the molecule at mol_idx
        try:
            # Check if file is gzipped
            if result_file.endswith('.gz'):
                with gzip.open(result_file, 'rt') as f:
                    suppl = Chem.ForwardSDMolSupplier(gzip.open(result_file, 'rb'))
            else:
                suppl = Chem.SDMolSupplier(result_file)
            
            # Iterate to the correct molecule index
            mol = None
            for i, m in enumerate(suppl):
                if i == mol_idx:
                    mol = m
                    break
            
            if mol is None:
                print(f"Warning: Could not find molecule at index {mol_idx} in {result_file} for {name}")
                continue
            
            # Write molecule to individual SDF file
            sdf_filename = f"{name}.sdf"
            sdf_path = os.path.join(OUTPUT_DIR, sdf_filename)
            
            writer = Chem.SDWriter(sdf_path)
            writer.write(mol)
            writer.close()
            
            # Extract binding site and receptor info from filename
            binding_site, receptor = extract_file_info(result_file)
            
            # Record the output
            output_records.append({
                'name': name,
                'smiles': smiles,
                'parent_name': parent_name,
                'receptor': receptor,
                'binding_site': binding_site,
                'sdf_file': sdf_path
            })
            
            print(f"Extracted {name} (mol_idx={mol_idx}) from {os.path.basename(result_file)} [receptor={receptor}, binding_site={binding_site}]")
            
        except Exception as e:
            print(f"Error processing molecule {name}: {e}")
            continue
    
    # Create output DataFrame and save
    output_df = pd.DataFrame(output_records)
    output_df.to_csv(OUTPUT_CSV, index=False)
    print(f"\nSaved summary to {OUTPUT_CSV}")
    print(f"Extracted {len(output_records)} molecules to {OUTPUT_DIR}/")

if __name__ == "__main__":
    main()
