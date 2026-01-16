from pathlib import Path
import time
import gzip
from rdkit.Chem import ForwardSDMolSupplier
import pickle as pkl

# this script creates a set() object containing the enamine IDs of
# all the molecules in batch 0

docking_result_dir = '/net/pulsar/home/koes/arung/cache-challenge2/docking_results'
print_interval = int(1e3)
output_file = '/net/dali/home/mscbio/icd3/cache_competition_2/batch_data/batch_0/batch_0_idset.pkl'

def walk(path): 
    for p in Path(path).iterdir(): 
        if p.is_dir(): 
            yield from walk(p)
            continue
        yield p.resolve()


# crawl through 
names = set()
n_mols = 0
start = time.time()
for docking_output_file in walk(docking_result_dir):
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
            
            n_mols += 1

            if n_mols % print_interval == 0:
                print(f'{n_mols} read in {(time.time() - start)/60:.1f} minutes')


# save the set of molecule ids
with open(output_file, 'wb') as f:
    pkl.dump(names, f)