import argparse
import pickle as pkl
import time
from pathlib import Path

import numpy as np
import rdkit.Chem as Chem
from rdkit.Chem import MolFromSmiles
from rdkit.Chem.rdFingerprintGenerator import GetRDKitFPGenerator

# inputs: surrogate model, the set of previously evaluated molecules, the chunk file for the enamine database,
# an output file to write to, the number of top molecules to find

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument('--model_dir', type=str, required=True, help='directory of surrogate model')
    p.add_argument('--data_file', type=str, required=True, help='database chunk to be searched')
    p.add_argument('--output_dir', type=str, required=True, help='where to write extracted molecules')
    p.add_argument('--n_mols', type=int, default=50, help='number of top-ranked mols to extract')
    p.add_argument('--id_sets', action='store', 
        type=str, nargs="*", help='files containing ids of previously identified molecules')
    
    args = p.parse_args()

    args.output_dir = Path(args.output_dir)
    args.data_file = Path(args.data_file)
    return args


if __name__ == "__main__":
    args = parse_args()

    # load model into memory
    # note that we are making some assumptions about the structure of the directory in which
    # trained models are saved. noteably, that within model_dir, there are files which
    # follow a naming convetion {model_dir.name}_model.
    model_dir = Path(args.model_dir)
    model_path = model_dir / f'{model_dir.name}_model.pkl'
    model_args_path = model_dir / f'{model_dir.name}_args.pkl'
    with open(model_path, 'rb') as f:
        model = pkl.load(f)


    # load id sets into memory
    id_sets = []
    for id_set_path in args.id_sets:
        with open(id_set_path, 'rb') as f:
            id_sets.append(pkl.load(f))

        
    # make union of sets
    if len(id_sets) > 1:
        id_set = id_sets[0].union(*id_sets[1:])
    else:
        id_set = id_sets[0]


    # get file handler for data file (which is one chunk of the database)
    db_file = open(args.data_file, 'r')

    top_mols = []
    top_scores = []

    # load data
    cp = time.time()
    loaded = np.load(args.data_file)
    fingerprints, enamine_ids, smiles = loaded['fingerprints'], loaded['enmaine_ids'], loaded['smiles']
    print(f'data loaded in {time.time() - cp:.2f} seconds', flush=True)

    # create a mask for previously found molecules
    cp = time.time()
    prev_docked_mask = [enamine_id in id_set for enamine_id in enamine_ids]
    prev_docked_mask = ~np.asarray(prev_docked_mask, dtype=bool)
    print(f'mask created in {time.time() - cp:.2f} seconds', flush=True)

    # get all not-previously-docked molecules
    cp = time.time()
    fingerprints = fingerprints[prev_docked_mask]
    enamine_ids = enamine_ids[prev_docked_mask]
    smiles = smiles[prev_docked_mask]
    print(f'mask applied in {time.time() - cp:.2f} seconds', flush=True)

    # get scores
    cp = time.time()
    scores = model.predict(fingerprints).flatten()
    print(f'scores obtained in {time.time() - cp:.2f} seconds', flush=True)

    # find top n_mols
    top_n_idx = np.argpartition(scores, -args.n_mols)[-args.n_mols:]
    top_scores = scores[top_n_idx]
    top_ids = enamine_ids[top_n_idx]
    top_smiles = smiles[top_n_idx]
    top_fingerprints = fingerprints[top_n_idx]
    print(f'top mols obtained in {time.time() - cp:.2f} seconds', flush=True)

    # sort molecules by score
    cp = time.time()
    sorted_idx = np.flip(np.argsort(top_scores))
    top_scores = top_scores[sorted_idx]
    top_ids = top_ids[sorted_idx]
    top_smiles = top_smiles[sorted_idx]
    top_fingerprints = top_fingerprints[sorted_idx]
    print(f'molecules sorted in {time.time() - cp:.2f} seconds', flush=True)

    # determine name of output file
    output_file = args.output_dir / f'{args.data_file.stem}_topmols.npz'

    # save data to output file
    np.savez_compressed(str(output_file), scores=top_scores, enamine_ids=top_ids, smiles=top_smiles, fingerprints=top_fingerprints)

    