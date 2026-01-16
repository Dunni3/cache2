import argparse
from pathlib import Path
import numpy as np
from scipy.spatial.distance import cdist, jaccard
import time

from joblib.parallel import Parallel, delayed


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument('--result_dir', type=str, required=True, help='directory containing parallel search results')
    p.add_argument('--output_file', type=str, required=True, help='where to save the curated batch')
    # p.add_argument('--n_jobs', type=int, default=31, help='how many parallel jobs to run')
    p.add_argument('--print_interval', type=int, default=100, help='how often to print progress')
    p.add_argument('--n_mols', type=int, default=5000, help='maximum number of molecules to select')
    # p.add_argument('--not_parallel', action='store_true')
    
    args = p.parse_args()

    return args

def walk(path): 
    for p in Path(path).iterdir(): 
        if p.is_dir(): 
            yield from walk(p)
            continue
        yield p.resolve()

if __name__ == "__main__":
    args = parse_args()

    start = time.time()

    # collect all scores, enamine ids, and smiles
    score_lists = []
    enamine_id_lists = []
    smiles_lists = []
    fp_lists = []

    for search_result_file in walk(args.result_dir):

        search_result = np.load(search_result_file)
        score_lists.append(search_result['scores'])
        enamine_id_lists.append(search_result['enamine_ids'])
        smiles_lists.append(search_result['smiles'])
        fp_lists.append(search_result['fingerprints'])

    # concatenate the lists
    scores = np.concatenate(score_lists)
    enamine_ids = np.concatenate(enamine_id_lists)
    smiles = np.concatenate(smiles_lists)
    fingerprints = np.concatenate(fp_lists, axis=0)

    # print the number of molecules which were found
    print(f'{scores.shape[0]} molecules found', flush=True)

    # sort scores
    sorted_idx = np.flip(np.argsort(scores))
    scores = scores[sorted_idx]
    enamine_ids = enamine_ids[sorted_idx]
    smiles = smiles[sorted_idx]
    fingerprints = fingerprints[sorted_idx]

    # initialize a mask for molecules which will belong to our final curated list
    select_mask = np.zeros(scores.shape, dtype=bool)
    select_mask[0] = 1

    # iterate over molecules obtained from parallel search
    cp = time.time()
    for i in range(1,select_mask.shape[0]):
        current_fingerprint = fingerprints[i][None, :]
        prev_fingerprints = fingerprints[select_mask]

        if prev_fingerprints.shape[0] % args.print_interval == 0:
            print(f'{prev_fingerprints.shape[0]} molecules selected, last {args.print_interval} mols found in {time.time() - cp:.2f} seconds', flush=True)
            cp = time.time()

        # compute tanimoto similarity between the current molecule and all molecules which have already
        # been selected for the final curated list
        similarities = 1 - cdist(current_fingerprint, prev_fingerprints, metric='jaccard')

        # select this molecule for the final output if it does not have a similarity >0.97 to any 
        # previously selected molecules
        if similarities.max() < 0.99:
            select_mask[i] = 1

        # stop selecting at n_mols molecules
        if select_mask.sum() == args.n_mols:
            break
    
    # apply selection mask to obtain the final curated batch
    batch_smiles = smiles[select_mask]
    batch_enamine_ids = enamine_ids[select_mask]

    # write the obtained smiles and enamine ids to a new file
    f = open(args.output_file, 'w')
    for mol_smiles, mol_id in zip(batch_smiles, batch_enamine_ids):
        line = f'{mol_smiles}\t{mol_id}\n'
        f.write(line)
    f.close()

    print(f'curation completed in {time.time() - start:.0f} seconds')

    # print the number of molecules which were selected
    print(f'{select_mask.sum()} molecules selected', flush=True)
