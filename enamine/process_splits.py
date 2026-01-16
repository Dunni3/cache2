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

    chunk = open(args.chunk_file, 'r')
    cp = time.time()
    fingerprints = []
    smiles = []
    enamine_ids = []
    for mol_idx, line in enumerate(chunk):

        # get molecule name and smiles string
        split_line = line.strip().split('\t')
        smi, enamine_id = split_line[0], split_line[1]

        # obtain rdkit molecule object
        mol = MolFromSmiles(smi)
        if mol is None:
            continue

        # get fingerprint
        fp = Featurizer.fingerprint(mol)

        fingerprints.append(fp)
        smiles.append(smi)
        enamine_ids.append(enamine_id)
        

        # DEBUGGING PURPOSES ONLY #
        # if mol_idx > 100:
        #     break
        # DEBUGGING PURPOSES ONLY #

        if mol_idx % 50000 == 0:
            time_passed = time.time() - cp
            print(f'{mol_idx+1} molecules read in {time_passed/60:.2f} min', flush=True)

    # convert all data to numpy arrays
    fingerprints = np.stack(fingerprints, axis=0).astype(bool)
    smiles = np.asarray(smiles).astype(str)
    enamine_ids = np.asarray(enamine_ids).astype(str)

    # save processed chunk
    output_file = args.output_dir / f'{args.chunk_file.stem}.npz'
    np.savez_compressed(str(output_file), fingerprints=fingerprints, smiles=smiles, enmaine_ids=enamine_ids)