from pathlib import Path
import bz2
import sys
import time
import argparse

# MOLS_PER_WRITE = 100000
# MOLS_PER_FILE = 1000000
# MOLS_PER_LOG = MOLS_PER_WRITE*2
# OUTPUT_DIR = '/net/dali/home/mscbio/icd3/cache_competition/enamine/enamine_split_smi'
# OUTPUT_DIR = Path(OUTPUT_DIR)
DEFAULT_OUTPUT_DIR = '/net/dali/home/mscbio/icd3/cache_competition_2/enamine/enamine_splits'

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument('--enamine_file', type=str, required=True, help="path to enamine file that we want to split")
    p.add_argument('--output_dir', type=str, default=DEFAULT_OUTPUT_DIR, help='directory for output file')
    p.add_argument('--mols_per_write', type=int, default=100000)
    p.add_argument('--mols_per_file', type=int, default=1000000)
    p.add_argument('--mols_per_log', type=int, default=None)

    args = p.parse_args()

    if args.mols_per_log is None:
        args.mols_per_log = args.mols_per_write*2

    args.output_dir = Path(args.output_dir)

    return args

def split_enamine_file(args):

    src_file_path = args.enamine_file
    
    src_file_path: Path = Path(src_file_path)
    output_prefix = src_file_path.name.split('.')[0]

    fin = bz2.open(src_file_path, 'rt')
    fin.readline()

    file_idx = 0
    fout_name = f'{output_prefix}_{file_idx}.smi'
    fout_path = args.output_dir / fout_name
    fout = open(fout_path, 'w')

    mols_in_current_file = 0
    write_block = []
    mols_written = 0
    cp = time.time()
    for line in fin:
        split_line = line.split('\t')
        pains = bool(split_line[16])
        logp = float(split_line[9])
        hac = int(split_line[8])
        mw = float(split_line[7])

        # decide whether or not we're going to include this molecule
        if pains or logp > 4 or mw > 500 or hac < 14:
            continue

        # add this molecule to the write block
        out_line = '\t'.join(split_line[:2])
        write_block.append(out_line)

        # check if we need to write to the current output file
        if len(write_block) % args.mols_per_write == 0:
            fout.write('\n'.join(write_block)+'\n')
            write_block = []
            mols_in_current_file += args.mols_per_write
            mols_written += args.mols_per_write
            if mols_written % args.mols_per_log == 0:
                print(f'molecules written = {mols_written} in {(time.time() - cp):.2f} s', flush=True)
                cp = time.time()

            # check if we need to switch the output file
            if mols_in_current_file % args.mols_per_file == 0:
                # close current output file
                fout.close()

                # switch output file
                file_idx += 1
                fout_name = f'{output_prefix}_{file_idx}.smi'
                fout_path = args.output_dir / fout_name
                fout = open(fout_path, 'w')

                # reset count of mols in current file
                mols_in_current_file = 0

    # after reading all lines in the file, write out the remaining molecules to the 
    # current output file
    if len(write_block) != 0:
        fout.write('\n'.join(write_block))
        fout.close()
        

if __name__ == "__main__":
    args = parse_args()
    split_enamine_file(args)