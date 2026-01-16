from pathlib import Path
import time
import gzip
from rdkit.Chem import ForwardSDMolSupplier
import pickle as pkl
import argparse

# this script creates a set() object containing the enamine IDs of
# all the molecules in batch 0

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument('--smi_file', type=str, required=True, help="directory of gnina output sdf files")
    p.add_argument("--print_interval", type=int, default=1000, help="print status report every print_interval molecules")
    p.add_argument("--output_file", type=str, required=True, help="where to write the resulting pickle file")

    
    args = p.parse_args()

    return args

if __name__ == "__main__":

    args = parse_args()

    # crawl through 
    names = set()
    n_mols = 0
    start = time.time()
    smi_file = open(args.smi_file, 'r')
    for line in smi_file:
        smile, name = line.strip().split('\t')

        if name not in names:
            names.add(name)
        else:
            continue
        
        n_mols += 1

        if n_mols % args.print_interval == 0:
            print(f'{n_mols} read in {(time.time() - start)/60:.1f} minutes')

    # save the set of molecule ids
    with open(args.output_file, 'wb') as f:
        pkl.dump(names, f)