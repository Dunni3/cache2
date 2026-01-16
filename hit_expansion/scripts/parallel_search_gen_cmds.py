import argparse
from pathlib import Path

DEFAULT_SCRIPT_PATH = '/net/dali/home/mscbio/icd3/cache_competition_2/hit_expansion/scripts/parallel_search.py'
DEFAULT_CHUNK_DIR = '/net/dali/home/mscbio/icd3/cache_competition_2/enamine/processed_splits'

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument('--query_smi', type=str, required=True, help='SMILEs string of ligand we are doing similarity searching for')
    p.add_argument('--cmd_file', type=str, default='parallel_search_cmds.txt', help='file to create with search commands')
    # p.add_argument('--model_dir', type=str, required=True, help='directory of surrogate model')
    p.add_argument('--output_dir', type=str, required=True, help='where to write extracted molecules')
    p.add_argument('--chunk_dir', type=str, default=DEFAULT_CHUNK_DIR, help='directory of database chunks')
    p.add_argument('--script_path', type=str, default=DEFAULT_SCRIPT_PATH, help='location of script to be called in each command')
    p.add_argument('--min_similarity', type=float, default=0.7, help='minimum similarity to return a molecule')
    p.add_argument('--rsync', action='store_true', help='whether dataset will be rsynced to node scratch drive')
    # p.add_argument('--id_sets', action='store', 
        # type=str, nargs="*", help='files containing ids of previously identified molecules')
    
    args = p.parse_args()

    # args.id_sets = [ str(Path(id_set).resolve()) for id_set in args.id_sets ]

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

    for chunk_file in walk(args.chunk_dir):
        if args.rsync:
            chunk_file = Path('/scr/icd3/enamine_splits/') / chunk_file.name
        cmd = f'python {args.script_path} --query_smi "{args.query_smi}" --data_file={chunk_file} --output_dir={args.output_dir} --min_similarity={args.min_similarity}'
        cmd += '\n'
        f.write(cmd)
    
    f.close()

