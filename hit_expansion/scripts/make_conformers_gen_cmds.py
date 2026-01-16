import argparse
from pathlib import Path

DEFAULT_SCRIPT_PATH = '/net/dali/home/mscbio/icd3/cache_competition/hit_expansion/scripts/make_conformers.py'

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument('--cmd_file', type=str, default='make_conformers_cmds.txt', help='file to create with search commands')
    p.add_argument('--splits_dir', type=str, required=True, help='directory of split batch files')
    p.add_argument('--output_dir', type=str, required=True, help='where to write conformed molecules')
    p.add_argument('--script_path', type=str, default=DEFAULT_SCRIPT_PATH, help='location of script to be called in each command')
    p.add_argument('--conf_method', default='etkdg_v3', choices=["etkdg_v1", "etkdg_v2", "etkdg_v3", "etdg"], help='conformer generation method')
    p.add_argument('--ff', default="UFF", choices=["UFF", "MMFF"], help='force field for relaxation')
    p.add_argument('--num_confs', type=int, default=50)
    p.add_argument('--max_iters', type=int, default=1000)
    
    args = p.parse_args()

    args.output_dir = Path(args.output_dir).resolve()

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

    for split_file in walk(args.splits_dir):
        output_file = args.output_dir / f'{split_file.stem}.sdf'
        cmd = f'python {args.script_path} --conf_method={args.conf_method} --ff={args.ff} --num_confs={args.num_confs} --max_iters={args.max_iters} {split_file} {output_file}'
        cmd += '\n'
        f.write(cmd)
    
    f.close()

