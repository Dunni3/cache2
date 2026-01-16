from pathlib import Path
from rdkit.Chem import ForwardSDMolSupplier
from rdkit.Chem.rdmolfiles import SDWriter
from rdkit.Chem.Descriptors import MolWt
import gzip
import numpy as np
import time
from typing import Tuple
import argparse
import pickle

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument('--prop', type=str, default='CNN_VS')
    p.add_argument('--n_mols', type=int, default=1000)
    p.add_argument('--output_file', type=str, default='top_n.sdf.gz')
    
    args = p.parse_args()
    return args


# define functions that we need
def walk(path): 
    for p in Path(path).iterdir(): 
        if p.is_dir(): 
            yield from walk(p)
            continue
        yield p.resolve()

def get_top_n_mols(results_dir: str, N: int = 1000, prop='CNN_VS') -> Tuple[list]:
    """Finds the top N molecules, by VS score, from a directory of gnina output files.

    Args:
        results_dir (str): Path to directory containing gnina output files.
        N (int, optional): Number of "best" molecules to find. Defaults to 1000.

    Returns:
        list: Top N VS scores sorted in descending order.
        list: Top N molecules ordered by descending VS scores.
    """
    top_scores = []
    top_mols = []
    mols_read = 0
    bad_mols = 0
    read_ids = set()
    cp = time.time()
    first_pass = True
    # iterate over output files
    for result_file_path in walk(results_dir):
        f = gzip.open(result_file_path)
        # iterate over molecules in the file
        # print(f'iterating over file: {result_file_path}', flush=True)
        with ForwardSDMolSupplier(f) as gzsuppl:
            for mol in gzsuppl:

                # skip molecules that could not be read
                if mol is None:
                    bad_mols += 1
                    continue

                # get CNN_VS and molecule id
                vs_score = float(mol.GetProp(prop))

                if prop == "minimizedAffinity":
                    vs_score = vs_score*-1

                mol_id = mol.GetProp('_Name')

                # skip molecules we've already read
                if mol_id in read_ids:
                    continue
                else:
                    read_ids.add(mol_id)

                mols_read += 1

                # checkpoint every 10,000 molecules
                if mols_read % int(1e4) == 0:
                    time_passed = time.time() - cp
                    print(f'{mols_read} molecules read in {time_passed/60:.2f} min', flush=True)


                # collect the first N molecules without checking their scores
                if len(top_scores) < N:
                    top_scores.append(vs_score)
                    top_mols.append(mol)
                    continue

                # if this is this first iteration at which
                # len(top_scores) == N, we need to find the 
                # worst molecule collected so far
                if len(top_mols) == N and first_pass:
                    worst_mol_idx = np.argmin(top_scores)
                    worst_score = top_scores[worst_mol_idx]
                    first_pass = False

                # check if this molecule belongs among the top N
                if vs_score > worst_score:
                    # remove worst molecule
                    del top_scores[worst_mol_idx]
                    del top_mols[worst_mol_idx]

                    # add new molecule
                    top_scores.append(vs_score)
                    top_mols.append(mol)

                    # record worst molecule in the updated set
                    worst_mol_idx = np.argmin(top_scores)
                    worst_score = top_scores[worst_mol_idx]

        f.close()

    # sort and return top scores/molecules
    o_top_scores = np.array(top_scores)
    o_top_mols = np.array(top_mols)

    sorted_idx = np.flip(np.argsort(o_top_scores))
    o_top_scores = o_top_scores[sorted_idx].tolist()
    o_top_mols = o_top_mols[sorted_idx].tolist()

    print(f'{bad_mols} bad molecules found', flush=True)
        
    return o_top_scores, o_top_mols

def write_mols(mols, output_file='./top_n.sdf.gz'):
    f = gzip.open(output_file, 'wt')
    with SDWriter(f) as mol_writer:
        for mol in mols:
            mol_writer.write(mol)
    f.close()


if __name__ == "__main__":

    args = parse_args()
    
    n_mols = 1000

    # get all directories containing docking results
    docking_result_dirs = ['/net/pulsar/home/koes/arung/cache-challenge2/docking_results']
    batch_data_dir = Path('/net/dali/home/mscbio/icd3/cache_competition_2/batch_data')
    for i in range(1, 6):
        dock_result_dir = batch_data_dir / f'batch_{i}' / 'dock' / 'results'
        docking_result_dirs.append(dock_result_dir)

    candidate_top_mols = []
    candidate_top_scores = []
    batch_origins = []
    for dock_dir in docking_result_dirs:
        try:
            batch_num = Path(dock_dir).parent.parent.name.split('_')[1]
            batch_num = int(batch_num)
        except IndexError:
            batch_num = 0

        print(batch_num, flush=True)
        
        dir_top_scores, dir_top_mols = get_top_n_mols(dock_dir, N=args.n_mols, prop=args.prop)
        candidate_top_mols.append(dir_top_mols)
        candidate_top_scores.append(dir_top_scores)
        batch_origins.append([ batch_num for _ in range(len(dir_top_mols)) ])


    top_dir_mols = []
    top_dir_scores = []
    top_dir_batch = []
    for candidate_mols, candidate_scores, candidate_batch in zip(candidate_top_mols, candidate_top_scores, batch_origins):
        top_dir_mols += candidate_mols
        top_dir_scores += candidate_scores
        top_dir_batch += candidate_batch

    scores_arr = np.array(top_dir_scores)
    mols_arr = np.array(top_dir_mols)
    batch_arr = np.array(top_dir_batch)
    top_n_idx = np.argpartition(scores_arr, -n_mols)[-n_mols:]

    top_mols = mols_arr[top_n_idx]
    top_scores = scores_arr[top_n_idx]
    top_batch = batch_arr[top_n_idx]

    sorted_idx = np.flip(np.argsort(top_scores))
    top_mols = top_mols[sorted_idx].tolist()

    write_mols(top_mols, output_file=args.output_file)

    output_file = Path(args.output_file).resolve()
    batch_file_stem = output_file.name.split('.')[0]
    batch_file_path = output_file.parent / f'{batch_file_stem}_batches.npy'
    np.save(str(batch_file_path), top_batch)