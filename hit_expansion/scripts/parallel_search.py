import argparse
import pickle as pkl
import time
from pathlib import Path

import numpy as np
import rdkit.Chem as Chem
from rdkit.Chem import MolFromSmiles
from rdkit.Chem.rdFingerprintGenerator import GetRDKitFPGenerator
from scipy.spatial.distance import cdist

# inputs: surrogate model, the set of previously evaluated molecules, the chunk file for the enamine database,
# an output file to write to, the number of top molecules to find

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    # p.add_argument('--model_dir', type=str, required=True, help='directory of surrogate model')
    p.add_argument('--query_smi', type=str, required=True, help='SMILEs string of ligand we are doing similarity searching for')
    p.add_argument('--data_file', type=str, required=True, help='database chunk to be searched')
    p.add_argument('--output_dir', type=str, required=True, help='where to write extracted molecules')
    p.add_argument('--min_similarity', type=float, default=0.7, help='minimum similarity to return a molecule')
    # p.add_argument('--id_sets', action='store', 
    #     type=str, nargs="*", help='files containing ids of previously identified molecules')
    
    args = p.parse_args()

    args.output_dir = Path(args.output_dir)
    args.data_file = Path(args.data_file)
    return args

class Featurizer:

    fp_generator = GetRDKitFPGenerator(minPath=1, maxPath=7, fpSize=2048)

    @classmethod
    def fingerprint(cls, mol):
        """Returns Morgan fingerprint for a rdkit molecule.

        Returns None if molecule could not be sanitized. Otherwise, returns
        morgan fingerprint as numpy array.

        Args:
            mol (Chem.rdchem.Mol): rdkit molecule object.
        """
        fp = cls.fp_generator.GetFingerprintAsNumPy(mol)
        return fp


if __name__ == "__main__":
    args = parse_args()

    # load model into memory
    # note that we are making some assumptions about the structure of the directory in which
    # trained models are saved. noteably, that within model_dir, there are files which
    # follow a naming convetion {model_dir.name}_model.
    # model_dir = Path(args.model_dir)
    # model_path = model_dir / f'{model_dir.name}_model.pkl'
    # model_args_path = model_dir / f'{model_dir.name}_args.pkl'
    # with open(model_path, 'rb') as f:
    #     model = pkl.load(f)


    # load id sets into memory
    # id_sets = []
    # for id_set_path in args.id_sets:
    #     with open(id_set_path, 'rb') as f:
    #         id_sets.append(pkl.load(f))

        
    # make union of sets
    # if len(id_sets) > 1:
    #     id_set = id_sets[0].union(*id_sets[1:])
    # else:
    #     id_set = id_sets[0]


    # get file handler for data file (which is one chunk of the database)
    db_file = open(args.data_file, 'r')

    top_mols = []
    matched_similarities = []

    # load data
    cp = time.time()
    loaded = np.load(args.data_file)
    fingerprints, enamine_ids, smiles = loaded['fingerprints'], loaded['enmaine_ids'], loaded['smiles']
    print(f'data loaded in {time.time() - cp:.2f} seconds', flush=True)

    # load rdkit molecule from smiles and get fingerprint
    query_mol = Chem.MolFromSmiles(args.query_smi)
    query_fp = Featurizer.fingerprint(query_mol)

    # create a mask for previously found molecules
    # cp = time.time()
    # prev_docked_mask = [enamine_id in id_set for enamine_id in enamine_ids]
    # prev_docked_mask = ~np.asarray(prev_docked_mask, dtype=bool)
    # print(f'mask created in {time.time() - cp:.2f} seconds', flush=True)

    # get all not-previously-docked molecules
    # cp = time.time()
    # fingerprints = fingerprints[prev_docked_mask]
    # enamine_ids = enamine_ids[prev_docked_mask]
    # smiles = smiles[prev_docked_mask]
    # print(f'mask applied in {time.time() - cp:.2f} seconds', flush=True)

    # get scores
    cp = time.time()
    # scores = model.predict(fingerprints).flatten()
    # print(f'scores obtained in {time.time() - cp:.2f} seconds', flush=True)

    # do bulksimilarity in batches
    # this reduces memory overhead because cdist will convert our fingerprints from bools to float64
    n_batches = 20
    fp_per_batch = fingerprints.shape[0] // n_batches
    batch_similarities = []
    for batch_idx in range(n_batches):
        start_idx = batch_idx*fp_per_batch

        if batch_idx < (n_batches - 1):
            end_idx = start_idx + fp_per_batch
        else:
            end_idx = fingerprints.shape[0]

        fp_batch = fingerprints[start_idx:end_idx, :]

        batch_similarities.append(
            1 - cdist(query_fp[None, :], fp_batch, metric='jaccard').flatten()
        )
    similarities = np.concatenate(batch_similarities)
    assert similarities.shape[0] == fingerprints.shape[0]

    # similarities = 1 - cdist(query_fp[None, :], fingerprints, metric='jaccard').flatten()

    # filter by similarity
    similar_mols_mask = similarities >= args.min_similarity
    matched_similarities = similarities[similar_mols_mask]
    matched_ids = enamine_ids[similar_mols_mask]
    matched_smiles = smiles[similar_mols_mask]
    matched_fingerprints = fingerprints[similar_mols_mask]
    print(f'top mols obtained in {time.time() - cp:.2f} seconds', flush=True)

    # sort molecules by score
    cp = time.time()
    sorted_idx = np.flip(np.argsort(matched_similarities))
    matched_similarities = matched_similarities[sorted_idx]
    matched_ids = matched_ids[sorted_idx]
    matched_smiles = matched_smiles[sorted_idx]
    matched_fingerprints = matched_fingerprints[sorted_idx]
    print(f'molecules sorted in {time.time() - cp:.2f} seconds', flush=True)

    # determine name of output file
    output_file = args.output_dir / f'{args.data_file.stem}_analogs.npz'

    # save data to output file
    np.savez_compressed(str(output_file), scores=matched_similarities, enamine_ids=matched_ids, smiles=matched_smiles, fingerprints=matched_fingerprints)

    # print the number of molecules found
    print(f'found {matched_similarities.shape[0]} molecules with similarity >= {args.min_similarity}', flush=True)

    