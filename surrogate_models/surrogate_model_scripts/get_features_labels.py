import argparse
import gzip
import pickle
from pathlib import Path

import numpy as np
from rdkit.Chem import ForwardSDMolSupplier
from rdkit.Chem.Descriptors import MolWt
from rdkit.Chem.rdFingerprintGenerator import GetRDKitFPGenerator

import time

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument('--output_file', type=str, default="feats_and_labels.npz", help='file to write output to')
    p.add_argument("--n_mols", type=int, default=None, help="number of molecules to process. used only for debugging.")
    p.add_argument("--print_interval", type=int, default=1000, help="script will print a status report every print_interval molecules")
    p.add_argument('data_dirs', action='store', type=str, nargs="*", help='directories containing gnina docking results')
    args = p.parse_args()
    return args

def walk(path): 
    for p in Path(path).iterdir(): 
        if p.is_dir(): 
            yield from walk(p)
            continue
        yield p.resolve()

def get_features_labels(args):

    # create a fingerprint generator object
    gen = GetRDKitFPGenerator(minPath=1, maxPath=7, fpSize=2048)

    # get scores, molecular weights, fingerprints
    scores = []
    mws = []
    fingerprints = []
    names = set()
    n_mols = 0
    start = time.time()
    for data_dir in args.data_dirs:
        for docking_output_file in walk(data_dir):
            f = gzip.open(docking_output_file)
            with ForwardSDMolSupplier(f) as gzsuppl:
                for mol in gzsuppl:

                    # record the name of this molecule and skip over its conformers 
                    # this works only bc gnina sorts output molecules by CNN_VS score
                    name = mol.GetProp('_Name')
                    if name not in names:
                        names.add(name)
                    else:
                        continue

                    scores.append(float(mol.GetProp("CNN_VS")))
                    fingerprints.append(gen.GetFingerprintAsNumPy(mol))
                    mws.append(MolWt(mol))
                    
                    n_mols += 1

                    if n_mols % args.print_interval == 0:
                        print(f'{n_mols} read in {(time.time() - start)/60:.1f} minutes')


                    if n_mols > args.n_mols:
                        return fingerprints, scores, mws

    return fingerprints, scores, mws
    


if __name__ == "__main__":
    # DOCKING_RESULT_DIR = Path('/net/pulsar/home/koes/arung/cache-challenge2/docking_results')

    # get commandline arguments
    args = parse_args()

    # set n_mols to infinity if it was not specified at the commandline
    if args.n_mols is None:
        args.n_mols = np.inf

    # get scores, molecular weights, fingerprints
    fingerprints, scores, mws = get_features_labels(args)
                        
    # convert from lists to numpy arrays, compute our label, which is binding efficiency
    fingerprints = np.stack(fingerprints, axis=0).astype(bool)
    mws = np.asarray(mws)
    scores = np.asarray(scores)
    labels = 100*scores / mws

    # write fingerprints and labels to a file
    np.savez(args.output_file, features=fingerprints, labels=labels, cnn_vs=scores)
