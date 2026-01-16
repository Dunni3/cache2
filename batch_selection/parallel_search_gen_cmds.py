import argparse
from pathlib import Path

DEFAULT_SCRIPT_PATH = '/net/dali/home/mscbio/icd3/cache_competition_2/batch_selection/parallel_search.py'
DEFAULT_CHUNK_DIR = '/net/dali/home/mscbio/icd3/cache_competition_2/enamine/processed_splits'

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument('--cmd_file', type=str, default='parallel_search_cmds.txt', help='file to create with search commands')
    p.add_argument('--model_dir', type=str, required=True, help='directory of surrogate model')
    p.add_argument('--output_dir', type=str, required=True, help='where to write extracted molecules')
    p.add_argument('--chunk_dir', type=str, default=DEFAULT_CHUNK_DIR, help='directory of database chunks')
    p.add_argument('--script_path', type=str, default=DEFAULT_SCRIPT_PATH, help='location of script to be called in each command')
    p.add_argument('--n_mols', type=int, default=50, help='number of top-ranked mols to extract')
    p.add_argument('--id_sets', action='store', 
        type=str, nargs="*", help='files containing ids of previously identified molecules')
    
    args = p.parse_args()

    args.id_sets = [ str(Path(id_set).resolve()) for id_set in args.id_sets ]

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
        cmd = f'python {args.script_path} --model_dir={args.model_dir} --data_file={chunk_file} --output_dir={args.output_dir} --n_mols={args.n_mols} --id_sets {" ".join(args.id_sets)}'
        cmd += '\n'
        f.write(cmd)
    
    f.close()

