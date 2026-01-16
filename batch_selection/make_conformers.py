import os
import gzip
from rdkit.Chem import AllChem as Chem
import optparse
import sys
import time

# this script is adapted from Open-Combind by Drew McNutt
# https://github.com/drewnutt/open_combind/blob/main/open_combind/dock/ligprep.py

def parse_args():
    p = optparse.OptionParser(usage="Usage: %prog [options] <input>.smi <output>.sdf")
    p.add_option('--conf_method', default='etkdg_v3', choices=["etkdg_v1", "etkdg_v2", "etkdg_v3", "etdg"], help='conformer generation method')
    p.add_option('--ff', default="UFF", choices=["UFF", "MMFF"], help='force field for relaxation')
    p.add_option('--num_confs', type=int, default=50, help='number of conformers to sample for each molecule')
    p.add_option('--max_iters', type=int, default=1000, help='maximum number of iterations for force field minimization step')
    
    options, args = p.parse_args()


    if(len(args) < 2):
        p.error("Need input and output")
        sys.exit(-1)

    input_file = args[0]
    output_file = args[1]

    return options, input_file, output_file

class UnconformableMolecule(Exception):
    pass


def construct_set_conformers(mol, num_confs, confgen, random_seed=-1):
    if confgen == 'etkdg_v1':
        ps = Chem.ETKDG()
    elif confgen == 'etkdg_v2':
        ps = Chem.ETKDGv2()
    elif confgen == "etkdg_v3":
        ps = Chem.ETKDGv3()
    else:
        print('confgen not etkdg v1 or 2 or 3 so using etdg')
        ps = Chem.ETDG()
    ps.randomSeed = random_seed
    cids = Chem.EmbedMultipleConfs(mol, num_confs, ps)
    if len(cids) == 0:
        ps.useRandomCoords = True
        cids = Chem.EmbedMultipleConfs(mol, num_confs, ps)
    if len(cids) == 0:
        ps = Chem.ETDG()
        ps.useRandomCoords = True
        cids = Chem.EmbedMultipleConfs(mol, num_confs, ps)
    return cids

def make3DConf(inmol, confgen='etkdg_v2', ff='UFF', num_confs=10, maxIters=200, random_seed=-1):
    mol = Chem.Mol(inmol)
    Chem.SanitizeMol(mol)
    mol = Chem.AddHs(mol, addCoords=True)
    if num_confs > 0:
        cids = construct_set_conformers(mol, num_confs=num_confs, confgen=confgen, random_seed=random_seed)
    else:
        cids = [-1]

    if len(cids) == 0:
        raise UnconformableMolecule

    cenergy = []
    for conf in cids:
        if ff == 'UFF':
            converged = not Chem.UFFOptimizeMolecule(mol, confId=conf, maxIters=maxIters)
            cenergy.append(Chem.UFFGetMoleculeForceField(mol, confId=conf).CalcEnergy())
        elif ff == 'MMFF':
            converged = not Chem.MMFFOptimizeMolecule(mol, confId=conf)
            mp = Chem.MMFFGetMoleculeProperties(mol)
            cenergy.append(
                    Chem.MMFFGetMoleculeForceField(mol, mp, confId=conf).CalcEnergy())
    mol = Chem.RemoveHs(mol)
    best_conf = min(cids, key=lambda cid: cenergy[cid])

    assert mol.GetConformer(best_conf).Is3D(), f"can't make {mol.GetProp('_Name')} into 3d"

    return mol, best_conf, cenergy[best_conf]


def write3DConf(inmol, out_fname, confgen='etkdg_v2', ff='UFF', num_confs=10, maxIters=200, random_seed=-1):
    mol, best_conf, _ = make3DConf(inmol, num_confs=num_confs,
                                confgen=confgen, ff=ff, maxIters=maxIters, random_seed=random_seed)

    writer = Chem.SDWriter(out_fname)
    writer.write(mol, best_conf)
    writer.close()

def ligprocess(input_file, output_file, confgen='etkdg_v2', ff='UFF', num_confs=10,maxIters=200):

    start = time.time()

    input_info = open(input_file).readlines()
    if len(input_info) == 1:
        mol = Chem.MolFromSmiles(input_info[0].strip())
        mol.SetProp('_Name', os.path.basename(input_file).replace('.smi', ''))

        write3DConf(mol, output_file, confgen=confgen, ff=ff, num_confs=num_confs, maxIters=maxIters)
    else:
        writer = Chem.SDWriter(output_file)
        for i, line in enumerate(input_info):
            smile, name = line.strip().split('\t')
            mol = Chem.MolFromSmiles(smile)

            if mol is None:
                print(f'rdkit unable to read {name}', flush=True)
                continue

            mol.SetProp('_Name', name)

            try:
                mol, best_conf, _ = make3DConf(mol, confgen=confgen, ff=ff, num_confs=num_confs, maxIters=maxIters)
            except UnconformableMolecule:
                print(f'unable to conform molecule: {smile}')
                continue
       
            writer.write(mol, best_conf)

            if (i+1) % 5 == 0:
                print(f'{i+1} molecules conformed in {time.time() - start:.0f} seconds', flush=True)

        writer.close()

def ligprep(smiles,num_confs=10,confgen='etkdg_v2',maxIters=200):
    sdf_file = smiles.replace('.smi', '.sdf')
    ligprocess(smiles, sdf_file, num_confs=num_confs, confgen=confgen,maxIters=maxIters)

def check_filetype(fname):
    base_fname = os.path.basename(fname)
    ext = base_fname.split('.')[-1]
    return ext

def process_both(inname,ext,outname):
    if ext in ['csv','smi']:
        ligprocess(inname,outname)
    elif ext == 'sdf':
        mol = next(Chem.ForwardSDMolSupplier(inname))
        mol.SetProp('_Name', os.path.basename(input_file).replace('.sdf', ''))
        write3DConf(mol, outname)

if __name__ == '__main__':
    options, input_file, output_file = parse_args()

    start = time.time()
    ligprocess(input_file, output_file, 
        confgen=options.conf_method,
        ff=options.ff,
        num_confs=options.num_confs,
        maxIters=options.max_iters)

    print(f'conformers generated in {time.time() - start:.0f} seconds')
