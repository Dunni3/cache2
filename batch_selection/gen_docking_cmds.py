import argparse
from pathlib import Path

DEFAULT_REC_PATH = '/net/dali/home/mscbio/icd3/cache_competition_2/docking_inputs/receptors/5rlz.pdb'
DEFAULT_AUTOBOX_PATH = '/net/dali/home/mscbio/icd3/cache_competition_2/docking_inputs/5rlz_pocket.pdb'

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument('--cmd_file', type=str, default='docking_cmds.txt', help='file to create with docking commands')
    p.add_argument('--conformers_dir', type=str, required=True, help='directory of files with molecules to be conformed')
    p.add_argument('--output_dir', type=str, required=True, help='where to write conformed molecules')
    p.add_argument('--rec', type=str, default=DEFAULT_REC_PATH, help='path to receptor that will be docked')
    p.add_argument('--autobox_ligand', type=str, default=DEFAULT_AUTOBOX_PATH, help='path to receptor that will be docked')
    p.add_argument('--cpu', type=int, default=4, help='number of cpus to use')
    p.add_argument('--exhaustiveness', type=int, default=32)
    
    args = p.parse_args()

    args.output_dir = Path(args.output_dir).resolve()
    args.conformers_dir = Path(args.conformers_dir).resolve()
    args.rec = Path(args.rec).resolve()
    args.autobox_ligand = Path(args.autobox_ligand).resolve()

    return args

def walk(path): 
    for p in Path(path).iterdir(): 
        if p.is_dir(): 
            yield from walk(p)
            continue
        yield p.resolve()

if __name__ == "__main__":
    args = parse_args()

    f = open(args.cmd_file, 'w')

    for split_file in walk(args.conformers_dir):
        output_file = args.output_dir / f'{split_file.stem}_docked.sdf.gz'
        cmd = f'gnina -r {args.rec} -l {split_file} --autobox_ligand {args.autobox_ligand} -o {output_file} --cpu {args.cpu} --exhaustiveness {args.exhaustiveness}'
        cmd += '\n'
        f.write(cmd)
    
    f.close()

