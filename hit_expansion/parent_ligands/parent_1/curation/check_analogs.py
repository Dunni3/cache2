from rdkit import Chem
import numpy as np

with open('/net/dali/home/mscbio/icd3/cache_competition_2/hit_expansion/parent_ligands/parent_1/parent.smi', 'r') as f:
    parent_smiles = f.read().strip()

enamine_smiles_file = 'enamine_mols.smiles'
# read enamine smiles file into a list of rdkit molecules and a list of ids
f = open(enamine_smiles_file, 'r')
lines = f.readlines()
f.close()
split_lines = [line.strip().split('\t') for line in lines]
enamine_smiles, enamine_ids = list(zip(*split_lines))
enamine_mols = [Chem.MolFromSmiles(smiles) for smiles in enamine_smiles]
enamine_fps = [Chem.RDKFingerprint(mol) for mol in enamine_mols]

parent_fp = Chem.RDKFingerprint(Chem.MolFromSmiles(parent_smiles))
similarities = Chem.DataStructs.BulkTanimotoSimilarity(parent_fp, enamine_fps)

# print(*enumerate(similarities), sep='\n')
similarities = np.array(similarities)

sorted_indices = np.argsort(similarities)[::-1]
sorted_similarities = similarities[sorted_indices]
sorted_enamine_ids = np.array(enamine_ids)[sorted_indices].tolist()
sorted_enamine_smiles = np.array(enamine_smiles)[sorted_indices].tolist()   

# print(*enumerate(sorted_similarities), sep='\n')
output_file = 'enamine_similarity_results.smi'
with open(output_file, 'w') as f:
    for i in range(200):
        f.write(f'{sorted_enamine_smiles[i]}\t{sorted_enamine_ids[i]}\n')
