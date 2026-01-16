import argparse
from rdkit.Chem import MolFromSmiles
from rdkit.Chem.rdFingerprintGenerator import GetRDKitFPGenerator
import time
import pickle as pkl
from pathlib import Path
import numpy as np

DEFAULT_OUTPUT_DIR = '/net/dali/home/mscbio/icd3/cache_competition_2/enamine/processed_splits'

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument('--chunk_file', type=str, required=True, help='path to database chunk')
    p.add_argument('--output_dir', type=str, default=DEFAULT_OUTPUT_DIR, help='path to output directory')
    
    args = p.parse_args()

    args.output_dir = Path(args.output_dir)
    args.chunk_file = Path(args.chunk_file)

    return args


if __name__ == "__main__":
    args = parse_args()

    cp = time.time()

    # load file
    output_file = args.output_dir / f'{args.chunk_file.stem}.npz'
    loaded = np.load(output_file)
    smiles = loaded["smiles"]
    fingerprints = loaded["fingerprints"]

    enamine_ids = []

    smi_idx = 0
    chunk = open(args.chunk_file, 'r')
    for mol_idx, line in enumerate(chunk):

        # get molecule name and smiles string
        split_line = line.strip().split('\t')
        smi, enamine_id = split_line[0], split_line[1]

        if smi == smiles[smi_idx]:
            enamine_ids.append(enamine_id)
            smi_idx += 1

        if mol_idx % 50000 == 0:
            print(f'{mol_idx+1} molecules in {time.time() - cp:.0f} seconds', flush=True)


    print('assertion', flush=True)    
    assert len(enamine_ids) == smiles.shape[0]

    print('converting to array', flush=True)
    enamine_ids = np.asarray(enamine_ids, dtype=str)


    print('writing data to disk', flush=True)
    # rewrite the new data
    np.savez_compressed(output_file, smiles=smiles, enamine_ids=enamine_ids, fingerprints=fingerprints)

    print(f'split fixed in {time.time() - cp:.0f} seconds', flush=True)