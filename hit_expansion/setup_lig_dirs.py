from pathlib import Path
import pandas as pd

root_dir = Path('parent_ligands')
hits_csv = 'hits_w_data.csv'

hit_smiles = pd.read_csv(hits_csv)['smiles'].tolist()

root_dir.mkdir(exist_ok=True)

for parent_idx, parent_smiles in enumerate(hit_smiles):

    # create a directory for this parent ligand
    parent_dir = root_dir / f'parent_{parent_idx}'
    parent_dir.mkdir(exist_ok=True)

    # write the smiles for this parent ligand to a file
    parent_smi_file = parent_dir / 'parent.smi'
    with open(parent_smi_file, 'w') as f:
        f.write(parent_smiles)

    # create directories for each of the steps in the hit expansion pipeline
    for dirname in ['parallel_search', 'curation', 'split_batch', 'conformers', 'dock']:
        (parent_dir / dirname).mkdir(exist_ok=True)
    

    for dirname in ['parallel_search', 'conformers', 'dock']:
        for subdir in ['results', 'slurm_output']:
            (parent_dir / dirname / subdir).mkdir(exist_ok=True)