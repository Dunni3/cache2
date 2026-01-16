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
    p.add_argument('--n_jobs', type=int, default=31, help='how many parallel jobs to run')
    p.add_argument('--print_interval', type=int, default=100, help='how often to print progress')
    p.add_argument('--not_parallel', action='store_true')
    
    args = p.parse_args()

    return args

def walk(path): 
    for p in Path(path).iterdir(): 
        if p.is_dir(): 
            yield from walk(p)
            continue
        yield p.resolve()

def cdist_generic(dist_fun, dataset1, dataset2=None, n_jobs=None, verbose=0, *args, **kwargs):
    """Compute cross-similarity matrix with joblib parallelization for a given
    similarity function.
    Parameters
    ----------
    dist_fun : function
        Similarity function to be used. Should be a function such that
        `dist_fun(dataset1[i], dataset2[j])` returns a distance (a float).
    dataset1 : array-like
        A dataset
    dataset2 : array-like (default: None)
        Another dataset. If `None`, self-similarity of `dataset1` is returned.
    n_jobs : int or None, optional (default=None)
        The number of jobs to run in parallel.
        ``None`` means 1 unless in a :obj:`joblib.parallel_backend` context.
        ``-1`` means using all processors. See scikit-learns'
        `Glossary <https://scikit-learn.org/stable/glossary.html#term-n-jobs>`_
        for more details.
    verbose : int, optional (default=0)
        The verbosity level: if non zero, progress messages are printed.
        Above 50, the output is sent to stdout.
        The frequency of the messages increases with the verbosity level.
        If it more than 10, all iterations are reported.
        `Glossary <https://joblib.readthedocs.io/en/latest/parallel.html#parallel-reference-documentation>`_
        for more details.
    compute_diagonal : bool (default: True)
        Whether diagonal terms should be computed or assumed to be 0 in the
        self-similarity case. Used only if `dataset2` is `None`.
    *args and **kwargs :
        Optional additional parameters to be passed to the similarity function.
    Returns
    -------
    cdist : numpy.ndarray
        Cross-similarity matrix
    """
    matrix = Parallel(n_jobs=n_jobs, backend="loky", verbose=verbose)(
        delayed(dist_fun)(
            dataset1[i], dataset2[j],
            *args, **kwargs
        )
        for i in range(len(dataset1)) for j in range(len(dataset2))
    )
    return np.array(matrix).reshape((len(dataset1), -1))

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
        if similarities.max() < 0.97:
            select_mask[i] = 1

        # stop selecting at 100k molecules
        if select_mask.sum() == 100000:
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
