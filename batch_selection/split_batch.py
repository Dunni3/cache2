import argparse
from pathlib import Path
import time


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument('--smi_file', type=str, required=True, help='batch smi file to be split')
    p.add_argument('--output_dir', type=str, required=True, help='where to write split smi files')
    p.add_argument('--mols_per_file', type=int, default=100, help='number of molecules to put in each split')
    
    args = p.parse_args()

    args.output_dir = Path(args.output_dir)
    args.smi_file = Path(args.smi_file)

    return args

if __name__ == "__main__":
    args = parse_args()

    start = time.time()

    in_file = open(args.smi_file, 'r')

    lines = []
    file_idx = 0
    for line_idx, line in enumerate(in_file):
        lines.append(line)

        if (line_idx + 1) % args.mols_per_file == 0  and line_idx > 0:
            output_file = args.output_dir / f'{args.smi_file.stem}_split_{file_idx}.smi'
            with open(output_file, 'w') as f:
                f.write(''.join(lines))
            
            lines = []
            file_idx += 1

    if len(lines) != 0:
        output_file = args.output_dir / f'{args.smi_file.stem}_split_{file_idx}.smi'
        with open(output_file, 'w') as f:
            f.write(''.join(lines))

    print(f'batch split in {time.time() - start:.0f} seconds', flush=True)